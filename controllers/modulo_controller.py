from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from sqlite3 import IntegrityError
from config import MODULOS
from models import modulo_model
from database.conexion import conectar

modulo_bp = Blueprint("modulos", __name__)


def registrar_actividad(accion, numero, detalle):
    with conectar() as conn:
        conn.execute("INSERT INTO core_auditoria(accion, entidad, detalle) VALUES (?, ?, ?)",
                     (accion, f"Módulo {numero:02d}", detalle))


def validar_modulo_o_404(numero):
    if numero not in MODULOS:
        abort(404)


def validar_campos(campos, valores):
    for campo in campos:
        nombre, etiqueta, tipo, requerido = campo[:4]
        valor = valores.get(nombre, "")
        if requerido and not valor:
            return [f"El campo '{etiqueta}' es obligatorio."]
        if valor and tipo in ("number", "decimal"):
            try:
                numero = float(valor)
                if numero < 0:
                    return [f"El campo '{etiqueta}' no puede ser negativo."]
            except ValueError:
                return [f"El campo '{etiqueta}' debe ser numérico."]
        if valor and tipo == "email" and ("@" not in valor or "." not in valor.split("@")[-1]):
            return [f"El campo '{etiqueta}' debe contener un correo válido."]
        if valor and tipo == "select" and len(campo) > 4 and valor not in campo[4]:
            return [f"Selecciona una opción válida para '{etiqueta}'."]
    # Reglas cruzadas para evitar datos operativos incoherentes.
    if 2 in (numero,):
        plan = valores.get("cantidad_planificada")
        producido = valores.get("cantidad_producida")
        if plan not in (None, "") and producido not in (None, "") and float(producido) > float(plan):
            return ["La cantidad producida no puede superar la cantidad planificada."]
    if numero == 4:
        stock = valores.get("stock")
        minimo = valores.get("stock_minimo")
        if stock not in (None, "") and minimo not in (None, "") and float(minimo) > float(stock):
            # Se permite stock bajo mínimo; se controla con alerta visual, no bloquea el guardado.
            pass
    if numero == 16:
        base = valores.get("base_imponible")
        igv = valores.get("igv")
        total = valores.get("total")
        if all(v not in (None, "") for v in (base, igv, total)) and abs(float(base)+float(igv)-float(total)) > 0.02:
            return ["El total debe coincidir con base imponible + IGV."]
    return []


@modulo_bp.route("/modulo/<int:numero>")
def listado(numero):
    validar_modulo_o_404(numero)
    busqueda = request.args.get("q", "").strip()
    registros = modulo_model.listar_completo(numero, busqueda)
    campos = modulo_model.campos_modulo(numero)
    return render_template(
        "modulos/listado.html", numero=numero,
        nombre=MODULOS[numero], registros=registros, busqueda=busqueda, campos=campos
    )


@modulo_bp.route("/modulo/<int:numero>/seccion/<vista>")
def vista_tabla(numero, vista):
    """Muestra las tablas físicas base, configuración y relaciones de cada módulo."""
    validar_modulo_o_404(numero)
    tablas = {
        "base": (f"tbl_9_m{numero}_base", "Tabla de base", "Registros principales del módulo"),
        "configuracion": (f"tbl_9_m{numero}_config", "Tabla de configuración", "Parámetros y valores de configuración del módulo"),
        "relaciones": (f"rel_9_m{numero}_entidad", "Tabla de relaciones", "Vínculos entre registros y usuarios"),
    }
    if vista not in tablas:
        abort(404)
    tabla, titulo, descripcion = tablas[vista]
    # El identificador solo se obtiene de una lista cerrada y del número validado.
    with conectar() as conn:
        columnas = [fila[1] for fila in conn.execute(f'PRAGMA table_info("{tabla}")').fetchall()]
        filas = [dict(fila) for fila in conn.execute(f'SELECT * FROM "{tabla}" ORDER BY id DESC LIMIT 200').fetchall()]
        # La tabla base conserva los campos definidos en la especificación;
        # el detalle contiene los campos funcionales particulares del módulo.
        tabla_detalle = f"tbl_9_m{numero}_detalle"
        detalle_columnas = [fila[1] for fila in conn.execute(f'PRAGMA table_info("{tabla_detalle}")').fetchall()] + ["codigo_registro"]
        detalle_filas = []
        if vista == "base":
            sql_detalle = (f'SELECT d.*, b.codigo AS codigo_registro FROM "{tabla_detalle}" d '
                           f'LEFT JOIN "{tabla}" b ON b.id = d.base_id ORDER BY d.id DESC LIMIT 200')
            detalle_filas = [dict(fila) for fila in conn.execute(sql_detalle).fetchall()]
    return render_template(
        "modulos/tabla_tecnica.html", numero=numero, nombre=MODULOS[numero],
        titulo=titulo, descripcion=descripcion, tabla=tabla,
        columnas=columnas, filas=filas, vista=vista,
        tabla_detalle=tabla_detalle, detalle_columnas=detalle_columnas,
        detalle_filas=detalle_filas
    )


