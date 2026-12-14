"""Compone una ficha local de medición. La ortofoto original se enlaza sin modificarla."""
from medir import *
from math import hypot
def muestras(inicio,fin,banda):
 d=np.array(fin)-inicio;d=d/np.linalg.norm(d)
 n=np.array([-d[1],d[0]])
 c=(np.array(inicio)+fin)/2
 cortes=[c+d*t for t in np.linspace(-4,4,201)]
 contexto,_=datos()
 pts=contexto[abs((contexto[:,:2]-c)@n)<=banda]
 u=(pts[:,:2]-c)@d
 return {'a':vector(cortes[0]),'b':vector(cortes[-1]),'banda':banda,
   'z':vector([cota(q)+900 for q in cortes]),
   'nube':[[flotante(t),flotante(z+900),int(k)]for t,(_,_,z,k) in zip(u,pts)if abs(t)<=4],
   'referencias':[[flotante((q-c)@d),flotante(cota(q)+900)]for q in (np.array(inicio),np.array(fin))]}
def generar():
 C=leer(D/'Contraste.json')
 vias=[q[2]for q in sorted(leer(calles),key=lambda q:str(q[5]))if q[5]in('292739207','292739247')]
 f=leer(parcelas)[571][1][0]
 nube=datos()[1]
 local=lambda q:np.array(q[:2])-[437250,4572050]
 m=C['personajes']
 def un_caso(k):return muestras(local(m[k]['m']['punto']),local(m[k]['p']['punto']),.6)
 par=muestras(local(C['par']['alto']),local(C['par']['bajo']),.42)
 par['referencias'][0][1]=C['par']['alto'][2]
 par['referencias'][1][1]=C['par']['bajo'][2]
 obj={'vias':vias,'edificio':f,'suelo':[vector(p[:3])for p in nube if p[3]==2],
   'cortes':[un_caso('paso15'),un_caso('inicio1'),par]}
 plantilla=(D/'ficha.html.in').read_text()
 (D/'Perfil.html').write_text(plantilla.replace('__DATOS__',json.dumps(obj,separators=(',',':'))))
if __name__=='__main__':generar()
