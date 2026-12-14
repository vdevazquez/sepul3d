"""Contraste independiente de alturas con retornos de varias coberturas en el cruce."""
from pathlib import Path
import numpy as np,sys,json,hashlib,os
D=Path(__file__).resolve().parent
modelo=D/'Tendido.json'
sys.path.insert(0,str(D.parents[2]/'Portales'))
import campanas
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
info=json.loads(modelo.read_text(encoding='utf-8'))
fuentes=json.loads((D.parents[2]/'Portales/Ladera/Contraste.json').read_text(encoding='utf-8'))
datos={'creditos':[fuentes[k]for k in ['control','credito']],'tendido':sha(modelo),'prueba':sha(Path(__file__)),
       'campanas':sha(Path(campanas.__file__)),
       'limite':'Se consideran todos los retornos útiles de la ventana, sin puntos suprimidos ni clase 7 en 2025, y se omiten los últimos 45 cm de cada traza junto a cada edificio. Un retorno aislado no identifica la naturaleza del objeto. La falta de retornos tampoco excluye un objeto de perímetro pequeño.',
       'coberturas':[]}
for ano in (2025,2018):
    matriz=campanas.ventana(ano,45.9,54.1,-27.1,-5.9)[:,:4]
    x,y,z,c=matriz.T
    sub=(x>=46)&(x<=54)&(y>=-27)&(y<=-6)&(z>83)&(z<88)
    q=matriz[sub]
    print(ano,'muestras entorno',len(q),q[:1])
    assert len(q)>0
    cobertura={'cobertura':'2025' if ano==2025 else 'Segunda cobertura, celda SE-17','sha256_laz':campanas.FIRMAS[ano],'retornos_en_entorno':len(q),'analisis':{}}
    datos['coberturas'].append(cobertura)
    for k in ('Trigo','Barbacana'):
        p=np.array(info['tramos'][k]['xyz'])
        a=p[0,:2];b=p[-1,:2]
        t=b-a;L=np.linalg.norm(t);t/=L
        s=(q[:,:2]-a)@t
        d=np.abs((q[:,:2]-a)@np.r_[-t[1],t[0]])
        h=np.interp(s,(p[:,:2]-a)@t,p[:,2])
        dz=q[:,2]-h
        cerca=np.sqrt(d*d+dz*dz)
        dentro=(s>.45)&(s<L-.45)
        i=np.flatnonzero(dentro)[np.argsort(cerca[dentro])[:4]]
        r={'retornos_en_caja_20cm':int(np.sum(dentro&(d<.2)&(np.abs(dz)<.2))),
           'retornos_en_caja_40cm':int(np.sum(dentro&(d<.4)&(np.abs(dz)<.4))),
           'cercanos_XY_Z_clase_dist_residuo':np.c_[q[i],d[i],dz[i]].round(4).tolist()}
        cobertura['analisis'][k]=r
        print(k,r['retornos_en_caja_20cm'],r['retornos_en_caja_40cm'],r['cercanos_XY_Z_clase_dist_residuo'][:3])
    for k,r in [('Farol de Trigo',[50.919,-25.031,84.869]),('Farol de Barbacana',[52.751,-8.84,85.12])]:
        d=np.linalg.norm(q[:,:3]-r,axis=1)
        i=np.argsort(d)[:4]
        cobertura['analisis'][k]={'a_menos_de_35cm':int(np.sum(d<.35)),'cercanos_XY_Z_clase_dist':np.c_[q[i],d[i]].round(4).tolist()}
        print(k,cobertura['analisis'][k]['a_menos_de_35cm'],np.c_[q[i],d[i]].round(3).tolist()[:2])
(modelo.parent/'Nube.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
