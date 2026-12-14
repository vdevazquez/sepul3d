from lidar_o import *
def informar(lo,hi):
    p=(s>=lo)&(s<hi)&(z>111.5)&(z<114.35)&(e>-.92)&(e<.47)&(c==6)
    r=np.c_[s[p],e[p],z[p],k[p],l[p],t[p]]
    if not len(r):return
    print(lo,hi,'n',len(r),'e',np.round(np.quantile(e[p],[0,.25,.5,.75,1]),3),'pulsos',len(set(k[p])))
    print(np.round(r[r[:,0].argsort()],3))
if __name__=='__main__':
    for a,b in [(-4.7,-.05),(-.05,1.82),(1.82,5.4),(5.4,11.5)]:informar(a,b)
def hacer():
    p=(s>=-2.75)&(s<=5.65)&(z>111.5)&(z<114.35)&(e>-.92)&(e<.47)&(c==6)&((s<=-.05)|(s>=1.82))
    puls=k[p];eb=e[p];sb=s[p]
    x=[];y=[]
    for n in np.unique(puls):
        x.append(np.median(sb[puls==n]));y.append(np.median(eb[puls==n]))
    arr=np.array([x,y]).T
    omision=[np.median(np.delete(y,n))for n in range(len(y))]
    e0=json.loads(Path('Cierre_poniente.json').read_text())['e_jamba']
    def cinco(u):return np.quantile(u,[0,.05,.5,.95,1]).round(6).tolist()
    q=dict(criterio='Clase 6 en Z 111,50 a 114,35 y e de menos 0,92 a 0,47. Se excluye el vano de s −0,05 a 1,82. El detalle situado a más de 3 m de una observación no se interpreta como medido.',
        ventana_s=[-2.75,5.65],observaciones=int(p.sum()),pulsos=len(x),extremos_s=cinco(sb),profundidad=cinco(eb),
        pulso_medio=cinco(y),omision_pulso=cinco(omision),norte=cinco(eb[sb<0]),sur=cinco(eb[sb>0]),
        error_abs_muro_actual=cinco(abs(eb)),error_abs_muro_optico=cinco(abs(eb-e0)),e_prueba=e0,
        licencia='Obra derivada de LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL.',
        advertencia='El vuelo aporta apoyos indirectos con diferencias de profundidad en un mismo pulso. No se considera que los ecos de clase 6 midan directamente la jamba o su espesor.')
    Path('Fachada_poniente.json').write_text(json.dumps(q,indent=1,ensure_ascii=False)+'\n')
if __name__=='__main__':hacer()
