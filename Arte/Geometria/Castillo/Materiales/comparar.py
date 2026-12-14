"""Comparación local del mismo paño en Blender y de las dos referencias de 2025.

Con --autonomo ruta.html se incluyen todos los PNG y las dos miniaturas
autorizadas dentro del HTML. La versión normal los lee mediante rutas relativas.
"""
from pathlib import Path
import base64,json,hashlib,os,argparse

D=Path(__file__).resolve().parent
G=D.parents[1]
salida=Path(os.environ.get('FABRICA',D))
def leer(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')

fichas=[
    ('Baja','Planta baja','regidor',['PB'],'Paños entre huecos, jambas, dinteles y zócalo de la Casa del Regidor. Las señales, la puerta y sus relieves son comunes a las dos versiones.'),
    ('Altas','Pisos altos','regidor',['P1','P2'],'En los dos pisos varían la escala y el color de los sillares. El escudo y las figuras laterales conservan el volumen de estudio, pendiente de levantamiento.'),
    ('Central','Torre central','regidor',['torreon_central'],'El desarrollo rodea el tambor. Las juntas de la mampostería son una aproximación al aspecto del conjunto. La posición individual de cada piedra sigue sin medirse.'),
    ('Derecho','Torre derecha','castillo',['torreon_derecho'],'Se utiliza la misma mezcla de caliza en los dos torreones. Las fotos y la escena de prueba difieren en exposición y orientación al sol.'),
    ('C108','C108 · Umbral','regidor',['PB'],'Cámara de peatón frente al portal 1. Se conserva el modelo aislado y la rasante gris de ensayo. Las cifras de la tabla proceden del alzado ortogonal de la planta baja.'),
    ('C100','C100 · Plaza','castillo',['PB','P1','P2','torreon_central','torreon_derecho'],'Cámara de peatón desde la plaza. Encuadre ajustado con la referencia de 2025 sobre la rasante actual. Las cifras proceden de los cuatro alzados ortogonales.')]

def construir(autonomo=None):
    vistas=leer(salida/'Vistas.json')
    medidas=leer(salida/'Medidas.json')
    portal=leer(D.parent/'Portal1/Lectura.json')
    assert medidas['entradas']['vistas']==sha(salida/'Vistas.json')
    archivos={}
    def insertar(f,k,h):
        assert sha(f)==h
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
        t=dict(clave=clave,titulo=titulo,foto=foto,grupos=grupos,nota=nota)
        a,b=[vistas['lotes'][v]['vistas'][clave]for v in ('A','B')]
        assert all(a[u]==b[u]for u in ('xyz','mira','focal_mm','giro','tamano_px'))
        for letra,p in [('A',a),('B',b)]:
            k='Vistas/'+p['captura']
            t[letra]=insertar(salida/k,k,p['sha256'])
        t.update(w=a['tamano_px'][0],h=a['tamano_px'][1],focal=a['focal_mm'])
        lista.append(t)
    plantilla=(D/'comparar.tmpl').read_text(encoding='utf-8')
    texto=plantilla.replace('@@vistas@@',js(lista)).replace('@@referencias@@',js(referencias)).replace('@@medidas@@',js(medidas['medianas']))
    texto=texto.replace('@@documentos@@','' if autonomo else '<a href="LEEME.md">Método</a> · <a href="Medidas.json">Medidas</a> · <a href="Contraste.json">Geometría</a>')
    f=Path(autonomo) if autonomo else salida/'Comparar.html'
    f.write_text(texto,encoding='utf-8')
    print(f.name,len(lista),'pares',len(archivos),'imágenes',f.stat().st_size,'bytes')
    return sha(f)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--autonomo',type=Path)
    construir(args.parse_args().autonomo)
