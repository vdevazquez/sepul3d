"""Discriminación del remate de barrotes en tres fotografías libres de la galería."""
from control import *
from lateral import restituir
from scipy.ndimage import gaussian_filter1d,map_coordinates
from scipy.signal import find_peaks
from pathlib import Path
from PIL import Image
from hashlib import sha256
from types import SimpleNamespace
from perfiles import reconstruir
A=data('Ajustes.json')['E']
L=data('Lectura.json')
U=data('Contraste.json')['pareja_2_3']
regiones={25:(186,294),28:(247,289),41:(192,288)}
def brillo(path,n):
    fn=Path(path)/f'{n}_url.jpg'
    assert sha256(fn.read_bytes()).hexdigest()==L[str(n)]['sha256']
    a=np.array(Image.open(fn))
    r=a.shape[1]/960
    return a[-round(200*r):,:round(420*r)].mean(axis=2),r
def bandas(n,v,r,a=A['comun'],sigma=2.,alto=(-13,-6),pasos=6.):
    c=restituir(n,a);f=L[str(n)]['lineas']['6']
    v0=340 if n==41 else 520
    u=np.arange(*regiones[n],1./pasos)
    w=np.arange(-100.,3.05,.125)
    y,x=np.meshgrid(w,u,indexing='ij')
    base=f['ordenada_x240']+(x-240)*f['pendiente']
    # Barrotes verticales rectificados en el análisis por su punto de fuga.
    fuga=c.c+c.f*c.R[:2,2]/c.R[2,2]
    z=x+(fuga[0]-x)/(fuga[1]-base)*y
    l=map_coordinates(v,np.array([(base+y-v0)*r-.5,z*r-.5]),order=1)
    ini=(w>alto[0])&(w<alto[1])
    p=gaussian_filter1d(l,.22*pasos,axis=1)-gaussian_filter1d(l,sigma*pasos,axis=1)
    ref=np.median(p[ini],axis=0)
    # El contraste de cada fila con la plantilla vertical cae al llegar a una pieza horizontal.
    rel=p@ref/(ref@ref)
    idx=find_peaks(-ref,distance=pasos*3.,prominence=np.std(ref)*1.2)[0]
    return w,u,l,ref,p,rel,idx
def linea(n,cambio=0.,recorte=0):
    a,b=regiones[n]
    x=np.linspace(a+recorte,b-recorte,7)
    l=L[str(n)]['lineas']['6']
    return np.column_stack((x,l['ordenada_x240']+(x-240.)*l['pendiente']+cambio))
def cese(w,rel,t):
    # Primera caída sostenida al bajar. El nivel de ruido se prueba por separado.
    normal=np.median(rel[(w>=-9.)&(w<-5.)])
    bajo=rel<t*normal
    i=next(i for i in np.where((w>=-5.5)&bajo)[0]if np.all(bajo[i:i+6]))
    y=w[i-1]+(w[i]-w[i-1])*(rel[i-1]-normal*t)/(rel[i-1]-rel[i])
    return float(y)
def intervalo(x):
    return q(np.quantile(x,[0.,.5,1.],axis=0))
def leer_foto(path,n):
    z,r=brillo(path,n)
    registro=[]
    centros=[]
    for sigma in [1.5,2.,2.7]:
        for alto in [(-13,-6),(-12,-6),(-15,-7)]:
            w,u,l,ref,p,rel,idx=bandas(n,z,r,sigma=sigma,alto=alto)
            registro.extend([cese(w,rel,t)for t in [.4,.5,.6]])
            centros.append(u[idx])
            if alto==(-13,-6)and sigma==2.:
                base=cese(w,rel,.5)
                muestra=idx
                perfil=[(float(x),round(float(a),4))for x,a in zip(w,rel)if -9<=x<0 and x%.25==0]
                picos=u[idx]
    repetidos=[int(sum(np.min(abs(x-c))<.6 for c in centros if len(c)))for x in picos]
    return dict(sha256=L[str(n)]['sha256'],x=regiones[n],y_relativa_px=base,
       variantes_opticas=intervalo(registro),muestras=len(registro),correlacion=perfil,
       minimos_referencia_px=q(picos),repetidos_de_9=repetidos,
       cantidad_de_minimos=intervalo([len(c)for c in centros]))
