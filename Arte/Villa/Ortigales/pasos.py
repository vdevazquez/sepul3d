"""Pasarelas alineadas sobre ecos del vuelo y dos vistas del Catastro.
Las contrahuellas se dan como hipótesis donde la separación entre ecos no
permite contarlas. Se conservan las muestras y el control sobre la rasante.
"""
from medidas import *
# Abscisa, ancho, arranque y final a cota constante o (fin de meseta, fin de escalera, z, peldaños).
# Las seis primeras parten de la acera y las cuatro siguientes de la rampa paralela.
lecturas=[
 (3.415,1.56,(-14.35,-12.16,71.16,8)),
 (8.485,1.48,(-13.73,-12.36,71.18,6)),
 (15.03,1.48,(-12.99,-12.02,71.145,3)),
 (20.40,1.51,(-16.01,-15.73,71.16,1)),
 (26.99,1.51,(-15.965,-15.72,71.51,1),(-12.41,-11.83,71.20,2)),
 (32.06,1.55,(-15.90,-15.65,71.815,1),(-12.71,-11.66,71.21,4)),
 (42.45,1.52,(-14.15,-13.43,71.31,3),(-11.74,-11.46,71.17,1)),
 (47.55,1.47,(-14.02,-13.54,71.92,2),(-12.39,-11.13,71.175,4)),
 (54.29,1.60,(-13.99,-11.65,74.055,8)),
 (59.31,1.57,(-14.135,-13.62,73.665,2),(-12.25,-11.635,74.04,2))]
def interp(s,x,k):return float(np.interp(x,[e['u']for e in s],[e[k]for e in s]))
def armado(s):
    estaciones=[]
    for j,(u,w,*esc)in enumerate(lecturas):
        n='AV%02d'%(23-2*j)
        i=836 if j<6 else 837
        t='paso' if j<6 else 'talud'
        h='acera'if j<6 else 'rampa'
        v=interp(s,u,t)-(.205 if j<6 else .26)
        a=interp(s,u,h)-(.003 if j<6 else .004)
        if j<3:a+=[.042,.056,.055][j]
        f=0 if (17.76<u<35.51 or u>50.79) else 5
        A,B=marco(i,f)
        fin=A[1]+(u-A[0])*(B[1]-A[1])/(B[0]-A[0])
        marchas=[];vigas=[]
        fases=[[v,a]];l=v
        for p,q,b,c in esc:
            assert p>=l and q>p and q<fin,(n,p,l,q,fin)
            if p>l:vigas.append([l,p,a])
            fases.append([p,a])
            for k in range(c):
                z1=a+(b-a)*k/c;z2=a+(b-a)*(k+1)/c
                o=p+(q-p)*(k+.5)/c
                marchas.append([o,z1,z2])
                v1=fases[-1][0]if k==0 else p+(q-p)*(k-.5)/c
                vigas.append([v1,o,z1])
                assert abs(z2-z1)<.215,(n,z1,z2)
            v1=marchas[-1][0]if c else p
            vigas.append([v1,q,b])
            fases.append([q,b]);l=q;a=b
        vigas.append([l,fin,a]);fases.append([fin,a])
        macizo=[]
        for u1,u2,z1 in vigas:
            if macizo and abs(macizo[-1][2]-z1)<.000003:
                macizo[-1][1]=u2
            elif u2-u1>.001:macizo.append([u1,u2,z1])
        estaciones.append(dict(id=n,parte=i,tramo=f,u=u,ancho=w,arranque=t,v0=round(v,5),v1=round(fin,5),
            rasante=np.round(fases,6).tolist(),tabicas=np.round(marchas,6).tolist(),mesetas=np.round(macizo,6).tolist(),umbral=round(a,4)))
    # El acceso largo al tercer edificio también es visible de perfil desde el Vado.
    u=75.16;a,b=marco(838,0)
    y=round(float(a[1]+(u-a[0])*(b[1]-a[1])/(b[0]-a[0])),5)
    estaciones.append(dict(id='AV03',parte=838,tramo=0,u=u,ancho=1.65,arranque='explanada',v0=-12.49,v1=y,
        rasante=[[-12.49,74.028],[-10.89,74.032],[y,74.025]],mesetas=[[-12.49,y,74.025]],tabicas=[],umbral=74.025))
    return estaciones
