"""Contraste geométrico del frente de España 18 con una toma publicada el 17 de junio de 2026.
Se usan exclusivamente posiciones de referencia y datos de contorno. Los originales se consultaron aparte.
"""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
R=D.parent
sys.path.insert(0,str(R/'Alfonso'))
from base import np,leer,guardar,sha,res,r,parts,suelo,least_squares,P
A,B=np.array(parts[762][1][0])[[3,2]]
W=np.linalg.norm(B-A)
T=(B-A)/W
N=T[[1,0]]*[1,-1]
def uv(q):return (np.array(q)[...,:2]-A)@np.array([T,N]).T
def xy(v):return A+np.array(v)[...,:2]@np.array([T,N])
esquina=uv(parts[802][1][0][2])
pilares=[uv(g['puntos'])for g in leer(R/'mobiliario_sur18.json')+leer(R/'mobiliario_sur19.json')[:1]]
ejes=np.array([p.mean(axis=0)for p in pilares])
# Marcas de contorno en 600 × 711. Horizontal superior, derecha, horizontal inferior e izquierda.
borde=[
 [[40,157],[100,153],[225,143],[320,136],[400,130],[480,120],[555,117]],
 [[595,120],[593,175],[590,240],[588,310],[582,500],[579,594],[578,631]],
 [[40,607],[100,614],[225,626],[320,636],[400,647],[480,653],[555,662]],
 [[24,175],[24,240],[25,310],[25,500],[28,594]]]
viguetas=np.array([[11,121],[88,111],[164,106],[249,99],[341,92],[439,83],[542,72]])
# Rectas desde las testas de madera hacia fuera del soportal.
# x, y, variación dx/dy y peso de lectura. La longitud y el contraste de la traza limitan el peso.
caras=np.array([[150.5,105,1.036,.43],[172.25,105,1.225,.36],[240,98,.893,.95],[257,97,.853,.78],
 [331,89,.530,1.8],[349.25,89,.432,1.4],[427,79,.215,1.08],[449.75,79,.178,1.44],
 [527,70,-.275,1.17],[552.75,70,-.184,1.48]])
# Marcas de bastidores, largueros de la reja extendida y diagonales
maderos=[[81,312],[190,296],[287,296],[379,300],[468,308],[570,300]]
cotas=[[130,530],[226,535],[400,552],[545,555]]
travesano=[[150,272],[226,271],[405,265],[545,261]]
largueros=[[283,300],[310,300],[334,300],[359,300],[384,300],[409,300],
 [435,300],[461,300],[488,300],[514,300],[542,300],[569,300]]
cerrajeria=[[178,437],[179,469],[179,443]]
def camera(p):
    _,_,_,a,b,c=p[:6]
    z=np.array([-np.cos(b)*np.sin(a),-np.cos(b)*np.cos(a),np.sin(b)])
    x=np.array([np.cos(a),-np.sin(a),0])
    y=np.cross(x,z)
    return np.array([x*np.cos(c)-y*np.sin(c),y*np.cos(c)+x*np.sin(c),z])
def proyectar(p,q):
    v=(np.asarray(q)-p[:3])@camera(p).T
    return v[...,:2]/v[...,2,None]*p[6]+p[8:10]
def rect(ancho):
    return np.array([[-ancho/2,0,1],[ancho/2,0,1],[ancho/2,0,0],[-ancho/2,0,0]])
def distancia(pts,a,b):
    linea=np.cross(np.r_[a,1],np.r_[b,1])
    return (np.asarray(pts)@linea[:2]+linea[2])/np.linalg.norm(linea[:2])
def fuga_viguetas():
    a,b,k,w=caras.T
    def error(v):return (a+(v[1]-b)*k-v[0])/(1+k**2)**.5*w
    return least_squares(error,[470,355],loss='soft_l1',f_scale=12).x
fuga=fuga_viguetas()
def fuga_camara(p):
    v=camera(p)[:,1]
    return v[:2]/v[2]*p[6]+p[8:10]
