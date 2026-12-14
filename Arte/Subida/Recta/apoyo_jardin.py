"""Banda inferior de estudio, con las muestras de 2025 reservadas en sus triángulos originales."""
from jardin import *
from datos import interp,base_grid
def regular(xx,yy):
    return np.c_[-152.5+.5*xx,152.5-.5*yy]
def proteger(w):
    # Se conservan las cuatro esquinas de cada celda con algún dato clasificado como suelo.
    x=np.floor((w.x[w.c2]+152.5)*2).astype(int)
    y=np.floor((152.5-w.y[w.c2])*2).astype(int)
    nodos=np.zeros((611,611),bool)
    for i in [0,1]:
        for j in [0,1]:nodos[y+i,x+j]=True
    return nodos
def ensayo(w,v,datos,t):
    c=np.array(t['diseño']['secciones'])
    g=base_grid()
    j,i=np.meshgrid(np.arange(158,220),np.arange(171,230))
    j=j.ravel();i=i.ravel()
    XY=regular(j,i)
    q,r=(XY-O)@T,(XY-O)@N
    g0=g[i,j]
    bloque=proteger(w)[i,j]
    # Emplear la forma de los dos vuelos en el hueco y el borde exterior. La transición
    # final retrocede de la parcela vecina y respeta los nodos observados por el vuelo nuevo.
    def margen(x):return np.clip(x,0.,1.)
    altura=aplicar(np.clip(q,4.,22.),np.clip(r,.56,3.75),datos)
    sobre=margen((q-9.)/1.1)*margen((19.1-q)/1.8)*margen((4.1-r)/.55)
    borde=margen((q-c[0,0])/.48)*margen((c[-1,0]-q)/.55)*margen((1.45-r)/.54)
    margen_r=margen((r+.23)/.25)
    peso=np.maximum(sobre,borde)*margen_r*~bloque
    z=g0+peso*(altura-g0)
    sel=(abs(z-g0)>.0001)
    g[i[sel],j[sel]]=z[sel]
    ret=np.c_[i,j,XY,g0,g[i,j]][sel]
    assert not np.any(bloque[sel])
    assert np.isfinite(g).all()
    def leer_c2(t):
        m=t.c2
        ini=suelo(t.xy[m]);fin=interp(g,t.xy[m])
        return dict(n=len(ini),alterados=cta(abs(fin-ini)>1.e-6),mediana_abs=round(float(np.median(abs(fin-ini))),6),maximo_abs=round(float(np.max(abs(fin-ini))),6))
    def validar(v):
        p=datos_terreno(v)
        xy0=xy(p[:,0],p[:,1])
        return dict(antes=reporte(p,suelo(xy0)-p[:,2]),despues=reporte(p,interp(g,xy0)-p[:,2]))
    total=leer_c2(w)
    assert total['alterados']==0
    q1=np.linspace(7.5,20.5,53)
    r1=np.linspace(.56,3.75,17)
    m=np.array(np.meshgrid(q1,r1,indexing='ij')).reshape(2,-1).T
    a=zona_central(m)
    antes=suelo(xy(m[:,0],m[:,1]));despues=interp(g,xy(m[:,0],m[:,1]))
    ajuste=aplicar(m[:,0],m[:,1],datos)
    dif=despues-antes
    zonas=dict(filas='índice i, índice j, X local, Y local, Z juego regular, Z de estudio',n=int(len(ret)),
       modificado=cuant(ret[:,5]-ret[:,4]),nodos=red(ret,6))
    salida=entorno()
    salida.update(estado='Ajuste de contexto solo para el archivo aislado. Las esquinas de las celdas que contienen puntos de clase 2 del vuelo de 2025 quedan fijas. Los nodos restantes se mueven en la banda del borde oriental y en el hueco bajo árboles con transiciones.',
       garantia='Cotejo a resolución de la cuadrícula regular. En este paño lateral la malla de soportes de los peldaños no sustituye las celdas regularizadas.',
       control_total_2025=total,actual=validar(w),anterior=validar(v),variacion_hueco=cuant(dif[a]),residuo_del_ajuste_antes=cuant((antes-ajuste)[a]),residuo_del_ajuste_despues=cuant((despues-ajuste)[a]),
       banda=zonas)
    return g,salida
def principal():
    w,v=[situar(Vuelo(k))for k in (25,18)]
    datos=leer(SAL/'Jardin.json')
    t=leer(SAL/'Terraza.json')
    g,sol=ensayo(w,v,datos,t)
    c=np.array(t['diseño']['secciones'])
    q=c[:,0]
    rp=np.arange(-.16,1.02,.04)
    m=np.array([interp(g,xy(q,r))for r in rp])
    apoyo=np.minimum(np.min(m,axis=0)-.46,c[:,6])
    # Cota de cierre bajo la punta del lado exterior y la cuadrícula del contexto.
    inferior=np.minimum(apoyo,aplicar(q,.62*np.ones_like(q),datos)-.42)
    sol['base_ajustada']=red(np.c_[q,inferior],6)
    sol['fuentes'].update({n:sha(SAL/(n+'.json'))for n in ('Jardin','Terraza')})
    print('garantía',sol['control_total_2025'],'nodos',sol['banda']['n'],sol['banda']['modificado'])
    print('2018',sol['anterior']['antes']['hueco'],sol['anterior']['despues']['hueco'])
    print('residuos',sol['residuo_del_ajuste_antes'],sol['residuo_del_ajuste_despues'])
    escribir('Apoyo_jardin.json',sol)
if __name__=='__main__':principal()