def ensayo(nv,f,d,estimacion=False):
    from scipy.optimize import least_squares
    from ensayar import reproyeccion
    a=A[nv]
    cams={n:restituir(n,a)for n in f if str(n)in a['camaras']}
    c=np.array(a['bordes'][6]['ez'])
    u=U[nv]
    centro=c+np.array([u['delta_e_central'],u['delta_z_minimax']])
    l={n:linea(n)for n in cams}
    def dif(p,n):
        return reproyeccion(cams[n],.5,c+p,l[n])-reproyeccion(cams[n],.5,c,l[n])-d[n]
    sol=least_squares(lambda p:[dif(p,n)for n in (25,28)],[-.17,.09])
    if estimacion:return centro+sol.x
    comun=centro+sol.x
    test=SimpleNamespace(camaras=cams)
    g={n:linea(n,d[n])for n in cams}
    def ajuste_directo(nn):
        b,k,_=reconstruir(test,{n:g[n]for n in nn},.5)
        return dict(ez=q(centro+b-c),condicion=float(k))
    model=np.array([-.320,110.265])-centro
    datos=dict(sexto_ez=q(centro),relativo_ez=q(comun),delta_m=q(sol.x),
        condicion=float(np.linalg.cond(sol.jac)),directo=ajuste_directo((25,28)),
        residuos_px={n:float(dif(sol.x,n))for n in cams},
        residuos_pie_actual_px={n:float(dif(model,n))for n in cams})
    if 41 in cams:datos['directo_con_2017']=ajuste_directo(cams)
    # Una línea observada es sólo una banda de contraste. Probar, sin fijarla,
    # la hipótesis de barrotes próximos al canto exterior calculado.
    pos={}
    for n in (25,28):
        x=np.array(f[n]['minimos_referencia_px'])
        t=L[str(n)]['lineas']['6']
        y=t['ordenada_x240']+(x-240)*t['pendiente']
        s=cams[n].plano(np.c_[x,y],1,c[0]+sol.x[0])[:,0]
        pos[n]=s
    h=[np.min(abs(x-pos[25]))for x in pos[28]]
    datos['maxima_diferencia_lateral']=float(max(h))
    datos['mediana_diferencia_lateral']=float(np.median(h))
    datos['s_minimos_sin_registro']={n:q(v)for n,v in pos.items()}
    datos['paso_mediano']={n:float(np.median(abs(np.diff(v))))for n,v in pos.items()}
    # Ensayo con la profundidad de la reja fijada. Restituir sólo la cota
    # permite distinguir si la tercera toma reduce la ambigüedad.
    def fijar(e):
        r=least_squares(lambda z:[dif([e-centro[0],z[0]],n)for n in (25,28)],[.09])
        return dict(e=e,z=float(r.x[0]+centro[1]),residuos={n:float(dif([e-centro[0],r.x[0]],n))for n in cams})
    datos['ajuste_z_a_plano_existente']=fijar(-.320)
    datos['ajuste_z_a_fachada']=fijar(0.)
    # Las verticales por sí solas también permiten intentar el corte de rayos
    # en planta, omitiendo la sexta arista. Documentar su inestabilidad.
    def barras(n):
        x=np.array(f[n]['minimos_referencia_px'])
        y=L[str(n)]['lineas']['6']
        r=cams[n].rayos(np.c_[x,y['ordenada_x240']+(x-240)*y['pendiente']])
        v=r[:,0]/r[:,1]
        return cams[n].o[0]-v*cams[n].o[1],v
    s,v=barras(25);t,h=barras(28)
    s=s[-len(t):];v=v[-len(t):]
    de=(s-t)/(h-v)
    th=np.degrees(abs(np.arctan(v)-np.arctan(h)))
    datos['corte_de_minimos']=dict(e=q(de+u['delta_e_central']),angulo_grados=q(th))
    return datos
def evaluar(path):
    fotos={n:leer_foto(path,n)for n in regiones}
    d={n:f['y_relativa_px']for n,f in fotos.items()}
    intentos={nv:ensayo(nv,fotos,d)for nv in A}
    s=list(intentos.values())
    comb=[]
    for u in [0,2]:
        for v in [0,2]:
            dif={n:fotos[n]['variantes_opticas'][i]for n,i in [(25,u),(28,v)]}
            comb.extend(ensayo(nv,fotos,dif,True)for nv in A)
    estadistica=dict(
        relativo_ez=intervalo([x['relativo_ez']for x in s]),delta_m=intervalo([x['delta_m']for x in s]),
        relativo_y_optica_ez=intervalo(comb),directo_2012_ez=intervalo([x['directo']['ez']for x in s]),
        directo_tres_ez=intervalo([x['directo_con_2017']['ez']for x in s if 'directo_con_2017'in x]),
        reserva_2017_px=intervalo([x['residuos_px'][41]for x in s if 41 in x['residuos_px']]),
        actual_px={n:intervalo([x['residuos_pie_actual_px'][n]for x in s if n in x['residuos_pie_actual_px']])for n in fotos},
        correspondencia_s=intervalo([x['maxima_diferencia_lateral']for x in s]),
        z_fijando_e_actual=intervalo([x['ajuste_z_a_plano_existente']['z']for x in s]),
        residual_fijando_e_actual=intervalo([max(abs(y)for y in x['ajuste_z_a_plano_existente']['residuos'].values())for x in s]),
        residual_fijando_e_fachada=intervalo([max(abs(y)for y in x['ajuste_z_a_fachada']['residuos'].values())for x in s]),
        angulos_corte_grados=intervalo([a for x in s for a in x['corte_de_minimos']['angulo_grados']]),
        e_corte_m=intervalo([a for x in s for a in x['corte_de_minimos']['e']]),
        paso_s={n:intervalo([x['paso_mediano'][n]for x in s])for n in (25,28)})
    return dict(estado='Diagnóstico independiente del suelo. Ninguna propuesta de movimiento de la reja, del umbral o de los apoyos.',
        licencia='Adaptación numérica CC BY-SA 4.0. Rowanwindwhistler 2012 y Borjaanimal 2017. Créditos en ../OpticaPuertas/LICENCIAS.md.',
        escala='Fotografías normalizadas a 960 px de anchura. s hacia el norte y e hacia el este del portal. Cota local z sobre 900 m. Resumen con mínimo, mediana y máximo.',
        estadistica=estadistica,lectura=fotos,variantes=intentos)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('carpeta')
    p.add_argument('--guardar',action='store_true')
    a=p.parse_args()
    d=evaluar(a.carpeta)
    print(d['estadistica'])
    if a.guardar:guardar('Reja_estudio.json',d)
