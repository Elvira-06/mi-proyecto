"""Indicadores del panel principal calculados directamente desde SQLite."""
from datetime import datetime, timedelta
from config import MODULOS, REPORTES
from database.conexion import conectar


def _scalar(conn, sql, params=(), default=0):
    try:
        row = conn.execute(sql, params).fetchone()
        return row[0] if row and row[0] is not None else default
    except Exception:
        return default


def _rows(conn, sql, params=()):
    try:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]
    except Exception:
        return []


def obtener_resumen():
    """Resumen operativo, alertas y tendencias; no genera cifras ficticias."""
    hoy = datetime.now().date()
    desde = (hoy - timedelta(days=6)).isoformat()
    with conectar() as conn:
        total_registros = modulos_con_datos = 0
        por_estado = {}
        for numero in MODULOS:
            tabla = f"tbl_9_m{numero}_base"
            cantidad = int(_scalar(conn, f"SELECT COUNT(*) FROM {tabla}"))
            total_registros += cantidad
            modulos_con_datos += int(cantidad > 0)
            for fila in _rows(conn, f"""SELECT COALESCE(e.nombre,'Sin estado') estado, COUNT(*) total
                    FROM {tabla} b LEFT JOIN estatus e ON e.id=b.estatus_id GROUP BY COALESCE(e.nombre,'Sin estado')"""):
                por_estado[fila['estado']] = por_estado.get(fila['estado'], 0) + fila['total']

        usuarios = int(_scalar(conn, "SELECT COUNT(*) FROM usuarios"))
        usuarios_activos = usuarios
        parametros = int(_scalar(conn, "SELECT COUNT(*) FROM core_parametros"))
        configuraciones = int(_scalar(conn, "SELECT COUNT(*) FROM core_configuracion"))
        mantenimiento = bool(_scalar(conn, "SELECT COALESCE(MAX(modo_mantenimiento),0) FROM core_configuracion"))

        # Producción: datos reales del Módulo 02.
        produccion = _rows(conn, """SELECT COALESCE(SUM(COALESCE(d.cantidad_planificada,0)),0) planificada,
            COALESCE(SUM(COALESCE(d.cantidad_producida,0)),0) producida,
            COUNT(*) ordenes,
            SUM(CASE WHEN lower(COALESCE(e.nombre,'')) IN ('finalizado','hecho','completado') THEN 1 ELSE 0 END) finalizadas
            FROM tbl_9_m2_base b LEFT JOIN tbl_9_m2_detalle d ON d.base_id=b.id
            LEFT JOIN estatus e ON e.id=b.estatus_id""")
        prod = produccion[0] if produccion else {'planificada': 0, 'producida': 0, 'ordenes': 0, 'finalizadas': 0}
        planificada = float(prod.get('planificada') or 0)
        producida = float(prod.get('producida') or 0)
        avance = round(producida / planificada * 100, 1) if planificada > 0 else 0
        if avance > 100: avance = 100

        # Alertas por inventario, mantenimiento, IoT y calidad/HSEQ.
        alertas = []
        stock_bajo = int(_scalar(conn, """SELECT COUNT(*) FROM tbl_9_m4_detalle
            WHERE stock IS NOT NULL AND stock_minimo IS NOT NULL AND CAST(stock AS REAL)<=CAST(stock_minimo AS REAL)"""))
        if stock_bajo:
            alertas.append({'tipo':'Inventario','nivel':'warning','cantidad':stock_bajo,'mensaje':f'{stock_bajo} producto(s) con stock igual o inferior al mínimo','url':'/modulo/4'})
        mant_vencido = int(_scalar(conn, """SELECT COUNT(*) FROM tbl_9_m8_detalle
            WHERE proxima_fecha IS NOT NULL AND date(proxima_fecha)<=date('now')"""))
        if mant_vencido:
            alertas.append({'tipo':'Mantenimiento','nivel':'danger','cantidad':mant_vencido,'mensaje':f'{mant_vencido} mantenimiento(s) vencido(s) o programado(s) para hoy','url':'/modulo/8'})
        sensores = int(_scalar(conn, """SELECT COUNT(*) FROM tbl_9_m3_detalle
            WHERE lower(COALESCE(estado_conexion,'')) IN ('desconectado','intermitente')"""))
        if sensores:
            alertas.append({'tipo':'IoT','nivel':'warning','cantidad':sensores,'mensaje':f'{sensores} sensor(es) desconectado(s) o intermitentes','url':'/modulo/3'})
        hseq = int(_scalar(conn, """SELECT COUNT(*) FROM tbl_9_m9_detalle
            WHERE lower(COALESCE(nivel_riesgo,''))='alto' OR lower(COALESCE(resultado,''))='no conforme'"""))
        if hseq:
            alertas.append({'tipo':'Calidad / HSEQ','nivel':'danger','cantidad':hseq,'mensaje':f'{hseq} inspección(es) con riesgo alto o resultado no conforme','url':'/modulo/9'})

        # Altas registradas por día durante los últimos siete días.
        conteos_fecha = {}
        for numero in MODULOS:
            tabla = f"tbl_9_m{numero}_base"
            for row in _rows(conn, f"SELECT date(created_at) dia, COUNT(*) total FROM {tabla} WHERE date(created_at)>=? GROUP BY date(created_at)", (desde,)):
                conteos_fecha[row['dia']] = conteos_fecha.get(row['dia'], 0) + row['total']
        actividad_dias = []
        for offset in range(7):
            dia = hoy - timedelta(days=6-offset)
            actividad_dias.append({'label': ['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'][dia.weekday()],
                                   'fecha': dia.strftime('%d/%m'), 'total': conteos_fecha.get(dia.isoformat(), 0)})

        # Actividad real: auditoría, PDF y registros recientemente creados en módulos.
        actividad = _rows(conn, "SELECT fecha, accion, entidad, detalle FROM core_auditoria ORDER BY id DESC LIMIT 12")
        actividad += _rows(conn, "SELECT fecha_generacion fecha, 'PDF generado' accion, 'Reportes' entidad, reporte detalle FROM tbl_9_m17_pdf_log ORDER BY id DESC LIMIT 8")
        for numero, nombre in MODULOS.items():
            actividad += _rows(conn, f"SELECT created_at fecha, 'Registro creado' accion, ? entidad, codigo detalle FROM tbl_9_m{numero}_base ORDER BY id DESC LIMIT 2", (nombre,))
        actividad.sort(key=lambda x: str(x.get('fecha') or ''), reverse=True)
        actividad = actividad[:8]

        # Órdenes de producción para detalle resumido.
        ordenes = _rows(conn, """SELECT b.codigo, COALESCE(d.orden_produccion,b.codigo) orden,
            d.producto, d.linea, COALESCE(d.cantidad_planificada,0) planificada,
            COALESCE(d.cantidad_producida,0) producida, COALESCE(e.nombre,'Sin estado') estado
            FROM tbl_9_m2_base b LEFT JOIN tbl_9_m2_detalle d ON d.base_id=b.id
            LEFT JOIN estatus e ON e.id=b.estatus_id ORDER BY b.id DESC LIMIT 5""")

    return {
        'total_modulos':len(MODULOS), 'total_reportes':len(REPORTES), 'total_registros':total_registros,
        'usuarios':usuarios, 'usuarios_activos':usuarios_activos, 'parametros':parametros,
        'configuraciones':configuraciones, 'modulos_con_datos':modulos_con_datos,
        'modulos_sin_datos':len(MODULOS)-modulos_con_datos, 'por_estado':por_estado,
        'actividad_dias':actividad_dias, 'actividad':actividad, 'operativo':not mantenimiento,
        'produccion':{'planificada':planificada,'producida':producida,'pendiente':max(planificada-producida,0),
                      'avance':avance,'ordenes':int(prod.get('ordenes') or 0),'finalizadas':int(prod.get('finalizadas') or 0)},
        'alertas':alertas, 'total_alertas':sum(a['cantidad'] for a in alertas), 'ordenes_recientes':ordenes,
        'stock_bajo':stock_bajo, 'mantenimientos_vencidos':mant_vencido,
        'sensores_alerta':sensores, 'incidencias_hseq':hseq,
    }
