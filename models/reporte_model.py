"""Consultas especializadas para los diez reportes de AutoAssembly MES."""
from database.conexion import conectar
from config import MODULOS
from modules.catalogo import MODULOS_CAMPOS

REPORTES_CONFIG = {
 1: {"titulo":"Consolidado Ejecutivo Diario", "descripcion":"Resumen general de registros de los 20 módulos.", "modulos":list(range(1,21)), "campos":[]},
 2: {"titulo":"Trazabilidad & Auditoría Operativa", "descripcion":"Eventos auditados, responsables y resultados de acciones.", "modulos":[6], "campos":["evento","entidad","usuario_actor","resultado","fecha_evento"]},
 3: {"titulo":"Balance Físico & Inventario Kardex", "descripcion":"Existencias, stock mínimo, valorización y movimientos de almacén.", "modulos":[4], "campos":["sku","producto","almacen","stock","stock_minimo","costo_unitario"]},
 4: {"titulo":"Control HSEQ, Alertas e Incidencias", "descripcion":"Inspecciones, riesgos y acciones correctivas.", "modulos":[9], "campos":["codigo_inspeccion","area","tipo_control","inspector","resultado","nivel_riesgo","fecha_inspeccion"]},
 5: {"titulo":"Certificado de Cumplimiento & Calidad", "descripcion":"Resultados de inspección y conformidad de calidad.", "modulos":[9], "campos":["codigo_inspeccion","norma","area","resultado","fecha_inspeccion","fecha_cierre"]},
 6: {"titulo":"Estado Financiero & Costeo Analítico", "descripcion":"Costos por centro, concepto, periodo y moneda.", "modulos":[10], "campos":["centro_costo","orden_produccion","concepto","moneda","monto","periodo","responsable"]},
 7: {"titulo":"Monitoreo IoT & Rendimiento de Equipos", "descripcion":"Lecturas, sensores, conexión y dispositivos industriales.", "modulos":[3,13], "campos":["equipo","sensor_id","variable","valor","unidad","estado_conexion"]},
 8: {"titulo":"Resumen de Despacho & Movimientos", "descripcion":"Movimientos de inventario y referencias logísticas.", "modulos":[4,11], "campos":["sku","producto","almacen","stock","proveedor"]},
 9: {"titulo":"Liquidación de Tasas, Comisiones & Servicios", "descripcion":"Comprobantes, base imponible, IGV, total y estado SUNAT.", "modulos":[16], "campos":["serie","numero_comprobante","tipo_comprobante","cliente","base_imponible","igv","total","fecha_emision","estado_sunat"]},
 10:{"titulo":"Resumen Consolidado de KPI & Analytics", "descripcion":"Indicadores, metas, valores actuales y periodos.", "modulos":[20], "campos":["codigo_kpi","indicador","categoria","unidad","meta","valor_actual","periodo","frecuencia"]},
}

def configuracion_reporte(numero):
    if numero not in REPORTES_CONFIG: raise ValueError("Reporte no válido")
    return REPORTES_CONFIG[numero]

def _consultar_modulo(conn, numero):
    campos = [c[0] for c in MODULOS_CAMPOS[numero]]
    seleccion = ", ".join(f"d.{c} AS {c}" for c in campos)
    sql = f"""SELECT b.id,b.codigo,b.descripcion,b.created_at,e.nombre AS estado
      {', ' + seleccion if seleccion else ''}
      FROM tbl_9_m{numero}_base b
      LEFT JOIN estatus e ON e.id=b.estatus_id
      LEFT JOIN tbl_9_m{numero}_detalle d ON d.base_id=b.id
      ORDER BY b.id DESC"""
    salida=[]
    for row in conn.execute(sql).fetchall():
        item=dict(row); item["modulo"]=MODULOS[numero]; item["modulo_numero"]=numero
        item["fecha_reporte"] = item.get("fecha_evento") or item.get("fecha_inspeccion") or item.get("fecha_emision") or item.get("fecha_lectura") or item.get("created_at") or ""
        salida.append(item)
    return salida

def datos_reporte(numero, filtros=None):
    cfg=configuracion_reporte(numero); filtros=filtros or {}
    q=(filtros.get("q") or "").strip().lower(); estado=(filtros.get("estado") or "").strip().lower()
    desde=(filtros.get("desde") or "").strip(); hasta=(filtros.get("hasta") or "").strip()
    with conectar() as conn:
        registros=[]
        for modulo in cfg["modulos"]: registros.extend(_consultar_modulo(conn,modulo))
        if numero in (3,8):
            movs=conn.execute("""SELECT m.id,b.codigo,b.descripcion,m.tipo AS tipo_movimiento,m.cantidad,m.stock_resultante,m.referencia,m.observacion,m.fecha,'Movimiento' AS estado,'Logística, Kardex & Inventarios' AS modulo FROM tbl_9_m4_movimientos m JOIN tbl_9_m4_base b ON b.id=m.base_id ORDER BY m.id DESC""").fetchall()
            for row in movs:
                x=dict(row); x["modulo_numero"]=4; x["fecha_reporte"]=x.get("fecha") or ""; registros.append(x)
    salida=[]
    for r in registros:
        if q and q not in " ".join(str(v or "") for v in r.values()).lower(): continue
        estado_reg=" ".join(str(r.get(k) or "") for k in ("estado","resultado","estado_sunat","estado_conexion")).lower()
        if estado and estado not in estado_reg: continue
        fecha=str(r.get("fecha_reporte") or "")[:10]
        if desde and (not fecha or fecha < desde): continue
        if hasta and (not fecha or fecha > hasta): continue
        salida.append(r)
    return salida

def resumen_reporte(numero, registros):
    total=len(registros)
    if numero==3:
        alertas=sum(1 for r in registros if r.get("stock") is not None and _num(r.get("stock")) <= _num(r.get("stock_minimo")))
        return {"total":total,"alertas":alertas,"etiqueta":"Productos bajo mínimo"}
    if numero==4:
        alertas=sum(1 for r in registros if str(r.get("nivel_riesgo","")).lower()=="alto" or str(r.get("resultado","")).lower()=="no conforme")
        return {"total":total,"alertas":alertas,"etiqueta":"Riesgos altos / no conformidades"}
    if numero in (6,9):
        campo="monto" if numero==6 else "total"; importe=sum(_num(r.get(campo)) for r in registros)
        return {"total":total,"alertas":f"{importe:,.2f}","etiqueta":"Monto acumulado" if numero==6 else "Total de comprobantes"}
    alertas=sum(1 for r in registros if any(t in str(r.get(k,"")).lower() for k in ("estado","resultado","estado_sunat","estado_conexion") for t in ("rechazado","no conforme","fallido","desconectado","inválido")))
    return {"total":total,"alertas":alertas,"etiqueta":"Alertas / incidencias"}

def _num(v):
    try:return float(v or 0)
    except (ValueError,TypeError):return 0.0

def registrar_pdf(nombre,hash_sha256,archivo):
    with conectar() as conn:
        conn.execute("INSERT INTO tbl_9_m17_pdf_log(reporte,hash_sha256,archivo) VALUES (?,?,?)",(nombre,hash_sha256,archivo))