@modulo_bp.route("/modulo/<int:numero>/nuevo", methods=["GET", "POST"])
def nuevo(numero):
    validar_modulo_o_404(numero)
    estados = modulo_model.estados()
    campos = modulo_model.campos_modulo(numero)
    valores = {"codigo": f"M{numero:02d}-003", "descripcion": f"Nuevo registro de {MODULOS[numero]}", "estatus_id": 1}
    valores.update({campo[0]: "" for campo in campos})
    if request.method == "POST":
        valores = {
            "codigo": request.form.get("codigo", "").strip(),
            "descripcion": request.form.get("descripcion", "").strip(),
            "estatus_id": request.form.get("estatus_id", "1"),
        }
        valores_custom = {campo[0]: request.form.get(campo[0], "").strip() for campo in campos}
        errores = validar_campos(campos, valores_custom)
        if not valores["codigo"] or not valores["descripcion"] or errores:
            flash(errores[0] if errores else "El código y la descripción son obligatorios.", "error")
        else:
            try:
                modulo_model.crear_completo(numero, valores["codigo"], valores["descripcion"], int(valores["estatus_id"]), valores_custom)
                registrar_actividad("CREAR", numero, f"Se creó el registro {valores['codigo']}")
                flash("Registro creado correctamente.", "success")
                return redirect(url_for("modulos.listado", numero=numero))
            except (IntegrityError, ValueError):
                flash("No se pudo guardar. Verifica que el código no esté repetido.", "error")
        valores.update(valores_custom)
    return render_template(
        "modulos/formulario.html", numero=numero, nombre=MODULOS[numero],
        registro=valores, estados=estados, accion="Nuevo", campos=campos
    )


