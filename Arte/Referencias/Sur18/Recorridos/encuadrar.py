from pathlib import Path
import gzip,json,sys
def pct(l):
 if not l:return None
 l=sorted(l)
 return [round(l[round((len(l)-1)*s)],6)for s in [0,.05,.5,.95,1]]
def medir(n):
 raw=json.load(gzip.open(n+'_cabeza.gz'))
 lector=json.load(gzip.open(n+'_lectura.gz'))
 d=json.load(open(n+'.json'))
 assert len(raw)==len(lector)==d['lecturas']
 for cabeza,r in zip(raw,lector):assert abs(cabeza[0]-r[0])<1.e-6
 def informe(v):
    visible=[q for q in v if q[0]>0]
    fuerte=[q for q in visible if q[0]>=.5]
    estables=[q for q in visible if q[0]>=.99]
    def control(filas):
       return dict(cuadros=len(filas),centro_pantalla_16x9=sum(abs(q[7])<=16/9 and abs(q[8])<=1 for q in filas),
         centro_pantalla_9x16=sum(abs(q[7])<=9/16 and abs(q[8])<=1 for q in filas),
         centro_visible_vertical=sum(abs(q[8])<=1 for q in filas),
         fuera_por_arriba=sum(q[8]>1 for q in filas),fuera_por_abajo=sum(q[8]<-1 for q in filas),
         caja_completa_16x9=sum(min(q[3]+16/9,16/9-q[4],q[5]+1,1-q[6])>=0 for q in filas),
         caja_mas_cerca_52mm=sum(q[1]<=.052 for q in filas),con_vertices_a_menos_de_52mm=sum(q[-1]>0 for q in filas),
         z_minima_caja_m=pct([q[1]for q in filas]),x_centro_16x9=pct([q[7]*9/16 for q in filas]),
         y_centro=pct([q[8]for q in filas]),proporcion_vertical=pct([.5*(q[6]-q[5])for q in filas]))
    return dict(cuadros=len(v),ocultos=len(v)-len(visible),visibles=control(visible),al_menos_mitad=control(fuerte),casi_opacos=control(estables))
 modos={'todo':informe(raw)}
 for k in ('normal30','normal60','normal120','Suave','Extremo'):
    v=[s for r in d['registros']if (r['clase']=='WASD'and k=='normal'+str(r['hz']))or k==r['clase']for s in raw[r['inicio']:r['fin']]]
    if v:modos[k]=informe(v)
 Path(n+'_optica.json').write_text(json.dumps(modos,ensure_ascii=False,indent=1))
 m=modos['todo'];f=m['al_menos_mitad'];v=m['visibles']
 print(n,'lecturas',len(raw),'oculta',m['ocultos'],'mitad',f['cuadros'],'visible 16:9',f['centro_pantalla_16x9'],'9:16',f['centro_pantalla_9x16'],'caja16:9',f['caja_completa_16x9'],'near',v['con_vertices_a_menos_de_52mm'],'min',v['z_minima_caja_m'][0])
if __name__=='__main__':
 for m in sys.argv[1:]:medir(m)
