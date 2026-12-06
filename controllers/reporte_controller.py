from flask import Blueprint, render_template, abort, send_file, request
from models import reporte_model
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from io import BytesIO
from datetime import datetime
import hashlib, re, html, os
from reportlab.pdfgen import canvas as _rl_canvas
from reportlab.pdfbase.pdfmetrics import stringWidth as _sw
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.platypus import Flowable, Image
from reportlab.lib.utils import ImageReader

reporte_bp=Blueprint("reportes",__name__)

@reporte_bp.route("/reportes")
def listado_reportes():
    return render_template("reportes/listado.html", reportes=reporte_model.REPORTES_CONFIG)

@reporte_bp.route("/reportes/<int:numero>")
def ver_reporte(numero):
    try: cfg=reporte_model.configuracion_reporte(numero)
    except ValueError: abort(404)
    filtros={k:request.args.get(k,"").strip() for k in ("q","estado","desde","hasta")}
    registros=reporte_model.datos_reporte(numero,filtros)
    resumen=reporte_model.resumen_reporte(numero,registros)
    return render_template("reportes/detalle.html",numero=numero,cfg=cfg,registros=registros,resumen=resumen,filtros=filtros)

# ---------------------------------------------------------------------------
# Diseño visual del PDF imprimible (solo presentación; los datos no cambian)
# ---------------------------------------------------------------------------
_ROSA = "#E71AA9"; _VIOLETA = "#A51BD4"; _TURQUESA = "#079DB4"; _MAGENTA = "#B64B96"
_AZUL = "#171B59"; _TEXTO = "#2D2A4A"; _APAGADO = "#675A7D"; _LINEA = "#E8CFE1"; _CEBRA = "#FFF5FA"
_COLUMNAS_NUMERICAS = {"stock","stock_minimo","costo_unitario","cantidad","stock_resultante","monto","base_imponible","igv","total","meta","valor_actual","valor"}

_COLUMNAS_ESTADO = {"estado","resultado","estado_sunat","estado_conexion","nivel_riesgo"}

# Cada reporte tiene una identidad visual propia para que los diez PDF no parezcan copias.
_ESTILOS_REPORTE = {
    1: {"primario":"#7410A5","acento":"#E71AA9","suave":"#F5EDFF","cebra":"#F1ECFA","linea":"#D9CBE8"},
    2: {"primario":"#087F8C","acento":"#12B8A6","suave":"#E8FAF8","cebra":"#EFF9F8","linea":"#BFE7E2"},
    3: {"primario":"#2364AA","acento":"#48A9E6","suave":"#EAF4FF","cebra":"#F1F7FD","linea":"#C9DDF2"},
    4: {"primario":"#B45309","acento":"#F59E0B","suave":"#FFF6E5","cebra":"#FFFAF0","linea":"#F1D9A8"},
    5: {"primario":"#16794B","acento":"#35B779","suave":"#EAF8F0","cebra":"#F2FAF5","linea":"#C8E7D4"},
    6: {"primario":"#334155","acento":"#64748B","suave":"#F1F5F9","cebra":"#F7F9FC","linea":"#D5DDE7"},
    7: {"primario":"#5B35A5","acento":"#9A70E8","suave":"#F2EDFF","cebra":"#F8F5FF","linea":"#DCCFF7"},
    8: {"primario":"#0E7490","acento":"#06B6D4","suave":"#E7F8FC","cebra":"#F1FAFC","linea":"#BFE7EF"},
    9: {"primario":"#9F2455","acento":"#E0528B","suave":"#FFF0F5","cebra":"#FFF7FA","linea":"#F0C9D9"},
    10: {"primario":"#4338CA","acento":"#818CF8","suave":"#EEF0FF","cebra":"#F6F6FF","linea":"#D5D7FA"},
}



def _mezclar(c1, c2, t):
    a = colors.HexColor(c1); b = colors.HexColor(c2)
    return colors.Color(a.red + (b.red - a.red) * t, a.green + (b.green - a.green) * t, a.blue + (b.blue - a.blue) * t)