def lienzos(s,ac):
    # Trazado de protecciones laterales. El acceso desde calzada queda entre los dos cuerpos.
    def pasos(k):
        return [(p['u']-.5*p['ancho']-.018,p['u']+.5*p['ancho']+.018)for p in ac if p['arranque']==k]
    def linea(desde,hasta,nivel,z,b,huecos,tipo):
        salida=[]
        q=sorted(set([desde,hasta]+[x for h in huecos for x in h]+[p['u'] for p in s if desde<p['u']<hasta]))
        def r(x,k):return interp(s,x,k)
        for x,X in zip(q,q[1:]):
            if x<desde or X>hasta or any(c<(x+X)/2<d for c,d in huecos):continue
            def pos(x):
                superior=r(x,z)
                alto=r(x,b)if isinstance(b,str)else superior+b
                return [x,r(x,nivel),superior,alto]
            salida.append([*np.round(pos(x),5).tolist(),*np.round(pos(X),5).tolist()])
        return dict(tipo=tipo,segmentos=salida)
    ext=[]
    for u,v,z in zip([86.62,88.65,90.23,91.51,94.14,97.52,99.36,101.65,103.75],[4.92,4.78,4.61,4.28,3.54,3.26,3.22,3.26,3.43],[70.816,70.802,70.927,71.076,71.488,71.978,72.274,72.567,72.884]):
        ext.append([u,v-.055,z,z+.896])
    tramo=lambda l:[a+b for a,b in zip(l,l[1:])]
    # Recortes visibles en las dos perspectivas. La coronación ciega
    # también aparece en los retornos de 2025 junto a la primera farola.
    cornisa=[[x,v,h,c]for x,v,h,c in [
        (60.13,-13.995,73.58,74.55),(60.56,-13.99,73.72,74.582),
        (61.55,-13.984,73.845,74.63),(62.2,-13.978,73.91,74.684),(62.91,-13.977,73.966,74.78),
        (63.62,-13.97,74.014,74.858),(64.57,-13.98,74.098,74.959),
        (65.53,-13.997,74.178,75.035),(66.50,-14.035,74.219,75.137),(67.56,-14.036,74.323,75.188)]]
    antepecho=linea(-6.15,62.52,'paso','acera','antepecho',pasos('paso'),'enlucido')
    for seg in antepecho['segmentos']:
        for j in (0,4):
            q=seg[j]
            # Extremo del pretil entre la rampa y la acera, con ligera
            # inflexión hacia la segunda farola según la fotografía.
            seg[j+1]-=round(float(np.interp(q,[41,55.8,62.52],[.0,.102,.129])),4)
            seg[j+3]-=round(float(np.interp(q,[59,62.52],[0,.049])),5)
    cruce=[[86.725,1.885,70.825,71.796],[89.315,1.825,70.763,71.716],
        [89.524,-.658,70.883,71.821],[89.77,-2.785,70.944,71.893],[89.946,-4.032,71.243,72.19]]
    return [linea(-6.15,63.113,'borde','acera','piedra',[(36.78,37.83)],'caliza'),
            antepecho,
            linea(4.79,60.13,'talud','rampa',.956,pasos('talud'),'proteccion'),
            linea(-6.15,63.15,'extremo','frente',.0,[],'cortado'),
            dict(tipo='vado',segmentos=tramo(ext)),
            dict(tipo='vuelta',segmentos=tramo(cornisa)),
            dict(tipo='testero',segmentos=tramo(cruce))]
def comprobar(ac,s,p,old):
    informes={}
    for nombre,r in [('2025',p),('2018',old)]:
        def evaluar(t):
            x,y,z=r[:,:3].T
            # Ventana que descarta carretera baja, tejado y extremos laterales del pasamanos.
            niveles=np.array(t['rasante'])
            idx=(abs(x-t['u'])<.43*t['ancho'])&(y>=t['v0'])&(y<=t['v1']-.15)&(z>min(niveles[:,1])-.35)&(z<max(niveles[:,1])+.35)
            yy=y[idx];zz=z[idx]
            e=np.interp(yy,niveles[:,0],niveles[:,1])
            return abs(zz-e)
        todos=[evaluar(t)for t in ac]
        informes[nombre]=dict(por_paso={t['id']:stats(e)for t,e in zip(ac,todos)},globales=stats(np.concatenate(todos)))
        print(nombre,informes[nombre]['globales'])
    h=[]
    for i in ac[:6]:
        x=i['u']
        for t in np.arange(x-i['ancho']/2,x+i['ancho']/2,.06):
            z=interp(s,t,'rampa')
            for v in np.arange(interp(s,t,'paso')+.07,interp(s,t,'talud')-.05,.08):
                m=next((z for a,b,z in i['mesetas']if a<=v<=b),None)
                if m is not None:h.append((m-z-.212,i['id'],t,v))
    m=min(h)
    informes['menor_galibo_de_calculo']=dict(metros=round(float(m[0]),4),paso=m[1],u=round(m[2],4),v=round(m[3],4),muestras=len(h))
    print(informes['menor_galibo_de_calculo'])
    return informes
def publicar(d):
    s=leer(aqui/'Perfiles.json')
    ac=armado(s)
    muros=lienzos(s,ac)
    datos=comprobar(ac,s,np.load(d/'eco3.npy'),np.load(d/'eco18.npy'))
    escribir(aqui/'Apoyos.json',datos)
    escribir(aqui/'Accesos.json',dict(estado='Pasos estimados mediante secciones del vuelo de 2025 y cotejo con 2018. El número de escalones y los anchos requieren comprobación a pie.',
       pasos=ac,muros=muros))
    for t in ac:print(t['id'],t['u'],t['v0'],round(t['rasante'][0][1],3),t['umbral'],len(t['tabicas']))
if __name__=='__main__':publicar(Path(sys.argv[1]))
