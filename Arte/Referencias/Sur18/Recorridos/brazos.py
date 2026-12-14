import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from recorte import *
def preparar():
 lotes=[];idx=[];tags=[]
 for numero in (16,17,18,19,24):
    f=R/f'Sur{numero}_ensayo.glb'
    for mat,o in leer_lote(f).items():
        t=(o['caras']['POSITION']+o['t'])[:,:,[0,2,1]]*[1,-1,1]
        l=((t.max(axis=1)>[59.,-61.,74.])&(t.min(axis=1)<[100.,-22.,89.])).all(axis=1)
        lote=t[l]
        if len(lote):lotes.append(lote);idx.extend([numero]*len(lote));tags.extend([mat]*len(lote))
 return np.concatenate(lotes),np.array(idx),np.array(tags)
def zona(n,tag,tri):
 if n!=24:return f'{n} {tag}'
 if tri[:,2].max()<=81.30 and tag=='Piedra':return '20 pilar'
 if tri[:,2].min()>=81.24 and tri[:,2].max()<81.67:return '20 vigas y forjados'
 return f'20..24 {tag}'
def analizar(nombre,malla):
 t,n,tag=malla
 lineas,g=trazas(Path(nombre))
 doc=leer(Path(nombre+'.json'))
 origen=lineas[:,1:4].copy();origen[:,2]+=lineas[:,7]
 o=consulta(origen,lineas[:,4:7],t)
 a={}
 for i,j,pt,v in o:
    if i not in a or v<a[i][0]:a[i]=(v,j,pt)
 def reg(i):return doc['registros'][int(lineas[i,0])]['nombre']
 cuenta=Counter(zona(n[j],tag[j],t[j])for v,j,pt in a.values())
 nombres=Counter(reg(i)for i in a)
 print(nombre,'obstrucciones',len(a),cuenta,'cruces',nombres.most_common(5),flush=True)
 for g in cuenta:
    i=next(i for i,(v,j,pt)in a.items()if zona(n[j],tag[j],t[j])==g)
    print(g,i,reg(i),'muestra',a[i][-1],flush=True)
 return dict(lecturas=len(lineas),obstrucciones=len(a),grupos=dict(cuenta),cruces=dict(nombres))
if __name__=='__main__':
 t=preparar()
 sal={k:analizar(k,t)for k in sys.argv[1:]}
 guardar(Path('Lineas.json'),sal)
 assert all(o['obstrucciones']==0 for o in sal.values())