def _degradado(c, x, y, w, h, paradas, pasos=100):
    """Dibuja un degradado horizontal con franjas finas (paradas = [(posición, '#hex'), ...])."""
    ancho = w / pasos
    for i in range(pasos):
        t = (i + .5) / pasos; col = _mezclar(paradas[0][1], paradas[-1][1], t)
        for j in range(len(paradas) - 1):
            p0, c0 = paradas[j]; p1, c1 = paradas[j + 1]
            if p0 <= t <= p1:
                col = _mezclar(c0, c1, (t - p0) / (p1 - p0)); break
        c.setFillColor(col); c.rect(x + i * ancho, y, ancho + .6, h, stroke=0, fill=1)



class _LienzoNumerado(_rl_canvas.Canvas):
    """Cabecera corporativa y pie de página visual en todas las páginas."""
    def __init__(self, *args, numero=0, titulo="", estilo=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._numero = numero; self._titulo = titulo; self._paginas = []
        self._estilo = estilo or _ESTILOS_REPORTE.get(numero, _ESTILOS_REPORTE[1])

    def showPage(self):
        self._paginas.append(dict(self.__dict__)); self._startPage()

    def save(self):
        total = len(self._paginas)
        for estado in self._paginas:
            self.__dict__.update(estado); self._decorar(total); super().showPage()
        super().save()

    def _decorar(self, total):
        w, h = self._pagesize
        # Cabecera corporativa en degradado, como la segunda referencia.
        _degradado(self, 0, h-56, w, 56, [(0,_ROSA),(.48,_VIOLETA),(.78,"#6D20B4"),(1,_TURQUESA)], 140)
        # Emblema mecánico simplificado.
        self.saveState()
        self.setStrokeColor(colors.white); self.setLineWidth(2.3)
        self.circle(43,h-28,15,stroke=1,fill=0); self.circle(43,h-28,6,stroke=1,fill=0)
        for ang in range(0,360,45):
            import math
            a=math.radians(ang); x1=43+17*math.cos(a); y1=h-28+17*math.sin(a)
            x2=43+22*math.cos(a); y2=h-28+22*math.sin(a)
            self.line(x1,y1,x2,y2)
        self.restoreState()
        self.setFillColor(colors.white); self.setFont("Helvetica-Bold",20)
        self.drawString(78,h-27,"AUTOASSEMBLY MES")
        self.setFont("Helvetica",8.5)
        self.drawString(79,h-42,"Gestión y Control   |   Centro de Reportes PDF")
        # Usuario, pastilla superior derecha.
        self.setFillColor(colors.HexColor(self._estilo["primario"]))
        self.roundRect(w-105,h-42,88,27,13,stroke=0,fill=1)
        self.setFillColor(colors.white); self.setFont("Helvetica-Bold",9)
        self.drawCentredString(w-61,h-31,"Edith")
        # Pie inferior tipo cinta dinámica.
        _degradado(self,0,0,w,43,[(0,"#8610A7"),(.42,"#5122A6"),(.72,"#167BC2"),(1,_TURQUESA)],120)
        self.setStrokeColor(colors.HexColor("#F02AB4")); self.setLineWidth(4)
        p=self.beginPath(); p.moveTo(0,43); p.curveTo(110,58,210,23,330,42); p.curveTo(455,60,550,17,660,42); p.curveTo(740,54,790,32,w,43); self.drawPath(p,stroke=1,fill=0)
        self.setFillColor(colors.white); self.setFont("Helvetica-Bold",10)
        self.drawString(28,23,"AUTOASSEMBLY MES")
        self.setFont("Helvetica-Oblique",7.5); self.drawString(28,11,"Innovación en Manufactura")
        self.setStrokeColor(colors.white); self.setLineWidth(.6); self.line(245,9,245,34)
        self.setFont("Helvetica",9); self.drawString(263,22,"Reporte de Gestión y Control")
        self.setFillColor(colors.HexColor(self._estilo["primario"]))
        self.roundRect(w-205,10,184,23,11,stroke=0,fill=1)
        self.setFillColor(colors.white); self.setFont("Helvetica-Bold",7.2)
        self.drawCentredString(w-113,19,f"REPORTE {self._numero:02d}  |  PÁG. {self._pageNumber}/{total}")



class _TarjetasResumen(Flowable):
    """Tarjetas KPI grandes con iconos y acentos de color."""
    def __init__(self, items, ancho, alto=66, estilo=None):
        super().__init__(); self.items=items; self.width=ancho; self.height=alto
        self.estilo=estilo or _ESTILOS_REPORTE[1]
    def wrap(self, aw, ah): return self.width,self.height
    def draw(self):
        c=self.canv; n=len(self.items); gap=10; w=(self.width-gap*(n-1))/n
        accents=[self.estilo["primario"],self.estilo["acento"],"#E51C9E","#21B978"]
        pale=[self.estilo["suave"],self.estilo["cebra"],"#FFF0F8","#ECFBF4"]
        for i,(label,value) in enumerate(self.items):
            x=i*(w+gap); accent=accents[i%4]
            c.setFillColor(colors.HexColor(pale[i%4])); c.setStrokeColor(colors.HexColor("#DCCCEB")); c.setLineWidth(.8)
            c.roundRect(x,1,w,self.height-2,15,stroke=1,fill=1)
            c.setFillColor(colors.HexColor(accent)); c.roundRect(x+1,self.height-7,w-2,6,3,stroke=0,fill=1)
            c.setFillColor(colors.HexColor(accent)); c.circle(x+30,self.height/2-1,19,stroke=0,fill=1)
            # pictogramas simples, de alto contraste.
            c.setStrokeColor(colors.white); c.setFillColor(colors.white); c.setLineWidth(1.7)
            cx=x+30; cy=self.height/2-1
            if i==0: # clipboard
                c.roundRect(cx-7,cy-10,14,19,2,stroke=1,fill=0); c.roundRect(cx-3,cy+7,6,4,1,stroke=1,fill=0)
                for yy in (cy+2,cy-3,cy-7): c.line(cx-4,yy,cx+4,yy)
            elif i==1: # warning
                p=c.beginPath(); p.moveTo(cx,cy+11); p.lineTo(cx-11,cy-9); p.lineTo(cx+11,cy-9); p.close()
                c.drawPath(p,stroke=1,fill=0); c.line(cx,cy+4,cx,cy-2); c.circle(cx,cy-6,1,stroke=1,fill=1)
            elif i==2: # database
                c.ellipse(cx-10,cy+5,cx+10,cy+11,stroke=1,fill=0); c.line(cx-10,cy+8,cx-10,cy-8); c.line(cx+10,cy+8,cx+10,cy-8)
                c.arc(cx-10,cy-11,cx+10,cy-4,180,180); c.arc(cx-10,cy-3,cx+10,cy+4,180,180)
            else: # calendar
                c.roundRect(cx-10,cy-9,20,19,2,stroke=1,fill=0); c.line(cx-10,cy+4,cx+10,cy+4)
                c.line(cx-5,cy+12,cx-5,cy+6); c.line(cx+5,cy+12,cx+5,cy+6)
                for xx in (-5,1,6):
                    for yy in (-3,-7): c.circle(cx+xx,cy+yy,0.8,stroke=0,fill=1)
            label=str(label).upper()
            c.setFillColor(colors.HexColor("#55466E")); c.setFont("Helvetica-Bold",7.2)
            c.drawString(x+57,self.height-22,label[:34])
            value=str(value); size=21 if i<3 else 10
            while size>8 and _sw(value,"Helvetica-Bold",size)>w-64: size-=.5
            c.setFillColor(colors.HexColor(_AZUL)); c.setFont("Helvetica-Bold",size)
            c.drawString(x+57,13,value)

class _PortadaReporte(Flowable):
    """Portada editorial amplia: fotografía protagonista, título y ficha del reporte."""
    def __init__(self, numero, titulo, descripcion, foto, ancho, fuente="", total=0):
        super().__init__(); self.numero=numero; self.titulo=titulo; self.descripcion=descripcion
        self.foto=foto; self.fuente=fuente; self.total=total
        self.width=ancho; self.height=180
    def wrap(self, aw, ah): return self.width,self.height
    def draw(self):
        c=self.canv; w=self.width; h=self.height
        # Panel editorial compacto: cada elemento ocupa su propia zona, sin cruces.
        c.setFillColor(colors.HexColor("#FBF8FE")); c.setStrokeColor(colors.HexColor("#E5D7F0")); c.setLineWidth(.9)
        c.roundRect(0,4,w,h-8,15,stroke=1,fill=1)
        _degradado(c,0,h-8,w,4,[(0,_ROSA),(.48,_VIOLETA),(.78,"#7023B7"),(1,_TURQUESA)],120)

        # Navegación en la parte superior izquierda.
        c.setFillColor(colors.HexColor("#F0EAFE")); c.setStrokeColor(colors.HexColor("#D9C8F5"))
        c.roundRect(15,h-31,390,18,9,stroke=1,fill=1)
        c.setFillColor(colors.HexColor(_AZUL)); c.setFont("Helvetica-Bold",7.2)
        c.drawString(27,h-25,"CENTRO DE INTELIGENCIA    /    DOCUMENTO OPERATIVO    /    REPORTE %02d"%self.numero)

        # Fotografía en un marco independiente, sin invadir el título.
        ix=w-360; iy=24; iw=330; ih=116
        c.setFillColor(colors.white); c.setStrokeColor(colors.HexColor("#DCCCEB")); c.setLineWidth(1)
        c.roundRect(ix-5,iy-5,iw+10,ih+10,12,stroke=1,fill=1)
        if self.foto and os.path.isfile(self.foto):
            c.saveState(); path=c.beginPath(); path.roundRect(ix,iy,iw,ih,8); c.clipPath(path,stroke=0,fill=0)
            c.drawImage(ImageReader(self.foto),ix,iy,width=iw,height=ih,preserveAspectRatio=True,anchor="c",mask='auto')
            c.restoreState()
            c.setFillColor(colors.Color(0.08,0.07,0.18,alpha=.78)); c.roundRect(ix+10,iy+8,112,17,8,stroke=0,fill=1)
            c.setFillColor(colors.white); c.setFont("Helvetica-Bold",6.3)
            c.drawCentredString(ix+66,iy+14,"VISTA INDUSTRIAL")
        c.setFillColor(colors.HexColor(_APAGADO)); c.setFont("Helvetica-Oblique",6.2)
        c.drawRightString(ix+iw,iy-13,"FOTOGRAFÍA DEL ENTORNO INDUSTRIAL")

        # Icono y columna de texto izquierda.
        c.setStrokeColor(colors.HexColor("#9718C5")); c.setLineWidth(2.2)
        c.roundRect(17,70,39,50,7,stroke=1,fill=0)
        for yy in (107,96,85): c.line(25,yy,48,yy)
        c.circle(59,72,9,stroke=1,fill=0); c.line(65,66,76,55)

        # Identificador separado del título: evita el texto rosado sobre las letras.
        c.setFillColor(colors.HexColor(_MAGENTA)); c.setFont("Helvetica-Bold",6.8)
        c.drawString(88,137,"AUTOASSEMBLY MES  •  INFORME DE GESTIÓN")
        title_style=ParagraphStyle("hero_title_clean",fontName="Helvetica-Bold",fontSize=21,leading=24,
                                   textColor=colors.HexColor(_AZUL),spaceAfter=0)
        p=Paragraph(html.escape(self.titulo),title_style)
        p.wrapOn(c,ix-105,52); p.drawOn(c,88,82)
        desc_style=ParagraphStyle("hero_desc_clean",fontName="Helvetica",fontSize=8.8,leading=11,
                                  textColor=colors.HexColor("#514565"))
        d=Paragraph(html.escape(self.descripcion),desc_style)
        d.wrapOn(c,ix-105,25); d.drawOn(c,88,62)
        _degradado(c,88,53,max(170,ix-108),2.5,[(0,_ROSA),(.5,_VIOLETA),(1,_TURQUESA)],70)

        # Fuente y cantidad en una línea informativa inferior.
        c.setFillColor(colors.HexColor("#655474")); c.setFont("Helvetica-Bold",6.5)
        c.drawString(88,37,"FUENTE: "+(self.fuente or "MÓDULOS DEL SISTEMA"))
        c.drawString(88,25,"REGISTROS INCLUIDOS: %s"%self.total)



def _tono_estado(valor):
    """Devuelve (fondo, texto) para resaltar estados; None si no aplica."""
    t = str(valor or "").strip().lower()
    if not t or t in ("—", "-"): return None
    if any(p in t for p in ("no conforme", "rechaz", "fallid", "desconect", "inválid", "invalid", "crític", "critic", "vencid", "anulad", "error", "incumpl", "alto")):
        return ("#FDE8EE", "#B4173F")
    if any(p in t for p in ("observ", "pendiente", "medio", "advert", "proceso", "parcial", "alerta")):
        return ("#FFF3DA", "#9A6200")
    if any(p in t for p in ("conforme", "correcto", "activo", "aprob", "emitid", "acept", "conectad", "cerrad", "complet", "vigente", "cumple", "bajo", "operativ", "normal")):
        return ("#E2F7EC", "#17794A")
    return None


@reporte_bp.route("/reportes/<int:numero>/pdf")
def generar_pdf(numero):
    try: cfg=reporte_model.configuracion_reporte(numero)
    except ValueError: abort(404)
    filtros={k:request.args.get(k,"").strip() for k in ("q","estado","desde","hasta")}
    registros=reporte_model.datos_reporte(numero,filtros)
    # En el reporte 08 se excluyen filas totalmente vacías que existen como
    # espacios de demostración en la base de datos; no aportan información y
    # provocan una tabla artificialmente larga.
    if numero == 8:
        campos_visibles = reporte_model.configuracion_reporte(numero)["campos"]
        registros = [r for r in registros if any(r.get(k) not in (None, "", "—") for k in campos_visibles)]
    resumen=reporte_model.resumen_reporte(numero,registros)
    pagina=landscape(A4); ancho_util=pagina[0]-56
    buffer=BytesIO()
    doc=SimpleDocTemplate(buffer,pagesize=pagina,rightMargin=22,leftMargin=22,topMargin=68,bottomMargin=54,
                          title=f"{cfg['titulo']} | AutoAssembly MES",author="AutoAssembly MES")

    # --- Diseño editorial alineado con la segunda referencia visual ---
    e_kicker=ParagraphStyle("kicker",fontName="Helvetica-Bold",fontSize=7.5,leading=10,textColor=colors.HexColor("#C43A9D"))
    e_cierre=ParagraphStyle("cierre",fontName="Helvetica-Oblique",fontSize=7.5,leading=10,textColor=colors.HexColor(_APAGADO),alignment=TA_CENTER)
    fuente=" · ".join(f"M{m:02d}" for m in cfg["modulos"]) if len(cfg["modulos"])<=4 else f"{len(cfg['modulos'])} módulos"
    estilo=_ESTILOS_REPORTE.get(numero,_ESTILOS_REPORTE[1])
    # Cada reporte utiliza su propia ilustración temática. Los diez archivos
    # reporte_01.png ... reporte_10.png son distintos y se comparten entre
    # la tarjeta del listado y la portada del PDF para evitar fotos repetidas.
    _base_static=os.path.join(os.path.dirname(os.path.dirname(__file__)),"static")
    foto_industrial=os.path.join(_base_static,"reportes","ilustraciones",f"reporte_{numero:02d}.png")
    story=[_PortadaReporte(numero,cfg["titulo"],cfg["descripcion"],foto_industrial,ancho_util,fuente,len(registros)),
           Spacer(1,9),
           Paragraph("RESUMEN EJECUTIVO",ParagraphStyle("resumen_kicker",fontName="Helvetica-Bold",fontSize=8,leading=10,textColor=colors.HexColor(_MAGENTA))),
           Spacer(1,4),
           _TarjetasResumen([("Registros encontrados",resumen["total"]),(str(resumen["etiqueta"]),resumen["alertas"]),
                             ("Fuente de datos",fuente),("Generado",datetime.now().strftime("%d/%m/%Y %H:%M:%S"))],ancho_util,64,estilo)]
    e_filtros=ParagraphStyle("filtros",fontName="Helvetica",fontSize=7.5,leading=10,textColor=colors.HexColor(_APAGADO),
                             backColor=colors.HexColor("#F7F1FB"),borderPadding=(4,7,4,7),borderRadius=6)
    nombres_filtro=[("q","Búsqueda"),("estado","Estado"),("desde","Desde"),("hasta","Hasta")]
    aplicados=[f"<b>{n}:</b> {html.escape(filtros[k])}" for k,n in nombres_filtro if filtros.get(k)]
    story.append(Spacer(1,8))
    if aplicados:
        story += [Paragraph("Filtros aplicados  ·  "+"   |   ".join(aplicados),e_filtros),Spacer(1,7)]
    story += [Paragraph("DETALLE DE REGISTROS",ParagraphStyle("detalle_kicker",fontName="Helvetica-Bold",fontSize=9.2,leading=12,textColor=colors.HexColor(_MAGENTA))),Spacer(1,5)]

    # --- Columnas y etiquetas (igual que antes) ---
    keys=cfg["campos"] or ["modulo","codigo","descripcion","estado","created_at"]
    keys=[k for k in keys if any(k in r for r in registros)]
    if not keys: keys=["modulo","codigo","descripcion","estado"]
    labels={"modulo":"Módulo","codigo":"Código","descripcion":"Descripción","estado":"Estado","created_at":"Fecha creación","evento":"Evento","entidad":"Entidad","usuario_actor":"Usuario","resultado":"Resultado","fecha_evento":"Fecha evento","sku":"SKU","producto":"Producto","almacen":"Almacén","stock":"Stock","stock_minimo":"Stock mínimo","costo_unitario":"Costo unitario","tipo_movimiento":"Movimiento","cantidad":"Cantidad","stock_resultante":"Stock resultante","referencia":"Referencia","codigo_inspeccion":"Inspección","area":"Área","tipo_control":"Control","inspector":"Inspector","nivel_riesgo":"Riesgo","fecha_inspeccion":"Fecha inspección","norma":"Norma","fecha_cierre":"Fecha cierre","centro_costo":"Centro costo","orden_produccion":"Orden producción","concepto":"Concepto","moneda":"Moneda","monto":"Monto","periodo":"Periodo","responsable":"Responsable","equipo":"Equipo","sensor_id":"Sensor","variable":"Variable","valor":"Lectura","unidad":"Unidad","estado_conexion":"Conexión","proveedor":"Proveedor","serie":"Serie","numero_comprobante":"Comprobante","tipo_comprobante":"Tipo","cliente":"Cliente","base_imponible":"Base imponible","igv":"IGV","total":"Total","fecha_emision":"Emisión","estado_sunat":"Estado SUNAT","codigo_kpi":"Código KPI","indicador":"Indicador","categoria":"Categoría","meta":"Meta","valor_actual":"Valor actual","frecuencia":"Frecuencia"}
    etiquetas=[labels.get(k,k.replace("_"," ").title()) for k in keys]

    # --- Anchos proporcionales al contenido ---
    ancho_num=24; disponible=ancho_util-ancho_num; pesos=[]
    for k,et in zip(keys,etiquetas):
        largo=max((len(str(r.get(k))) if r.get(k) is not None else 1 for r in registros),default=0)
        pesos.append(min(max(largo,len(et)+2,8),38))
    minimos=[_sw(et.upper(),"Helvetica-Bold",6.8)+16 for et in etiquetas]
    if numero == 8:
        # El reporte 08 ocupa todo el ancho imprimible y queda alineado a la
        # izquierda, debajo del encabezado; no se centra como una tabla angosta.
        ancho_tabla = pagina[0] - 44  # ancho real del frame del documento
        disponible_tabla = ancho_tabla - ancho_num
        pesos_ajustados = [max(p, m * 0.60) for p, m in zip(pesos, minimos)]
        suma_pesos = sum(pesos_ajustados) or 1
        anchos = [disponible_tabla * p / suma_pesos for p in pesos_ajustados]
    else:
        anchos=[disponible*p/sum(pesos) for p in pesos]
        anchos=[max(a,m) for a,m in zip(anchos,minimos)]
        exceso=sum(anchos)-disponible
        if exceso>0:
            holgura=[a-m for a,m in zip(anchos,minimos)]; total_h=sum(holgura)
            if total_h>0: anchos=[a-exceso*h/total_h for a,h in zip(anchos,holgura)]

    # --- Filas ---
    e_enc=ParagraphStyle("enc",fontName="Helvetica-Bold",fontSize=7.6,leading=9.5,textColor=colors.white)
    e_celda=ParagraphStyle("celda",fontName="Helvetica",fontSize=8.7,leading=11.2,textColor=colors.HexColor(_TEXTO))
    e_num=ParagraphStyle("num",parent=e_celda,textColor=colors.HexColor(_APAGADO),alignment=TA_CENTER)
    def _est(base,k): return ParagraphStyle(base.name+"_d",parent=base,alignment=TA_RIGHT) if k in _COLUMNAS_NUMERICAS else base
    filas=[[Paragraph("N°",ParagraphStyle("encn",parent=e_enc,alignment=TA_CENTER))]+
           [Paragraph(html.escape(et.upper()),_est(e_enc,k)) for k,et in zip(keys,etiquetas)]]
    cmds=[]
    for i,r in enumerate(registros,start=1):
        fila=[Paragraph(str(i),e_num)]
        for j,k in enumerate(keys,start=1):
            valor=r.get(k) if r.get(k) is not None else "—"; estilo_celda=_est(e_celda,k)
            if k in _COLUMNAS_ESTADO:
                tono=_tono_estado(valor)
                if tono:
                    estilo_celda=ParagraphStyle("est_"+tono[1],parent=e_celda,fontName="Helvetica-Bold",textColor=colors.HexColor(tono[1]))
                    cmds.append(("BACKGROUND",(j,i),(j,i),colors.HexColor(tono[0])))
            fila.append(Paragraph(html.escape(str(valor)[:250]),estilo_celda))
        filas.append(fila)
    if not registros:
        filas.append([Paragraph("Sin registros para los filtros seleccionados",ParagraphStyle("vacio",parent=e_celda,alignment=TA_CENTER,textColor=colors.HexColor(_APAGADO)))]+[""]*len(keys))
        cmds.append(("SPAN",(0,1),(-1,1)))
    tabla=Table(filas,repeatRows=1,colWidths=[ancho_num]+anchos,cornerRadii=[5,5,0,0],
                hAlign="LEFT" if numero == 8 else "CENTER")
    tabla.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor(estilo["primario"])),
        ("LINEBELOW",(0,0),(-1,0),2,colors.HexColor(estilo["acento"])),
        ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor(estilo["cebra"])]),
        ("LINEBELOW",(0,1),(-1,-1),.45,colors.HexColor(estilo["linea"])),
        ("LINEBEFORE",(1,0),(-1,-1),.35,colors.HexColor(estilo["linea"])),
        ("LINEBELOW",(0,-1),(-1,-1),1.2,colors.HexColor(estilo["acento"])),
        ("TOPPADDING",(0,0),(-1,0),6),("BOTTOMPADDING",(0,0),(-1,0),6),
        ("TOPPADDING",(0,1),(-1,-1),4),("BOTTOMPADDING",(0,1),(-1,-1),4),
        ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6)]+cmds))
    story += [tabla,Spacer(1,8),Paragraph(f"Fin del reporte  ·  {len(registros)} registro(s)",e_cierre)]

    # Dejar que ReportLab distribuya el contenido en páginas legibles.
    # No usar KeepInFrame: al comprimir decenas de filas en una sola hoja,
    # el PDF quedaba diminuto y con grandes espacios en blanco en la impresión.
    # La tabla conserva su encabezado en cada página (repeatRows=1).
    doc.build(story,canvasmaker=lambda *a,**k:_LienzoNumerado(*a,numero=numero,titulo=cfg["titulo"],estilo=estilo,**k))
    data=buffer.getvalue(); digest=hashlib.sha256(data).hexdigest()
    safe=re.sub(r"[^A-Za-z0-9_-]+","_",cfg["titulo"]); filename=f"reporte_{numero:02d}_{safe}_{datetime.now():%Y%m%d_%H%M%S}.pdf"
    reporte_model.registrar_pdf(cfg["titulo"],digest,filename); buffer.seek(0)
    return send_file(buffer,mimetype="application/pdf",as_attachment=request.args.get("download") == "1",download_name=filename)
