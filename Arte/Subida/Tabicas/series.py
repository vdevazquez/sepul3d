from malla import *
from respaldo import respaldo
import time
v=nuevo();g=consulta(v);test=consulta(v,1.18)
a=leer(D/'Respaldo.json')
ini=time.time()
def casos(forma='U'):
    if forma=='U_evol':return Estimacion(orientar='evol')
    if forma=='U_libre':return Estimacion(orientar='libre')
    if forma=='U_curvo':return Estimacion(orientar='curvo')
    if forma=='U_011':return Estimacion(sigma=.11)
    return Estimacion()
def ejercicio(clave,**op):
    m=g.fit(casos(clave))
    prueba=respaldo(m,test)
    b=dict(a,estimacion=m.ficha(),variantes={'base':{'casos':prueba}})
    u=Injerto(b,**op)
    info=u.comprobar();med=muestras(u.new,v,b)
    d=info['nuevo'];k=med['todos']
    print('%s %.2f %s %s A%.3f >%.3f m Δz%.3f .. %.3f pendientes %.3f ÷ %.3f min%.1e RMS %.3f (%i+ %i−)'%(
        clave,op.get('regular',0.),op.get('parte',1.),op.get('trans',.14),d['area_vertical'],d['area_en_contrapendiente_m2'],info['delta'][0],info['delta'][-1],*d['pendientes_longitudinales'][::4],d['area_min_m2'],100*k['ensayo']['rms'],k['mejoran_1mm'],k['empeoran_1mm']),flush=True)
    return dict(modelo=clave,opciones=op,control=info['nuevo'],delta=info['delta'],medidas=med,longitudes=[t['longitud_ensayo']for t in prueba])
if __name__=='__main__':
    out=[]
    for f in ['U','U_libre','U_evol','U_curvo','U_011']:
        for op in [{},{'regular':.65,'trans':.24},{'regular':1.,'trans':.24},{'regular':.68,'trans':.24,'parte':.7}]:
            try:out.append(ejercicio(f,**op))
            except Exception as exc:print(f,op,type(exc).__name__,str(exc),flush=True)
    salvar('Series_prueba.json',out)
    print('tiempo',time.time()-ini)
