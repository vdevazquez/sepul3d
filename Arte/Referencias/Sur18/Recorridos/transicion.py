from pathlib import Path
import math,sys,gzip,json,collections
def normas(l):return math.sqrt(sum(x*x for x in l))
def estad(l):
 if not l:return None
 l=sorted(l)
 return [round(l[round((len(l)-1)*s)],6)for s in [.5,.9,.95,.99,1]]
def calcular(m):
 d=json.loads(Path(m+'.json').read_text())
 l=json.load(gzip.open(m+'_lectura.gz'))
 p=json.load(gzip.open(m+'.gz'))
 t=[q for q in json.load(gzip.open(m+'_pasos.gz'))if q[1]!=-1]
 cruce=[]
 for i in range(1,len(l)):
    if p[i-1][0]!=p[i][0]:continue
    a,b=l[i-1],l[i]
    if (a[5]>0)!=(b[5]>0):cruce.append(i)
 entorno=sorted({j for i in cruce for j in range(max(1,i-2),min(i+3,len(p)))if p[j][0]==p[j-1][0]==p[i][0]})
 def resumen(filas):
    serie=[]
    for i in filas:
     a,b=l[i-1],l[i]
     q,r=p[i-1],p[i]
     if q[0]!=r[0]:continue
     caso=d['registros'][r[0]]
     nombre=caso['nombre'];hz=caso['hz']
     distancia=normas([r[k]-q[k]for k in range(4,7)])
     pie=normas([r[k]-q[k]for k in range(1,4)])
     relativo=normas([r[k]-q[k]-r[k-3]+q[k-3]for k in range(4,7)])
     incl=abs((r[9]-q[9])-(b[3]-a[3]))*180/math.pi
     yaw=abs((r[8]-q[8])-(b[2]-a[2]))*180/math.pi
     rel=abs(b[8]-a[8]);alpha=abs(b[0]-a[0])
     a0,b0=t[i-1],t[i]
     lateral=abs(b0[12]-a0[12])
     objetivo=normas([b0[k]-a0[k]-b0[k-2]+a0[k-2]for k in (17,18)])
     serie.append(dict(indice=i,caso=r[0],nombre=nombre,hz=hz,pitch=caso['pitch'],zoom=caso['zoom'],distancia=distancia,radio=rel,desviacion=relativo,giro=yaw,inclinacion=incl,visibilidad=alpha,lateral=lateral,objetivo=objetivo,pie=pie,antes=a,despues=b,origen=r[1:4]))
    valores={}
    for k in ('distancia','radio','desviacion','inclinacion','giro','visibilidad','pie','objetivo','lateral'):
      valores[k]=estad([o[k]for o in serie])
    cambios={k+'_'+str(u):sum(s[k]>u for s in serie)for k,lim in [('distancia',[.15,.25,.4,.7,1]),('radio',[.13,.25,.4]),('inclinacion',[3,5,8]),('giro',[2,5]),('visibilidad',[.5,.9]),('objetivo',[.08,.12,.19])]for u in lim}
    top=sorted(serie,key=lambda z:-z['distancia'])[:12]
    return dict(intervalos=len(serie),valores=valores,cambios=cambios,ejemplos=top)
 casos=set(p[i][0]for i in cruce)
 fallos=[d['registros'][i]['nombre']for i in range(d['pasadas'])if i not in casos]
 salida=dict(estudio=m,pasadas=d['pasadas'],lecturas=len(l),errores=d['errores'],pasadas_con_cruce=len(casos),solo_un_lado=fallos,cruce=resumen(cruce),entorno_mas_menos_dos=resumen(entorno),todos=resumen(range(1,len(l))))
 Path(m+'_cambios.json').write_text(json.dumps(salida,ensure_ascii=False,indent=1))
 print(m,d['pasadas'],len(l),'fallos',d['errores'],'sin cruzar',len(fallos),'transiciones',len(cruce))
 for key in ['cruce','entorno_mas_menos_dos','todos']:
    print(key,'metro',salida[key]['valores']['distancia'],'radio',salida[key]['valores']['radio'],'inclinación',salida[key]['valores']['inclinacion'])
 for k in salida['cruce']['ejemplos'][:4]:print(k['indice'],k['nombre'],'mov',round(k['distancia'],4),'rad',round(k['radio'],4),'obj',round(k['objetivo'],4),k['antes'][5:8],k['despues'][5:8])
if __name__=='__main__':
 for m in sys.argv[1:]:calcular(m)
