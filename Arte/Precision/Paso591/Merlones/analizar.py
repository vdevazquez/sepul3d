"""Agrupar retornos altos. Las alturas bajas no participan en el ajuste de paso."""
from alto import *
import csv
ficha=json.loads(P.read_text())
limite=ficha['solape_norte']['intervalo_u_m'][0]
tope=ficha['solape_norte']['ultimo_u_integrable']
m=estrecha&(u<limite)
b=ancha&(z>86.4)&(z<86.93)
g=np.flatnonzero(m)
g=g[np.argsort(u[g])]
grupos=np.split(g,np.where(np.diff(u[g])>.55)[0]+1)
assert len(g)==75 and len(grupos)==12
r=lambda v:round(float(v),6)
centrum=np.array([(min(u[j])+max(u[j]))*.5 for j in grupos])
k=np.arange(len(grupos))
paso,origen=np.polyfit(k,centrum,1)
model=origen+paso*k
def fase(v):return np.abs(((v-origen+paso/2)%paso)-paso/2)
def valorar(a):
    return {'n':int(sum(a)),'mediana_distancia_a_centro_m':r(np.median(fase(u[a]))),'dentro_0525':int(sum(fase(u[a])<=.525)),'fuera_0525':int(sum(fase(u[a])>.525)),'min_max_u':[r(min(u[a])),r(max(u[a]))]}
vacios=np.array([min(u[y])-max(u[x])for x,y in zip(grupos,grupos[1:])])
saltos=np.concatenate([np.diff(u[j])for j in grupos])
ajuste={'n':len(g),'grupos':len(grupos),'centro0':r(origen),'paso_m':r(paso),'residuo_max_abs_m':r(max(abs(centrum-model))),
        'intervalo_mediana_m':r(np.median(np.diff(centrum))),'max_hueco_interno_m':r(max(saltos)),
        'min_separacion_externa_m':r(min(vacios)),'max_separacion_externa_m':r(max(vacios)),
        'validacion':{'altos_hasta_0585':valorar(m),'bajos_hasta_0585':valorar(b&(u<limite)),'altos_tras_0585':valorar(estrecha&(u>=limite)),'bajos_tras_0585':valorar(b&(u>=limite))}}
loco=[]
for i in k:
 a,c0=np.polyfit(k[k!=i],centrum[k!=i],1)
 loco.append((r(a),r(centrum[i]-a*i-c0)))
ajuste['excluir_un_grupo']={'paso_min_max_m':[r(min(k for k,q in loco)),r(max(k for k,q in loco))],'residuo_max_abs_m':r(max(abs(q)for k,q in loco))}
origen_xy=np.array(ficha['O_local']);t=np.array(ficha['T']);n=np.array(ficha['N'])
def fila(j):
 v=grupos[j]
 x0,x1=min(u[v]),max(u[v])
 centro=centrum[j]
 alza=np.median(z[v])
 vacio=(u>x1)&(u<(min(u[grupos[j+1]])if j+1<len(grupos)else limite))&b
 base=np.median(z[vacio])
 wmin,wmax=min(w[v]),max(w[v])
 assert vacio.any()
 return {'id':f'M{j+1:02d}','n_alto':int(len(v)),'u_centro':r(centro),'u_ajuste':r(model[j]),'u_primero':r(x0),'u_ultimo':r(x1),'w_min':r(wmin),'w_med':r(np.median(w[v])),'w_max':r(wmax),
         'z_min':r(min(z[v])),'z_med':r(alza),'z_max':r(max(z[v])),'n_hueco_despues':int(sum(vacio)),'z_hueco_med':r(base),'resalto':r(alza-base),
         'estado':'control truncado por límite de terreno'if x1>tope else 'grupo completo','u_ensayo_min':r(max(.5,centro-.525)),'u_ensayo_max':r(min(tope,centro+.525))}
filas=[fila(i)for i in k]
def guardar():
 o={'fecha':'2026-12-14','crs':'EPSG:25830, metros locales tras restar (437250,4572050,900). Z local = H−900.', 'O':origen_xy.tolist(),'T':t.tolist(),'N':n.tolist(),'w':'hacia el plano alto, oeste. XY = O + T × u + N × w.', 'fuentes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [F,P,D/'analizar.py',D/'alto.py']},'creditos':ficha['credito'],'limites':'Clasificación automática 4/5, una pasada de 2025. Separación por huecos entre ecos, ancho aparente, coronación y posición transversal pendientes de restitución terrestre. El recorte del terreno termina en u=21,5, antes de la huella 0585. El duodécimo queda incompleto. Hipótesis de ancho 1,05 m para control, no levantamiento de las aristas.','ajuste':ajuste,'grupos':filas}
 (D/'Grupos.json').write_text(json.dumps(o,indent=1,ensure_ascii=False,allow_nan=False)+'\n')
 with (D/'Grupos.csv').open('w',encoding='utf-8-sig')as f:
  w0=csv.DictWriter(f,fieldnames=filas[0],delimiter=';')
  w0.writeheader();w0.writerows(filas)
 print(json.dumps(ajuste,ensure_ascii=False))
if __name__=='__main__':guardar()