def error_borde(p,muestras=borde):
    q=proyectar(p,rect(p[7]))
    return np.concatenate([distancia(pa,a,b)for pa,a,b in zip(muestras,q,np.roll(q,-1,axis=0))])
def ajustar(f,normal=None,muestras=borde):
    inicial=np.array([.4,1.38,.52,.25,-.05,.011,711.,1.17,300.,417.])if normal is None else normal
    def objetivo(v):
        p=np.insert(v,6,f)if f else v
        return np.r_[error_borde(p,muestras)/1.4,(p[8:10]-[300,355.5])/[45,60],(fuga_camara(p)-fuga)/[24,33]]
    a=least_squares(objetivo,np.delete(inicial,6)if f else inicial,loss='soft_l1',max_nfev=250)
    assert a.success
    return np.insert(a.x,6,f)if f else a.x
def resolver(pts,p,d=0.,eje=1):
    g=(np.asarray(pts)-p[8:10])/p[6]
    k=np.concatenate((g,np.ones_like(g[...,:1])),axis=-1)@camera(p)
    return (d-p[eje])/k[...,eje,None]*k+p[:3]
def resumen(v):
    return dict(n=len(v),min_p05_med_p95_max=res(np.quantile(v,[0,.05,.5,.95,1]))if len(v) else None)
def calibracion(p):
    return dict(parametros=res(p),esquinas_px=res(proyectar(p,rect(p[7]))),
        fuga_px=res(fuga_camara(p)),error_contorno_px=resumen(abs(error_borde(p))))
def lectura(p):
    def x(v):return resolver(v,p)[...,0]/p[7]+.5
    def z(v):return resolver(v,p)[...,2]
    return dict(vigas_x=res(x(viguetas)),vigas_z=res(z(viguetas)),maderos_x=res(x(maderos)),
        panel_z=res(z(cotas)),travesano_z=res(z(travesano)),largueros_x=res(x(largueros)),
        cerradura_x=res(x(cerrajeria)),cerradura_z=res(z(cerrajeria)))

# V positiva hacia la plaza. La esquina 0802 se usa como prueba de tangencia, no como punto de control de obra.
frente=.081
vidrio=.025
def alineacion(p,h,x=297.5,y=375,delta=0,du=0,dv=0):
    # La normal nominal es (0,1). Delta permite ensayar desviaciones del rayo reflejado.
    pi=resolver([x,y],p,d=(vidrio-frente)/h)
    d=pi-p[:3]
    normal=np.array([np.sin(np.radians(delta)),np.cos(np.radians(delta)),0])
    sal=d-2*normal*(normal@d)
    q=pi*h+sal*(esquina[1]+dv-vidrio)/sal[1]
    return esquina[0]+du-q[0]
def margen(p,u,h):
    ojo=np.array([u,frente])+h*p[:2]
    lados=u+np.array([-.5,.5])*h*p[7]
    rayos=u+resolver([[0,385],[599,385]],p)[:,0]*h
    # Suficiente para evitar solapes con cualquier fuste, incluyendo la envolvente cuadrada de los pies.
    izq,der=pilares[1:]
    def lado(col,ext):
        a,b=col.T
        return ojo[0]+(ext-ojo[0])*(b-ojo[1])/(frente-ojo[1])-a
    izquierdo=np.min(lado(izq,rayos[0]))
    derecho=-np.max(lado(der,rayos[1]))
    return min(izquierdo,derecho),min(lados[0],W-lados[1])
def escenarios(parametros):
    variantes=[]
    for p in parametros:
        for h in (2.43,2.52,2.61):
            for giro in range(-4,5):
                for desvio in (-.12,0,.12):
                    for x in (294.5,297.5,300.5):
                        u=alineacion(p,h,x=x,delta=giro,du=desvio)
                        m1,m2=margen(p,u,h)
                        variantes.append([p[6],h,giro,desvio,x,u,u-h*p[7]*.5,u+h*p[7]*.5,m1,m2])
    return np.asarray(variantes)