@modulo_bp.route("/modulo/<int:numero>/actualizar/<int:registro_id>", methods=["GET", "POST"], endpoint="actualizar")
@modulo_bp.route("/modulo/<int:numero>/editar/<int:registro_id>", methods=["GET", "POST"])
def editar(numero, registro_id):
    validar_modulo_o_404(numero)
    registro = modulo_model.obtener(numero, registro_id)
    if registro is None:
        abort(404)
    estados = modulo_model.estados()
    campos = modulo_model.campos_modulo(numero)
    valores_custom = modulo_model.obtener_campos(numero, registro_id)
    registro = dict(registro)
    registro.update(valores_custom)
    if request.method == "POST":
        codigo = request.form.get("codigo", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        valores_custom = {campo[0]: request.form.get(campo[0], "").strip() for campo in campos}
        errores = validar_campos(campos, valores_custom)
        try:
            estatus_id = int(request.form.get("estatus_id", "1"))
            if not codigo or not descripcion or errores:
                flash(errores[0] if errores else "El código y la descripción son obligatorios.", "error")
            else:
                modulo_model.actualizar_completo(numero, registro_id, codigo, descripcion, estatus_id, valores_custom)
                registrar_actividad("ACTUALIZAR", numero, f"Se actualizó el registro {codigo}")
                flash("Registro actualizado correctamente.", "success")
                return redirect(url_for("modulos.listado", numero=numero))
        except (IntegrityError, ValueError):
            flash("No se pudo actualizar. Revisa los datos ingresados.", "error")
        registro = {"codigo": codigo, "descripcion": descripcion, "estatus_id": request.form.get("estatus_id", "1"), **valores_custom}
    return render_template(
        "modulos/formulario.html", numero=numero, nombre=MODULOS[numero],
        registro=registro, estados=estados, accion="Editar", campos=campos
    )


@modulo_bp.route("/modulo/<int:numero>/eliminar/<int:registro_id>", methods=["POST"])
def eliminar(numero, registro_id):
    validar_modulo_o_404(numero)
    registro = modulo_model.obtener(numero, registro_id)
    if modulo_model.eliminar(numero, registro_id):
        registrar_actividad("ELIMINAR", numero, f"Se eliminó el registro {registro['codigo'] if registro else registro_id}")
        flash("Registro eliminado correctamente.", "success")
    else:
        flash("El registro no existe o ya fue eliminado.", "error")
    return redirect(url_for("modulos.listado", numero=numero))


@modulo_bp.route("/modulo/<int:numero>/detalle/<int:registro_id>")
def detalle(numero, registro_id):
    validar_modulo_o_404(numero)
    registro = modulo_model.obtener(numero, registro_id)
    if registro is None:
        abort(404)
    asignaciones = modulo_model.asignaciones(numero, registro_id)
    usuarios = modulo_model.usuarios()
    campos = modulo_model.campos_modulo(numero)
    detalle_campos = modulo_model.obtener_campos(numero, registro_id)
    movimientos = []
    ordenes = []
    if numero == 4:
        from importlib import import_module
        logistica_model = import_module("modules.04_logistica_kardex_inventarios.model")
        movimientos = logistica_model.movimientos(registro_id)
    if numero == 8:
        from importlib import import_module
        mantenimiento_model = import_module("modules.08_mantenimiento_preventivo_correctivo.model")
        ordenes = mantenimiento_model.ordenes(registro_id)
    return render_template(
        "modulos/detalle.html", numero=numero, nombre=MODULOS[numero],
        registro=registro, asignaciones=asignaciones, usuarios=usuarios, campos=campos,
        detalle_campos=detalle_campos, movimientos=movimientos, ordenes=ordenes
    )


@modulo_bp.route("/modulo/<int:numero>/detalle/<int:registro_id>/asignar", methods=["POST"])
def asignar(numero, registro_id):
    validar_modulo_o_404(numero)
    if modulo_model.obtener(numero, registro_id) is None:
        abort(404)
    try:
        usuario_id = int(request.form["usuario_id"])
        estado = request.form.get("estado", "Asignado").strip() or "Asignado"
        modulo_model.asignar_usuario(numero, registro_id, usuario_id, estado)
        registrar_actividad("ASIGNAR", numero, f"Se asignó el usuario {usuario_id} al registro {registro_id}")
        flash("Responsable asignado correctamente.", "success")
    except (KeyError, ValueError, IntegrityError):
        flash("No se pudo realizar la asignación.", "error")
    return redirect(url_for("modulos.detalle", numero=numero, registro_id=registro_id))


@modulo_bp.route("/modulo/4/detalle/<int:registro_id>/movimiento", methods=["POST"])
def movimiento_inventario(registro_id):
    from importlib import import_module
    model = import_module("modules.04_logistica_kardex_inventarios.model")
    try:
        nuevo_stock = model.registrar_movimiento(registro_id, request.form.get("tipo", ""), request.form.get("cantidad", ""), request.form.get("referencia", ""), request.form.get("observacion", ""))
        flash(f"Movimiento registrado. Stock actualizado: {nuevo_stock:g}.", "success")
        registrar_actividad("MOVIMIENTO", 4, f"Movimiento de inventario para registro {registro_id}; stock {nuevo_stock:g}")
    except (ValueError, TypeError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("modulos.detalle", numero=4, registro_id=registro_id))

@modulo_bp.route("/modulo/8/detalle/<int:registro_id>/orden", methods=["POST"])
def orden_mantenimiento(registro_id):
    from importlib import import_module
    model = import_module("modules.08_mantenimiento_preventivo_correctivo.model")
    try:
        model.crear_orden(registro_id, request.form.get("tipo", ""), request.form.get("fecha", ""), request.form.get("tecnico", ""), request.form.get("descripcion", ""), request.form.get("prioridad", "Media"))
        flash("Orden de mantenimiento programada correctamente.", "success")
        registrar_actividad("ORDEN", 8, f"Nueva orden de mantenimiento para equipo {registro_id}")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("modulos.detalle", numero=8, registro_id=registro_id))

@modulo_bp.route("/modulo/8/orden/<int:orden_id>/estado", methods=["POST"])
def actualizar_estado_mantenimiento(orden_id):
    from importlib import import_module
    model = import_module("modules.08_mantenimiento_preventivo_correctivo.model")
    estado = request.form.get("estado", "")
    try:
        with conectar() as conn:
            orden = conn.execute("SELECT base_id FROM tbl_9_m8_ordenes WHERE id=?", (orden_id,)).fetchone()
        if not orden:
            abort(404)
        model.actualizar_estado_orden(orden_id, estado)
        flash("Estado de la orden actualizado.", "success")
        registrar_actividad("ACTUALIZAR ORDEN", 8, f"Orden {orden_id}: {estado}")
        return redirect(url_for("modulos.detalle", numero=8, registro_id=orden["base_id"]))
    except ValueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("modulos.listado", numero=8))
