"""Visor sin red. --autonomo incorpora las vistas y las dos miniaturas de 2025."""
from pathlib import Path
from PIL import Image
import base64,json,hashlib,os,argparse

D=Path(__file__).resolve().parent
G=D.parents[1]
salida=D
T=D/'Tendidos'
def leer(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def numero(x,d=1):return ('%.*f'%(d,x)).replace('.',',')
def cuadro(titulo,cabecera,filas):return dict(titulo=titulo,cabecera=cabecera,filas=filas)
fichas=[
    ('C108','C108 · Umbral','regidor',['madera','reserva'],'Vista desde la calle con la altura y orientación de C108. La puerta conserva el hueco y el fondo de la versión de partida. En B cada panel tiene un perfil de madera con varios planos de luz y de sombra.'),
    ('Baja','Planta baja','regidor',['madera','reserva'],'Alzado de la planta baja. La tabla compara el ritmo de los paneles en la abertura, rectificada con las cuatro esquinas de cada fotografía.'),
    ('Zocalo','Zócalo','regidor',['capitel','piedra'],'Alzado del zócalo desde la escalinata. Las dos juntas de la izquierda se alinean respecto del pie de jamba y de la arista exterior del mismo tramo de piedra. Se omite la línea inferior que en 2016 oculta el banco.')]
if (T/'Calle.json').exists():
    tomas=leer(T/'Calle.json')['tomas']
    for k,titulo in [('C100','C100 · Tendido'),('C72','C72 · Cornisa')]:
        if k in tomas:
            parte='En la plaza se ven las dos líneas, ambas de menos de un píxel de grosor en el encuadre completo.'if k=='C100'else'El tramo de Barbacana pasa por delante de la esquina de piedra. El del Trigo queda fuera de campo.'
            fichas.append((k,titulo,'castillo',['tramos','vuelo'],parte+' Las lámparas laterales conservan el emplazamiento anterior. Usa las ampliaciones para examinar los encuentros en B.'))
def cuadros(medidas,reserva,zocalo):
    m=medidas['lecturas']
    madera=cuadro('Vano completo · febrero de 2025',['Toma','Paso X','Paso Z','Luma'],[
        [titulo,*[numero(x*100)+' cm'for x in m[k]['paso_estimado_m']],numero(m[k]['luma_p15_50_85'][1])]
        for k,titulo in [('regidor','Frontal'),('castillo','Oblicua'),('A','Base A'),('B','Prueba B')]])
    r=reserva['madera']
    control=cuadro('Control independiente · julio de 2016',['Toma','Paso X','Paso Z'],[
        [titulo,*[numero(x*100)+' cm'for x in r[k]['paso_est_m']]]
        for k,titulo in [('2016','Fotografía'),('A','Base A'),('B','Prueba B')]])
    f=zocalo['regidor']['u_m']
    o=zocalo['castillo']['u_m']
    p=reserva['piedra']
    indicios=cuadro('Coronación a la izquierda · posición desde la arista',['Lectura','Junta 1','Junta 2'],[
        [titulo,*[numero(x,3)+' m'for x in cifras]]for titulo,cifras in [
         ('Frontal de 2025',f[:2]),('Oblicua de 2025',o[:2]),('Desde jamba de 2016',[q['u_desde_jamba_m']for q in p[:2]]),('Prueba B',zocalo['ajuste_izquierda_m'])]])
    desplazamiento=cuadro('Comprobación de la posición · julio de 2016',['Junta','Global','Desde jamba'],[
        ['Izquierda '+str(i+1),numero(100*q['desvio_m'])+' cm',numero(100*q['desvio_desde_jamba_m'])+' cm']for i,q in enumerate(p[:2])]+[
        ['Derecha '+s,numero(100*q['desvio_m'])+' cm','Oculta']for s,q in zip(('alta','baja'),p[2:],strict=True)])
    res=dict(madera=madera,reserva=control,capitel=indicios,piedra=desplazamiento)
    if len(fichas)>3:
        t=leer(T/'Malla.json')['tendidos']
        nombres=('Trigo','Barbacana')
        res['tramos']=cuadro('Tendidos · estudio independiente',['Tramo','Longitud','Paso libre'],[
            [k,numero(t[k]['longitud_m'],2)+' m',numero(t[k]['altura_libre_sobre_rejilla_m'],2)+' m']for k in nombres])
        res['vuelo']=cuadro('Error vertical mediano a 960 px de ancho',['Foto',*nombres],[
            [ano,*[numero(t[k]['lecturas'][ano]['error_abs_med_max_px'][0])+' px'for k in nombres]]
            for ano in ('2016','2018','2025')])
    return res
def textos(tipo):
    principal='Portada incorporada · 64.676 triángulos · Sin tendidos aéreos'
    if tipo=='Zocalo':
        return dict(alcance=principal,epigrafe='Las juntas de la piedra',
        descripcion='La lectura de 2016 situaba el extremo de la jamba 9,7 cm más a la derecha que en el modelo. La segunda columna de control descuenta ese desplazamiento en la misma superficie.',
        limite='La separación entre juntas mide 1,392 m en la proyección de 2016 y 1,414 m en la prueba. Las tablas conservan milímetros para repetir los cálculos. Las cotas físicas continúan pendientes de medición en la plaza.')
    if tipo in ('C72','C100'):
        return dict(alcance='Ensayo opcional · 65.148 triángulos · Trazado y alturas pendientes de comprobación',
        epigrafe='Los cruces sobre la calle',descripcion='Cada curva se contrasta con puntos observados en tres fotografías. El paso libre se calcula sobre la rejilla del terreno. Los dos contactos quedan en los extremos del tramo.',
        limite='El láser de 2017 y 2025 no registró puntos a menos de 40 cm de las líneas propuestas, excluyendo los apoyos. Los faroles ya existentes presentan desviaciones de hasta 27 píxeles. La fotografía y el modelo no bastan para medir los anclajes.')
    return dict(alcance=principal,epigrafe='El ritmo de los cuarterones',
        descripcion='El paso es la distancia aparente entre motivos repetidos de la madera. X indica la horizontal y Z la vertical. La luma es la mediana de la claridad de la puerta, de 0 a 255.',
        limite='La comprobación de 2016 excluye la esquina oculta y mide solo la hoja izquierda para el paso horizontal. Las medidas de Blender se toman en el alzado. La iluminación, la exposición y las sombras de las fotografías difieren de las del estudio.')
def recortes(k):
    if k=='Zocalo':return dict(regidor=[.022,.70,.82,.253],castillo=[.246,.683,.53,.184])
    if k in ('C72','C100'):return dict(regidor=[.01,.18,.98,.53],castillo=[.004,.387,.992,.279])
    return dict(regidor=[.348,.622,.302,.288],castillo=[.441,.629,.203,.208])
def construir(autonomo=None):
    vistas=leer(D/'Vistas.json')
    medidas=leer(D/'Medidas.json')
    reserva=leer(D/'Reserva.json')
    zocalo=leer(D/'Zocalo.json')
    assert reserva['Zocalo.json']==sha(D/'Zocalo.json')
    portal=leer(D.parent/'Portal1/Lectura.json')
    archivos={}
    def insertar(f,k,h):
        assert sha(f)==h,k
        archivos[k]=h
        if not autonomo:return k
        tipo='image/jpeg' if f.suffix=='.jpg'else 'image/png'
        return 'data:'+tipo+';base64,'+base64.b64encode(f.read_bytes()).decode('ascii')
    referencias={}
    for k,titulo in [('regidor','Casa del Regidor'),('castillo','Castillo de Fernán González')]:
        f=G.parent/'Referencias/Fotografias'/(k+'.jpg')
        ref=portal['fotos'][k]
        src=insertar(f,'../../../Referencias/Fotografias/'+f.name,ref['miniatura_sha256'])
        origen='https://commons.wikimedia.org/wiki/File:Fachada_de_la_Casa_del_Regidor,_Sep%C3%BAlveda.jpg' if k=='regidor'else ref['origen']
        referencias[k]=dict(titulo=titulo,archivo=src,px=ref['miniatura_px'],origen=origen)
    lista=[]
    for clave,titulo,foto,grupos,nota in fichas:
        t=dict(clave=clave,titulo=titulo,foto=foto,grupos=grupos,nota=nota,recorte=recortes(clave),**textos(clave))
        if clave in ('C72','C100'):
            vv=leer(T/'Calle.json')
            assert vv['ensayo']==sha(T/'Tendido.glb')
            # Las tomas históricas pertenecen a la escena anterior. Una
            # regeneración utiliza la misma pareja de mallas en la actual.
            origen=leer(T/'Origen.json')
            if sha(T/'Calle.json')==origen['calle']:
                assert vv['control_blend']==origen['montaje']['sha256']
                assert vv['ensayo']==origen['tendido'] and vv['tomas']==origen['capturas']
                assert origen['lotes']['Castillo']['sha256_glb']==sha(D.parent/'Materiales/Fabrica.glb')
                assert origen['control_opticas']==sha(G/'Opticas.json')
            else:
                assert vv['control_blend']==sha(G/'Estudio_Sepulveda.blend')
                assert vv['base_fabrica']==sha(D.parent/'Materiales/Fabrica.glb')
                assert vv['script']==sha(T/'calle.py')
            vista=vv['tomas'][clave]
            imagenes=[]
            for letra,sig in [('A','base'),('B','sha256')]:
                k='Tendidos/Calle/'+clave+'_'+letra+'.png'
                t[letra]=insertar(D/k,k,vista[sig])
                with Image.open(D/k)as im:imagenes.append([*im.size,im.info.get('cycles.ViewLayer.samples')])
            assert imagenes[0]==imagenes[1]
            t.update(w=imagenes[0][0],h=imagenes[0][1],focal=vista['focal'])
        else:
            a,b=[vistas['lotes'][v]['vistas'][clave]for v in ('A','B')]
            assert all(a[u]==b[u]for u in ('xyz','mira','focal_mm','giro','tamano_px'))
            for letra,p in [('A',a),('B',b)]:
                k=Path(os.path.relpath((D/'Vistas'/p['captura']).resolve(),D)).as_posix()
                t[letra]=insertar(D/k,k,p['sha256'])
            t.update(w=a['tamano_px'][0],h=a['tamano_px'][1],focal=a['focal_mm'])
        lista.append(t)
    plantilla=(D/'comparar.tmpl').read_text(encoding='utf-8')
    texto=plantilla.replace('@@vistas@@',js(lista)).replace('@@referencias@@',js(referencias)).replace('@@medidas@@',js(cuadros(medidas,reserva,zocalo)))
    texto=texto.replace('@@documentos@@','' if autonomo else '<a href="LEEME.md">Método</a> · <a href="Medidas.json">Medidas</a> · <a href="Reserva.json">Control de 2016</a>')
    f=Path(autonomo) if autonomo else D/'Comparar.html'
    f.write_text(texto,encoding='utf-8')
    print(f.name,len(lista),'pares',len(archivos),'imágenes',f.stat().st_size,'bytes',flush=True)
    return sha(f)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--autonomo',type=Path)
    construir(args.parse_args().autonomo)
