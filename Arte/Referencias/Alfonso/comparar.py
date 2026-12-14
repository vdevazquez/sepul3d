"""Comparación legible sin servidor. Los cuatro PNG proceden de vistas.py.
Se proyectan las anotaciones, sin reproducir la fotografía del PECH ni el bronce.
"""
from pathlib import Path
import json,hashlib,sys,base64
D=Path(__file__).resolve().parent
def dato(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def preparar():
 a=dato(D/'Ajuste.json')
 tr=dato(D/'Integracion.json')
 assert a['sha256_modelo']==tr['sha256_actual']
 z=dato(D/'Curva.json')['verificacion']
 pe=dato(D/'LecturaPeana.json')
 mu=dato(D/'Prismas.json')
 [peana]=dato(D/'PrismasPeana.json')
 opticas=dato(D/'Opticas.json')
 imgs={k:sha(D/('Vistas/'+k+'.png'))for i in ('Antes','Propuesta')for k in ('Ruta_'+i,'Hastial_'+i)}
 v=dato(D.parents[2]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
 contornos=[{'id':i,'xy':v[i][1][0]}for i in [554,556]]
 ejes=[p for n,clase,p,*meta in dato(D.parents[2]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')if meta[-1]=='32451179']
 assert len(ejes)==1
 c=dato(D.parents[1]/'Geometria/Opticas.json')
 return dict(marcas=a['anotaciones'],camara=opticas,lateral=contornos,via=ejes[0],
       origen=c['C99']['xyz'],eje=c['C99']['frente'],cubiertas=[p['puntos']for p in mu],base=peana['puntos'],
       error=a['lectura']['error_px'],tamano=tr['actual'][0],triangulos=tr['nuevas'],longitud=z['longitud_m'],
       area=pe['encaje_xy_m']['area_m2'],firmas=imgs)
if __name__=='__main__':
 data=json.dumps(preparar(),ensure_ascii=False,separators=(',',':'))
 src=(D/'Comparador.txt').read_text(encoding='utf-8')
 assert src.count('@@DATOS@@')==1
 pagina=src.replace('@@DATOS@@',data)
 (D/'Comparar.html').write_text(pagina,encoding='utf-8')
 if len(sys.argv)==2:
    archivos=[D/'Vistas'/(k+'.png') for k in preparar()['firmas']]
    imgs={p.stem:'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode('ascii') for p in archivos}
    pagina=pagina.replace('const datos=', 'const imagenes='+json.dumps(imgs)+'\nconst datos=')
    for nombre in ['Antes','Propuesta']:
        pagina=pagina.replace("'Vistas/'+k+'_"+nombre+".png'","imagenes[k+'_"+nombre+"']")
    for f in ['LEEME.md','Ajuste.json','Solidos.json']:
        pagina=pagina.replace('href="'+f+'"','href="https://github.com/vdevazquez/sepul3d/blob/main/Arte/Referencias/Alfonso/'+f+'"')
    Path(sys.argv[1]).write_text(pagina,encoding='utf-8')
