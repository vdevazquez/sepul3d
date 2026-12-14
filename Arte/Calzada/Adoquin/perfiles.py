"""Cuaderno de los 82 perfiles de la Barbacana para consulta local.
La matriz derivada de puntos de suelo se mantiene separada de las fotos de calle.
"""
from pathlib import Path
import numpy as np
import sys,json
a=Path(__file__).parent.resolve()
sys.path.insert(0,str(a.parent))
from lectura import abrir,xy,piso,A
def generar(path):
    q,meta=abrir(path)
    c=json.loads((a.parent/'Contraste.json').read_text(encoding='utf8'))
    assert meta['sha256']==c['datos']['sha256']
    assert len(q)==c['filtro']['retornos']
    tabla=np.loadtxt(a.parent/'Secciones.csv',delimiter=';',skiprows=1,usecols=(0,4,5,6,7))
    secciones=[]
    for estacion,derecha,izquierda,e,n in tabla:
        puntos=xy(estacion+np.zeros(33),np.linspace(-4,4,33))
        centro=puntos[16]
        assert np.linalg.norm(centro+[437250,4572050]-[e,n])<.00015
        alturas=piso(*puntos.T)+900
        # Ventana de un metro, contacto de suelo, sin duplicados al pasar de perfil.
        grupo=q[(q[:,3]>=estacion-.5)&(q[:,3]<estacion+.5)&(q[:,8]==2)&(abs(q[:,4])<=4)]
        muestras=[[round(v,3),round(z+900,3),int(j),round(x,3),round(y,3)] for x,y,z,_,v,_,j in grupo[:,:7]]
        secciones.append(dict(s=int(estacion),limites=[derecha,izquierda],eje=centro.round(4).tolist(),linea=puntos[[0,-1]].round(4).tolist(),h=alturas.round(3).tolist(),q=muestras))
    assert len(secciones)==82
    d=dict(origen=meta['origen'],fuente=meta['sha256'],umbral=c['filtro']['umbral'],trazado=A.tolist(),
           credito='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es. © Junta de Castilla y León / ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. © OpenStreetMap contributors, ODbL 1.0.',
           columnas='s según el eje de análisis. Datos de suelo en ventanas de 1 m por 8 m. q contiene v en m a la izquierda, altura en m, intensidad, este y norte locales. h es la cota del juego cada 0,25 m desde −4 hasta 4 m. Los extremos de búsqueda de baja intensidad están recortados al intervalo de estudio.',
           secciones=secciones)
    b=json.dumps(d,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    (a/'Perfiles.json').write_bytes(b+b'\n')
    print(len(b),len(secciones),sum(len(s['q']) for s in secciones),'apoyos clasificados')
if __name__=='__main__':generar(sys.argv[1])
