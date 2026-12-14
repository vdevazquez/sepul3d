"""Blender 4.3.2. Ensayo de dos volúmenes del codo y el pretil de la Subida El Salvador.
Uso desde cualquier carpeta. Ejecutar medir.py primero solo si se desea rehacer formas.json.
RENDER=1 MUESTRAS=4 blender -b --factory-startup --python-exit-code 1 --python modelo_codo.py
"""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
taller.root=aqui
from taller import *
f=read(aqui/'formas.json')
d=read(aqui/'control.json')
z0=read(aqui.parent/'Nube'/'suelo2025.json')
def zsuelo(p):
    u=(152.5-p[1])*2;v=(152.5+p[0])*2;i=int(u);j=int(v);u-=i;v-=j
    if u+v<=1:return (1-u-v)*z0[i][j]+u*z0[i+1][j]+v*z0[i][j+1]
    return (u+v-1)*z0[i+1][j+1]+(1-u)*z0[i][j+1]+(1-v)*z0[i+1][j]
def P(q,h):return Vector((q[0],q[1],h))
def entre(a,b,t):return a+(b-a)*t
s,c,luces=setup('Subida El Salvador · la casa de los dos balcones y el codo')
s.render.resolution_x=1440;s.render.resolution_y=904
M=Model('Codo_ensayo',(-8.27,18.84,93.7),'Huellas DGC 40227. Vuelo LiDAR PNOA de 13/09/2025 y orto de julio de 2023. Lectura de hechos en vistas exteriores DGC de 13/04/2015. Geometría propia, sin imágenes catastrales. Posiciones aproximadas. Ver Arte/Subida/LEEME.md.')
rd=M.r
def tono(color,a=.91,b=1.07):return scale(color,rd.uniform(a,b))
mortero=col('ad9980');arena=col('d6bf98'); caliza=col('d7bf9c');pardo=col('aa916f');piedra=col('c3af93'); base=col('d5c6b7')
hierro=col('343637');oxido=col('55483a');gutter=col('615851');laton=col('a28657')
cera=col('442f20');nogal=col('60412c');cristal=col('627075');persiana=col('d6d1bc'); barro=col('a1654a')
M.envelope(f['casa'],87.6,base,barro)
M.envelope(f['torre'],95.0,col('b5a389'),col('995c3e'))
def ejes(A,B):
    A=Vector(A);B=Vector(B);t=(B-A).normalized();normal=Vector((-t.y,t.x))
    def fun(p):
        x,y,z=p
        return P(A+x*t+y*normal,z)
    return fun,(B-A).length
def paño(L,a,b,h0,h1,ranuras=(),salida=.045):
    # La modulación de mampuestos es sintética y editable. No se calcan las fotografías.
    paleta=['cbb596','ab957a','dfc9aa','b9a58b','c3b198','c9b396','c6b293','b9ae98','d2bda5','c1ad8d']
    M.box(a,b,-salida,.008,h0,h1,mortero)
    z=h0+.014
    while z<h1-.13:
        altura=min(rd.uniform(.15,.295),h1-z)
        x=a
        while x<b-.053:
            w=min(b-x,rd.uniform(.23,.57));pad=.009
            frente=-(salida+rd.uniform(.012,.034))
            if not any(x+w>l-.02 and x<r+.02 and z+altura>h and z<H for l,r,h,H in ranuras):
                u=rd.uniform(.018,min(.094,w*.28));du=rd.uniform(.013,min(.078,w*.24));lo=z+pad;hi=z+altura-pad
                pol=[(x+u,lo),(x+w-du,lo),(x+w-pad,lo+du*.62),(x+w-pad,hi-u*.46),(x+w-du*.62,hi),(x+u*.58,hi),(x+pad,hi-du*.49),(x+pad,lo+u*.52)]
                M.plate(pol,frente,-salida+.014,tono(col(rd.choice(paleta))))
            x+=w
        z+=altura
