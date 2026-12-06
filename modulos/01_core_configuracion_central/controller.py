from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from sqlite3 import IntegrityError
from . import model
model = model.servicio

modulo_01_bp = Blueprint('core01', __name__, url_prefix='/modulo/1/core')

@modulo_01_bp.get('/')
def inicio():
    q=request.args.get('q','').strip()
    return render_template('modulo01/inicio.html', resumen=model.resumen(), configuraciones=model.listar_configuraciones(q), q=q)

@modulo_01_bp.route('/configuracion/nueva',methods=['GET','POST'])
def nueva_configuracion(): return _form_configuracion()

@modulo_01_bp.route('/configuracion/<int:id>/actualizar',methods=['GET','POST'],endpoint='actualizar_configuracion')
@modulo_01_bp.route('/configuracion/<int:id>/editar',methods=['GET','POST'])
def editar_configuracion(id):
    if not model.obtener_configuracion(id): abort(404)
    return _form_configuracion(id)

def _form_configuracion(id=None):
    registro=model.obtener_configuracion(id) if id else None
    valores=dict(registro) if registro else {'codigo':'CORE-002','nombre_sistema':'AutoAssembly MES','empresa':'AutoAssembly Industrial S.A.C.','version_sistema':'1.0.0','zona_horaria':'America/Lima','idioma':'Español','moneda':'PEN','entorno':'Producción','modo_mantenimiento':0,'descripcion':'','estado':'Activo'}
    if request.method=='POST':
        f=request.form
        valores={k:f.get(k,'').strip() for k in ['codigo','nombre_sistema','empresa','version_sistema','zona_horaria','idioma','moneda','entorno','descripcion','estado']}
        valores['modo_mantenimiento']=1 if f.get('modo_mantenimiento')=='1' else 0
        if not all(valores[k] for k in ['codigo','nombre_sistema','empresa','version_sistema']): flash('Completa los campos obligatorios.','error')
        else:
            data=tuple(valores[k] for k in ['codigo','nombre_sistema','empresa','version_sistema','zona_horaria','idioma','moneda','entorno'])+(valores['modo_mantenimiento'],valores['descripcion'],valores['estado'])
            try:
                model.guardar_configuracion(data,id); flash('Configuración actualizada correctamente.' if id else 'Configuración registrada correctamente.','success')
                return redirect(url_for('core01.inicio'))
            except IntegrityError: flash('El código ya existe. Utiliza uno diferente.','error')
    return render_template('modulo01/configuracion_form.html',registro=valores,editar=bool(id))

@modulo_01_bp.get('/configuracion/<int:id>')
def detalle_configuracion(id):
    r=model.obtener_configuracion(id)
    if not r: abort(404)
    return render_template('modulo01/configuracion_detalle.html',registro=r)

@modulo_01_bp.post('/configuracion/<int:id>/eliminar')
def eliminar_configuracion(id):
    model.eliminar_configuracion(id); flash('Registro eliminado.','success'); return redirect(url_for('core01.inicio'))

@modulo_01_bp.get('/parametros')
def parametros():
    q=request.args.get('q','').strip()
    return render_template('modulo01/parametros.html',parametros=model.listar_parametros(q),q=q)

@modulo_01_bp.route('/parametros/nuevo',methods=['GET','POST'])
def nuevo_parametro(): return _form_parametro()

@modulo_01_bp.route('/parametros/<int:id>/actualizar',methods=['GET','POST'],endpoint='actualizar_parametro')
@modulo_01_bp.route('/parametros/<int:id>/editar',methods=['GET','POST'])
def editar_parametro(id):
    if not model.obtener_parametro(id): abort(404)
    return _form_parametro(id)

def _form_parametro(id=None):
    r=model.obtener_parametro(id) if id else None
    valores=dict(r) if r else {'codigo':'PAR-007','nombre':'Nuevo parámetro','categoria':'General','valor':'','version':'1.0','descripcion':'','estado':'Activo'}
    if request.method=='POST':
        f=request.form; valores={k:f.get(k,'').strip() for k in ['codigo','nombre','categoria','valor','version','descripcion','estado']}
        if not all(valores[k] for k in ['codigo','nombre','categoria','valor','version']): flash('Completa los campos obligatorios.','error')
        else:
            try:
                model.guardar_parametro(tuple(valores[k] for k in ['codigo','nombre','categoria','valor','version','descripcion','estado']),id)
                flash('Parámetro guardado correctamente.','success'); return redirect(url_for('core01.parametros'))
            except IntegrityError: flash('El código del parámetro ya existe.','error')
    return render_template('modulo01/parametro_form.html',registro=valores,editar=bool(id))

@modulo_01_bp.post('/parametros/<int:id>/eliminar')
def eliminar_parametro(id):
    model.eliminar_parametro(id); flash('Parámetro eliminado.','success'); return redirect(url_for('core01.parametros'))

@modulo_01_bp.route('/usuarios',methods=['GET','POST'])
def usuarios():
    if request.method=='POST':
        try:
            model.asignar(int(request.form['registro_id']),int(request.form['usuario_id']),request.form.get('estado','Asignado').strip() or 'Asignado')
            flash('Usuario asignado correctamente.','success')
        except (ValueError,KeyError,IntegrityError): flash('No se pudo realizar la asignación. Verifica los datos.','error')
        return redirect(url_for('core01.usuarios'))
    return render_template('modulo01/usuarios.html',usuarios=model.usuarios(),asignaciones=model.asignaciones(),registros=model.registros_base())

@modulo_01_bp.get('/auditoria')
def auditoria(): return render_template('modulo01/auditoria.html',eventos=model.auditoria())