def resumir(t):
    return dict(centro_u_m=resumen(t[:,5]),izquierda_u_m=resumen(t[:,6]),derecha_u_m=resumen(t[:,7]),
        altura_m=resumen(t[:,1]),ancho_m=resumen(t[:,7]-t[:,6]),margen_pilar_m=resumen(t[:,8]),
        cumple_mitad_occidental=int((t[:,5]>ejes[1,0]).sum()),giro_relativo_grados=resumen(t[:,2]))
def reservar(p):
    out=[]
    for k in range(2):
        usados=[v[k::2]for v in borde];otros=[v[1-k::2]for v in borde]
        q=ajustar(0,p,usados)
        out.extend(abs(error_borde(q,otros)))
    return resumen(out)
def condicionar(p0,holgura=.1):
    # Mantener normal paralela al marco y contacto con el ángulo 0802.
    # Las holguras son hipótesis comprobadas también con otros valores.
    def error(t):
        p=t[:-1];h=t[-1]
        u=alineacion(p,h)
        m1,m2=margen(p,u,h)
        return np.r_[error_borde(p)/1.4,(p[8:10]-[300,355.5])/[45,60],
            (fuga_camara(p)-fuga)/[24,33],(h-2.52)/.09,
            np.minimum([m1-.09,m2-holgura],0)/.01]
    o=least_squares(error,np.r_[p0,2.52],loss='soft_l1',max_nfev=300)
    assert o.success
    h=o.x[-1];p=o.x[:-1];u=alineacion(p,h)
    return p,u,h,dict(holgura_m=holgura,centro_u_m=r(u),alto_m=r(h),ancho_m=r(p[7]*h),
        margen_pilar_tabique_m=res(margen(p,u,h)),**calibracion(p))
def elevar(p,u,h):
    a=lectura(p)
    w=p[7]*h
    j=np.linspace(u-w/2,u+w/2,31)
    # El centro de la galería da una referencia visual de cota. Cerca del muro la malla carece de ecos.
    piso=np.median(suelo(*xy(np.c_[j,np.ones_like(j)*1.25]).T))
    z=np.round(piso+.04,3)
    m1,m2=margen(p,u,h)
    ojo=np.array([u,frente,z])+p[:3]*h
    bases=xy([[u-w*.5,frente],[u+w*.5,frente]])
    assert m1>.05 and m2>.05
    return dict(
        estado='Estudio de la mitad occidental. Hueco sin levantamiento directo. Sin acceso interior.',
        parte=762,origen=res(A),eje=res(T),exterior=res(N),direccion='PZ ESPAÑA 18',
        centro_u_m=r(u),ancho_m=r(w),alto_m=r(h),frente_v_m=frente,cristal_v_m=vidrio,z_local_m=r(z),
        bases_xy_m=res(bases),margen_pilar_m=r(m1),margen_particion_m=r(m2),
        ojo_local_m=res([*xy(ojo),ojo[2]]),camara_medida=res(p),pixeles=[600,711],
        horizontal=a['maderos_x'],zoclo=r(np.median(a['panel_z'])),travesano=r(np.median(a['travesano_z'])),
        cerradura_x=r(np.median(a['cerradura_x'])),cerradura_z=a['cerradura_z'],
        reja=a['largueros_x'],vigas=a['vigas_x'],bajo_vigas=r(np.median(a['vigas_z'])),
        nota='La mira mide la forma del rectángulo. Su tamaño y separación a la medianera son hipótesis. Las caras se expresan como fracción de ancho o altura.')
