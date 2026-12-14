"""Límite inferior de la holgura entre el tramo aéreo y la cabeza de cada farol."""
from pathlib import Path
import numpy as np,json,hashlib
from tendidos import faroles,G,D,leer,primitivas
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
info=leer(D/'Tendido.json')
estudio={'fuentes':{f.name:sha(f)for f in [D/'Tendido.json',D/'tendidos.py',Path(__file__)]},
         'metodo':'Cabeza de cada farol en las mallas de vidrio y metal. Se encierra en una caja alineada con los ejes locales, excluyendo el brazo horizontal. Se calcula un mínimo sobre el eje del tubo con muestras cada 1 mm o menos. Se descuentan 1 mm de muestreo y el radio del tramo para acotar la distancia entre las superficies. El encuentro proyectado en C72 puede ocultar un espacio real del modelo.',
         'medidas':{}}
for k,ruta in [('Trigo',G.parent/'Referencias/Esquina25_ensayo.glb'),('Barbacana',G/'Norte_ensayo.glb')]:
    estudio['fuentes'][ruta.name]=sha(ruta)
    c=faroles[k]
    extremos=[]
    recuento={}
    for nombre,p,n,col,u,f in primitivas(ruta):
        mat=nombre.split(' · ')[0]
        if mat not in ('Metal','Cristal'):continue
        dentro=np.all((p-c>=np.array([-.27,-.27,-.41]))&(p-c<=np.array([.27,.27,.48])),axis=1)
        sel=f[dentro[f].all(1)]
        if len(sel):
            extremos.extend(p[np.unique(sel)])
            recuento[mat]=len(sel)
    assert recuento['Cristal']==12 and recuento['Metal']>40,recuento
    lo,hi=np.min(extremos,axis=0),np.max(extremos,axis=0)
    q=info['tramos'][k]
    nodos=np.array(q['xyz'])
    ejes=np.concatenate([np.linspace(a,b,int(np.ceil(1000*np.linalg.norm(b-a)))+1)for a,b in zip(nodos,nodos[1:])])
    d=np.linalg.norm(ejes-np.minimum(hi,np.maximum(lo,ejes)),axis=1)
    holgura=float(d.min()-q['radio_m']-.001)
    assert holgura>0
    estudio['medidas'][k]={'centro_cristal_m':c.tolist(),'caras':recuento,
        'caja_m':np.array([lo,hi]).round(6).tolist(),'muestras_eje':len(ejes),'holgura_inferior_m':float(np.floor(1.e4*holgura)/1.e4)}
    print(k,estudio['medidas'][k])
(D/'Faroles.json').write_text(json.dumps(estudio,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