def farol(x,y,z,radio=1):
    # Brazo, montante, caja troncopiramidal y sombrerete. Coordenadas de la fachada.
    barra=hierro
    M.box(x-.08,x+.08,y-.04,y+.014,z-.33,z+.26,barra,'Metal')
    M.cyl((x,y,z),(x,y-.88,z),.023,barra)
    M.pipe([(x,y,z-.3),(x,y-.26,z-.23),(x,y-.49,z-.085),(x,y-.74,z)],.013,barra)
    a=y-.71
    M.cyl((x,a,z),(x,a,z-.132),.017,barra)
    def loop(r,h):return [(x+u*r,a+v*r,z+h) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    M.prism(loop(.013,-.118),loop(.225,-.27),barra,'Metal')
    M.prism(loop(.187,-.286),loop(.113,-.618),col('bac3b5'),'Cristal')
    M.prism(loop(.131,-.612),loop(.008,-.738),barra,'Metal')
    for u,v in zip(loop(.201,-.26),loop(.111,-.63)):M.cyl(u,v,.014,barra)
    for h,r in [(-.274,.201),(-.616,.121)]:
        q=loop(r,h);M.pipe(q+[q[0]],.013,barra)
def marco(x,w,z,Z,mode):
    a=x-w/2;b=x+w/2;est=col('b99d77')
    M.box(a,b,-.064,-.037,z,Z,cera,'Madera')
    for h,j in [(a-.115,a+.02),(b-.02,b+.115)]:
        M.box(h,j,-.145,-.028,z-.08,Z+.072,tono(est))
        M.box(h+.014,j-.012,-.151,-.141,z+.01,Z-.012,tono(est))
    for h,j in [(z-.096,z+.036),(Z-.032,Z+.134)]:M.box(a-.124,b+.124,-.153,-.014,h,j,tono(est))
    M.box(a+.025,b-.025,-.091,-.042,z+.028,Z-.017,nogal,'Madera')
    for u,v in [(a+.084,x-.039),(x+.039,b-.084)]:
        M.box(u,v,-.102,-.087,z+.093,Z-.088,cristal if mode!='puerta' else cera,'Cristal' if mode!='puerta' else 'Madera')
        if mode=='puerta':
            for j in range(5):
                h=z+.124+j*(Z-z-.25)/5
                M.box(u+.014,v-.014,-.119,-.092,h,h+(Z-z-.26)/5-.039,tono(nogal),'Madera')
        if mode=='ventana':
            M.box(u,v,-.109,-.096,z+.47,z+.502,nogal,'Madera')
    M.box(x-.032,x+.032,-.112,-.084,z+.036,Z-.055,tono(nogal),'Madera')
    if mode=='puerta':
        M.cyl((x+.122,-.119,z+.96),(x+.122,-.178,z+.96),.025,laton)
        M.sphere((x+.122,-.175,z+.96),.041,laton,'Metal',8,4)
        for t in (a-.205,b+.205):
            M.cyl((t,-.08,Z-.12),(t,-.24,Z-.12),.018,hierro)
            M.cyl((t,-.24,Z-.12),(t,-.24,Z-.236),.017,hierro)
            M.cyl((t,-.24,Z-.185),(t,-.24,Z-.365),.117,gutter,r2=.061)
            M.cyl((t,-.24,Z-.367),(t,-.24,Z-.393),.07,laton,r2=.018)
    elif mode=='ventana':
        for j in range(7):
            t=a+.08+(w-.16)*j/6
            M.cyl((t,-.144,z+.021),(t,-.144,Z-.022),.013,hierro)
        for h in (z+.285,Z-.297):M.box(a,b,-.15,-.132,h-.012,h+.012,hierro,'Metal')
    elif mode=='balcon':
        # Contraventanas y persianas claras respetan la lectura de la vista, a escala aproximada.
        for j in range(2):
            u=a+.042+j*(w-.038)/2;v=u+(w-.121)/2
            M.box(u,v,-.124,-.101,z+.061,Z-.038,persiana,'Madera')
            for n in range(1,int((Z-z-.13)/.055)):
                h=z+.06+n*.055
                M.box(u,v,-.129,-.113,h,h+.006,scale(persiana,.74),'Madera')
        anch=w/2+.24
        M.box(x-anch-.02,x+anch+.02,-.577,-.03,z-.126,z-.034,tono(piedra))
        M.box(x-anch,x+anch,-.54,-.07,z-.034,z-.009,col('8f6e54'))
        M.box(x-anch,x+anch,-.568,-.528,z-.127,z-.077,hierro,'Metal')
        for side in (-1,1):
            t=x+side*anch
            M.cyl((t,-.547,z-.015),(t,-.547,z+.986),.018,hierro)
            M.cyl((t,-.547,z+.943),(t,-.064,z+.943),.021,hierro)
            M.cyl((t,-.547,z+.118),(t,-.064,z+.118),.014,hierro)
            for k in range(1,5):
                y=-.547+k*.095
                M.cyl((t,y,z-.01),(t,y,z+.946),.009,hierro)
            M.cyl((t-side*.12,-.06,z-.38),(t-side*.12,-.412,z-.11),.017,hierro)
        for h,r in [(z+.116,.014),(z+.943,.02)]:M.cyl((x-anch,-.547,h),(x+anch,-.547,h),r,hierro)
        for j in range(1,16):
            t=x-anch+anch*2*j/16
            M.cyl((t,-.547,z-.011),(t,-.547,z+.945),.009,hierro,res=6)
            if j%2==1:M.cyl((t,-.547,z+.401),(t,-.547,z+.531),.021,hierro,res=6,r2=.012)
def casa():
    q=parts[530][1][0]
    M.map,L=ejes(q[7],q[5])
    # La esquina izquierda, dos niveles y cuatro vanos se han leído a pie de fachada.
    # Posiciones y marcos son aproximaciones dimensionales, no un levantamiento.
    ejes_huecos=[(1.47,.964,90.98,93.094,'puerta'),(4.594,1.04,91.395,93.087,'ventana'),(1.47,1.24,93.694,96.015,'balcon'),(4.594,1.22,93.694,96.015,'balcon')]
    huecos=[(x-w/2-.068,x+w/2+.068,z-.054,Z+.074) for x,w,z,Z,_ in ejes_huecos]
    ancho=(Vector(q[6])-Vector(q[7])).length
    paño(L,0,ancho,89.22,96.976,huecos)
    for j in range(19):
        h=89.82+.37*j
        M.box(ancho-.265,ancho+.017,-.096,-.03,h,h+.355,tono(arena))
    M.box(ancho,L,-.054,-.02,88.82,96.91,col('bdb1a4'))
    for args in ejes_huecos:marco(*args)
    M.box(2.567,2.967,-.106,-.061,93.18,93.65,col('bf9677'))
    for j in (-1,1):M.cyl((2.771,-.119,93.53),(2.77+j*.158,-.119,93.209),.008,oxido)
    # Placas sin texto añadido ni nombres privados.
    M.box(5.883,6.53,-.093,-.061,93.6,93.981,col('cdbca2'))
    M.box(ancho+.09,ancho+.53,-.105,-.051,92.097,92.607,col('d6c596'))
    M.box(ancho+.127,ancho+.49,-.119,-.102,92.145,92.58,col('d6d6c9'))
    M.cyl((ancho+.307,-.118,92.507),(ancho+.307,-.124,92.507),.055,oxido,'Esmalte',12)
    farol(.17,-.084,96.455)
    for p,r in [(3.479,.064),(ancho+.673,.041)]:
        M.pipe([(p,-.138,zsuelo(M.map((p,-.138,0)))-.15),(p,-.138,96.478),(p,-.233,96.798),(p,-.242,97.022)],r,gutter,res=10)
        for h in [91.931,93.358,94.705,96.069]:
            M.cyl((p,-.138,h-.027),(p,-.138,h+.027),r+.009,hierro,res=10)
    for j in range(3):
        M.pipe([(0,-.108-j*.012,93.55+j*.064),(1,-.114-j*.012,93.498+j*.064),(3.48,-.157,93.42+j*.052),(5.7,-.142,93.379+j*.044),(ancho-.17,-.109,93.409+j*.044),(ancho-.17,-.109,96.77+j*.032)],.0095,hierro)
    def va(x,z):return (x,-.12,z-.0122*x)
    M.pipe([va(0,96.87),va(L,96.87)],.065,gutter,res=10)
    for j in range(48):
        x=(j+.5)*L/48
        h=97.11-.012*x
        M.cyl((x,.035,h),(x,-.182,h-.069),.071,tono(barro),'Teja',8,r2=.091)
    M.map=Vector
    return ejes_huecos
def torre():
    q=parts[531][1][0]
    h=d['torre_0531']['alero_m']
    M.map,L=ejes(q[0],q[3])
    paño(L,0,L,96.07,h-.162)
    M.map=Vector
    for a,b in zip(q,q[1:]+q[:1]):
        M.map,l=ejes(b,a)
        M.box(0,l,-.11,.02,h-.211,h-.138,pardo)
        M.box(0,l,-.158,.02,h-.128,h-.074,piedra)
        for j in range(18):
            r=l*(j+.5)/18
            M.cyl((r,.092,h-.02),(r,-.197,h-.102),.067,tono(barro),'Teja',8,r2=.087)
        M.map=Vector
        M.cyl(P(a,h+.028),d['torre_0531']['vertice_xyz'],.089,tono(barro),'Teja',9)
def tapia():
    tr=f['pretil']
    for A,B in zip(tr,tr[1:]):
        p,q=Vector(A[:2]),Vector(B[:2]);a,b=Vector(A[2:4]),Vector(B[2:4])
        z1,z2=A[4],B[4]
        def orient(r):
            u,v,z=r
            return P(entre(entre(p,q,u),entre(a,b,u),v),entre(z1,z2,u)+z)
        M.map=orient
        M.box(0,1,.031,.969,-1.23,-.098,mortero)
        for j in range(4):
            u=0;z=-.124-j*.193
            while u<.935:
                k=min(1.,u+rd.uniform(.34,.69))
                M.box(u+.012,k-.008,.005,.995,z-.187,z-.003,tono(rd.choice([arena,piedra,pardo])))
                u=k
        M.box(0,1,.001,.999,-.13,-.028,tono(piedra))
        M.box(0,1,.018,.982,-.037,0,tono(caliza))
    M.map=Vector
def postes():
    poste=f['poste'];z=zsuelo(poste)
    M.map=lambda v:P(Vector(poste)+Vector((v[0],v[1])),z+v[2])
    hormigon=col('aaa18e')
    M.box(-.106,.106,-.105,.105,-.182,5.327,hormigon)
    for h in [.56+i*.307 for i in range(15)]:
        for dy in (-1,1):M.box(-.037,.037,dy*.103,dy*.107,h-.059,h+.059,scale(hormigon,.44))
    M.cyl((-.33,0,5.104),(.33,0,5.104),.021,oxido)
    incr=[]
    for j in (-1,0,1):
        M.cyl((j*.237,0,5.11),(j*.237,0,5.29),.032,hierro)
        M.cyl((j*.237,0,5.19),(j*.237,0,5.23),.062,laton)
        incr.append(M.map((j*.237,0,5.256)))
    M.map=Vector
    to=Vector(parts[531][1][0][3])
    for j,ori in enumerate(incr):
        end=P(to,101.95-j*.172)
        M.cyl(end,end+Vector((.21,-.135,.018)),.021,hierro)
        path=[entre(ori,end+Vector((.21,-.135,.018)),t/19)-Vector((0,0,(.37+.043*j)*sin(pi*t/19))) for t in range(20)]
        M.pipe(path,.009,hierro,res=6)
def arbol():
    # Copa de referencia. Se limita contra la cara exterior de la torre.
    r=f['arbol']; pie=P(r,zsuelo(r));n=Vector((.55409,-.83246,0));ref=P(parts[531][1][0][0],0)
    tronco=col('665440')
    M.cyl(pie-Vector((0,0,.24)),pie+Vector((.035,-.028,3.54)),.156,tronco,'Madera',10,r2=.082)
    for j in range(15):
        th=j*2.399963;z=rd.uniform(3.21,6.154)
        fin=pie+Vector((cos(th)*rd.uniform(.5,2.3),sin(th)*rd.uniform(.58,2.55),z))
        fin+=n*max(0,.71-(fin-ref).dot(n))
        if j<12:
            arr=pie+Vector((.015,-.03,1.71+j*.14))
            M.cyl(arr,fin,.051,tono(tronco),'Madera',6,r2=.017)
        for i in range(9):
            pos=fin+Vector((rd.uniform(-.84,.84),rd.uniform(-.79,.79),rd.uniform(-.58,.69)))
            radio=rd.uniform(.19,.57);pos+=n*max(0,radio-(pos-ref).dot(n))
            tint=tono(col(rd.choice(['58632f','5f702e','8b8233','6d7434','837a40','a68838'])),.64,1.07)
            a=rd.uniform(0,pi)
            loops=[]
            for h,k in [(-.97,.11),(-.12,1),(.92,.12)]:
                loops.append([pos+radio*Vector((k*cos(a+t*tau/5)*rd.uniform(.77,1.22),k*sin(a+t*tau/5)*rd.uniform(.77,1.22),h*rd.uniform(.72,.93))) for t in range(5)])
            for u,v in zip(loops,loops[1:]):M.prism(u,v,tint,'Vegetación',Vector)
            # Puntas y penachos discretos para que la silueta no repita poliedros idénticos.
            for j in range(4):
                punt=loops[1][j]
                ant=loops[1][j+1]
                vec=Vector((rd.uniform(-.13,.13),rd.uniform(-.13,.13),rd.uniform(-.13,.13)))
                r1=(punt+ant)*.5+vec
                M.prism([r1-Vector((.008,0,.127)),r1+Vector((0,.008,-.132)),r1-Vector((0,.008,.127))],[r1+Vector((.136,0,.019)),r1+Vector((-.093,.133,.035)),r1+Vector((-.144,-.138,.009))],scale(tint,rd.uniform(.82,1.35)),'Vegetación',Vector)
huecos=casa();torre();tapia();postes();arbol()
floor2025(s,luces,(-6,20),26)
vistas=[('Casa',(8.09,5.39),(2.15,12.67,93.77),28),('Codo',(-9.28,21.14),(-19.33,33.45,99.16),25),('Bajada',(-17.31,29.52),(-8.91,20.02,95.66),27)]
cams=[]
for nom,xy,obj,focal in reversed(vistas):
    cam=camera(s,luces,P(xy,zsuelo(xy)+1.65),obj,focal);cam.name=nom;cams.append(cam)
info=dict(proyecto='Subida El Salvador · codo',sustituye_visual=[530,531],sobre_parte=[],mobiliario='mobiliario_codo.json',formas='formas.json',control='control.json',descripcion='Dos cuerpos, frente de dos balcones, cubierta de torre, árbol, poste, conexiones y tramo de pretil. Sin número ni posición de peldaños inferidos. Los puntos obtienen Z desde el recorte de clase 2 o desde la cobertura de 2025.',provisional='Vanos, acabados, vuelos, brazo del farol, bajantes, cableado, ancho de pretil, posición del poste y pie de árbol. Los paños no visibles permanecen lisos.',escala_m=1,lectura_pie_camara_m=1.65,creditos=d['credito'])
render=os.environ.pop('RENDER',None)
write(s,M,info)
if render:
    (aqui/'Capturas').mkdir(exist_ok=True)
    s.cycles.samples=int(os.getenv("MUESTRAS",4))
    s.render.resolution_percentage=int(os.getenv("PORCENTAJE",65))
    for cam in cams:
        s.camera=cam;s.render.filepath=str(aqui/'Capturas'/('Codo_'+cam.name+'.png'))
        bpy.ops.render.render(write_still=True)