def contraste(p,e):
    u=e['centro_u_m'];h=e['alto_m']
    z=e['z_local_m']
    # Verificación indirecta. La hipótesis de cristal paralelo es deliberadamente más rígida.
    def reflejo(q):
        v=(np.asarray(q)-[u,frente,z])/h
        v[...,1]=(2*vidrio-2*frente)/h-v[...,1]
        return proyectar(p,v)
    corner=reflejo([*esquina,79.7])
    delta=least_squares(lambda a:[alineacion(p,h,delta=a[0])-u],[1.]).x[0]
    luces=np.diff(e['vigas'])*e['ancho_m']
    return dict(
        esquina_uv_m=res(esquina),esquina_xy_m=res(xy(esquina)),marca_x_px=297.5,
        con_cristal_paralelo_x_px=r(corner[0]),dif_x_px=r(corner[0]-297.5),
        centro_segun_paralelo_m=r(alineacion(p,h)),correccion_normal_equivalente_grados=r(delta),
        distancia_entre_vigas_m=res(luces),altura_bajo_vigas_m=r(e['bajo_vigas']*h),
        nota='Se controla la proyección a Z 79,70 m. La desviación de la normal cuantifica sensibilidad. Inciden también planta, paralelismo, referencia de esquina y óptica.')
def programa():
    p=ajustar(0)
    ensayos=[ajustar(f,p)for f in [520,620,720,820]]
    t=escenarios(ensayos)
    k=t[(t[:,8]>.005)&(t[:,9]>.025)]
    assert len(k)>10
    s,u,h,d=condicionar(p)
    e=elevar(s,u,h)
    doc=dict(
        origen='EPSG:25830. Sumar [437250,4572050,900] m a las coordenadas locales. U desde el lado de Lope Tablada de Diego hacia el 19, V hacia la plaza.',
        lectura='El anuncio 11045 del 17/06/2026 atribuye el local al número 18. Encuadre 600 × 711, sin fecha de cámara acreditada. El artículo consta en ../Pavimentos/Cronologia.csv.',
        huella_foto_consulta='48ac24f0c6442fd498c74aab99314493a09a0e3c1f0320a953fafca54ec56205',
        contraste_pech='Ficha 512, hoja de imagen 329 del PDF del catálogo. La vista lateral permite comparar columnas y calle. No fija las dimensiones del escaparate.',
        huella_pech='6ffce8fb0ed52492c64e937fc72b4f0d0e32a8b6eaef558386ee81eb718bb38c',
        huella_suelo=sha(P/'Arte/Nube/suelo2025.json'),ejes_soportes_uv=res(ejes),
        marcas_px=dict(contorno=borde,testas=viguetas.tolist(),barrotes=largueros),
        orden_parametros='U,V,Z de cámara en unidades de altura, tres ángulos en radianes según camera(), focal en píxeles, relación ancho/alto, centro óptico X Y.',
        fuga_viguetas_px=res(fuga),ajuste=calibracion(p),marcas_alternas_reservadas_px=reservar(p),
        contrapruebas=[calibracion(v)for v in ensayos],lecturas_relativas=lectura(p),
        criterios='Focal 520 a 820 cada 100 px. Alturas 2,43 a 2,61 m cada 9 cm. Desviación de normal de −4 a +4 grados cada grado. Posición de esquina con ±12 cm y lectura de borde con ±3 px. Se prueba el cruce de la esquina y los rayos. Se exige margen de 5 mm al apoyo y de 25 mm al extremo de la parte. Escenarios de sensibilidad sin significado probabilístico.',
        todos=resumir(t),compatibles=resumir(k),
        paralelos=resumir(k[k[:,2]==0]),criterio_ensayo='Ajuste continuo conservando el vidrio paralelo, la tangencia en 0802, una holgura visual de 9 cm al pilar y un remate lateral de 10 cm en la parte 0762. Se pondera la altura hacia 2,52 m por la cota bajo las vigas. El remate y la altura carecen de medición independiente.',
        ajuste_condicionado=d,holguras_alternativas=[condicionar(p,j)[3]for j in (.04,.18,.27)],
        lecturas_ensayo=lectura(s),prueba_residual=contraste(s,e))
    guardar(D/'Cotejo.json',doc);guardar(D/'Escaparate.json',e)
    print('Ensayos',len(k),'de',len(t),'con margen por ambos lados.')
    print(doc['prueba_residual']);print(doc['marcas_alternas_reservadas_px'])
if __name__=='__main__':programa()
