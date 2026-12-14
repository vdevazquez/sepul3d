"""Procedimiento de Blender para el hueco occidental de España 18. Usar desde modelo_sur18.py.
La piedra se retranquea dentro del frente ya existente. Se mantienen los cinco materiales del lote.
"""
from pathlib import Path
from math import hypot
import bpy
import json
from taller_plaza import col,scale
D=Path(__file__).resolve().parent
def leer(n):return json.loads((D/n).read_text(encoding='utf-8'))
def local(F,unica=False):
    p=leer('Escaparate.json')
    x0=p['centro_u_m'];w=p['ancho_m'];h=p['alto_m'];z0=p['z_local_m']
    a=x0-w/2;b=x0+w/2;z1=z0+h
    metal=col('4e392d');hierro=col('2c241e');luz=col('86624c')
    roble=col('975931');roble2=col('ab7144');viga=col('5d3b24')
    cal=col('caaa8b');fondo=col('372b24');sombra=col('684730')
    # Las profundidades de los perfiles se limitan al espesor del paño previo. Sin acceso a un interior.
    def caja(x,y,u,v,z,r,c,m='Piedra'):
        assert x<y and u<v and z<r
        F.box(x,y,-v,-u,z,r,c,m)
    for x,y,z,r in [(.011,a,77.118,81.406),(b,F.W-.013,77.118,81.406),
                    (a,b,77.118,z0),(a,b,z1,81.406)]:
        caja(x,y,-.008,.071,z,r,cal)
    caja(a,b,.071,.085,z0-.134,z0,col('e3c9ac'))
    caja(a,b,.005,.014,z0,z1,fondo,'Madera')
    # Dos bandas horizontales de vidrio. Los travesaños, perfiles y cuarterones ocupan su altura visible.
    ejes=[a+x*w for x in p['horizontal']]
    xes=[a+.009]+ejes
    d=p['cristal_v_m']
    zc=z0+p['zoclo']*h;zt=z0+p['travesano']*h
    for i,(l,r) in enumerate(zip(xes,xes[1:])):
        # Mantener una lectura fría y continua del vidrio. Se omiten los reflejos de coches y transeúntes.
        for za,zb in [(zc,zt),(zt,z1-.035)]:
            caja(l,r,.014,d,za,zb,col('718381'if i%2 else '6b7b7c'),'Cristal')
            posiciones,_,colores=F.M.mesh['Cristal']
            for ind in range(len(colores)-8,len(colores)):
                altura=(posiciones[ind].z+F.M.center.z-zc)/(z1-zc)
                colores[ind]=scale(colores[ind],.53+altura*.84)
        caja(l,r,.014,.033,z0+.037,zc,roble,'Madera')
        ll,rr=l+.052,r-.052
        if rr-ll>.035:
            caja(ll,rr,.033,.036,z0+.095,zc-.051,sombra,'Madera')
            # Los cuarterones llevan biseles propios. Sin carteles ni rotulación temporal.
            LL,RR=ll+.013,rr-.013
            def panela(m,y):
                return [(LL+m,y,z0+.11+m),(RR-m,y,z0+.11+m),
                    (RR-m,y,zc-.067-m),(LL+m,y,zc-.067-m)]
            F.M.prism(panela(0,-.036),panela(.013,-.042),scale(roble2,[.87,.91,.86,1.,.92,.98][i]),'Madera',F)
            for j in range(1,3):
                x=LL+(RR-LL)*j/3
                caja(x-.002,x+.002,.042,.044,z0+.125,zc-.082,scale(roble,.85),'Madera')
    for z,r,c in [(z0+.022,z0+.106,roble),(zc-.059,zc+.043,roble2),
                  (zt-.04,zt+.04,roble),(z1-.082,z1-.011,roble)]:
        caja(xes[0],xes[-1],.023,.043,z,r,c,'Madera')
        caja(xes[0],xes[-1],.043,.047,z,z+.012,scale(c,.74),'Madera')
    for i,x in enumerate(ejes):
        ancho=[.062,.081,.052,.059,.069,.056][i]
        caja(x-ancho*.5,x+ancho*.5,.014,.048,z0+.017,z1-.017,roble,'Madera')
        caja(x-ancho*.5,x-ancho*.5+.011,.048,.050,z0+.017,z1-.017,roble2,'Madera')
        caja(x+ancho*.5-.007,x+ancho*.5,.048,.050,z0+.017,z1-.017,scale(roble,.78),'Madera')
    # Tirador vertical. La cerradura queda al lado de la hoja de la izquierda.
    xc=a+p['cerradura_x']*w
    H,K,L=[z0+v*h for v in p['cerradura_z']]
    caja(xc-.016,xc+.016,.027,.056,K-.013,H+.009,hierro,'Metal')
    for z in [K+.022,H-.016]:
        F.cyl((xc,-.056,z),(xc,-.079,z),.009,metal,'Metal',6)
    F.cyl((xc,-.078,K+.022),(xc,-.078,H-.016),.008,metal,'Metal',7)
    F.cyl((xc,-.056,L),(xc,-.084,L),.013,scale(luz,.98),'Metal',7)
    # Correderas y 12 montantes visibles a la derecha.
    for z in [z0,z1-.041]:
        caja(a,b,.027,.081,z,z+.041,metal,'Metal')
        caja(a,b,.081,.084,z+.006,z+.016,luz,'Metal')
    reja=[a+f*w for f in p['reja']]
    for i,x in enumerate(reja+[a+.015,b-.012]):
        s=.021 if i==0 else .009
        caja(x-s,x+s,.051,.081,z0+.021,z1-.021,hierro,'Metal')
        caja(x-s,x+s-.004,.081,.083,z0+.023,z1-.023,metal,'Metal')
    def plano(A,B,prof,ancho,c):
        x,z=A;y,r=B
        l=hypot(y-x,r-z)
        m,n=(r-z)*ancho/l*.5,(x-y)*ancho/l*.5
        F.M.plate([(x+m,z+n),(y+m,r+n),(y-m,r-n),(x-m,z-n)],-prof-.004,-prof,c,'Metal',F)
    if unica:
        # Primera interpretación de las diagonales. Se conserva solo para la comparación de mallas.
        for j,(u,v) in enumerate([(.078,.252),(.315,.468),(.535,.689),(.771,.934)]):
            z=z0+u*h;r=z0+v*h
            for i in range(0,len(reja)-1,2):
                x=reja[i];y=reja[min(len(reja)-1,i+2)]
                k=len(reja)-i==2
                centro=.5*(z+r)
                plano((x,z),(y,centro if k else r),.059,.024,metal)
                plano((x,r),(y,centro if k else z),.066,.022,scale(metal,.80))
                m=(x+y)/2 if not k else y
                F.cyl((m,-.072,centro),(m,-.085,centro),.012,scale(luz,.83),'Metal',6)
    else:
        # Dos familias de tijeras. En ambos extremos la barra de contorno recibe una media tijera.
        for banda in leer('Tijeras.json')['bandas']:
            u,v=banda['extremos']
            z=z0+u*h;r=z0+v*h;centro=z0+banda['centro']*h
            for i,m in enumerate(reja):
                x=reja[max(0,i-1)]
                y=reja[min(len(reja)-1,i+1)]
                l=i==0;k=i+1==len(reja)
                brillo=1.006 if i%2 else .93
                plano((x,centro if l else z),(y,centro if k else r),.059,.024,scale(metal,brillo))
                plano((x,centro if l else r),(y,centro if k else z),.066,.022,scale(metal,.88*brillo))
                F.cyl((m,-.072,centro),(m,-.085,centro),.011,scale(luz,.83),'Metal',6)
    # Mitad acumulada en la jamba izquierda.
    for i in range(12):
        x=a+.019+(ejes[0]-a-.039)*i/11
        caja(x-.010,x+.010,.05,.077,z0+.038,z1-.038,metal if i%2 else scale(metal,.78),'Metal')
        caja(x-.008,x-.002,.077,.081,z0+.04,z1-.04,luz,'Metal')
    for x,z,dz in [(a+.02,z0+.44,-.40),(a+.02,z1-.49,.44),(b-.02,z0+.39,-.35),(b-.02,z1-.42,.38)]:
        plano((x,z),(x+(.215 if x<a+.21 else -.27),z+dz),.081,.024,scale(metal,1.08))
    # Siete testas de vigueta. La longitud y el entablado oculto quedan como hipótesis de continuidad.
    q=z0+h*p['bajo_vigas']
    lista=[a+f*w for f in p['vigas']]
    for i,x in enumerate(lista):
        t=.117 if i in (0,1,6)else .106
        caja(x-.5*t,x+.5*t,.064,1.98,q,81.351,scale(viga,[.95,.87,.92,.89,.98,.90,.93][i]),'Madera')
    for i in range(12):
        v=.068+i*.159
        caja(lista[0]-.063,lista[-1]+.083,v,v+.157,81.319,81.371,
            scale(roble,[.53,.61,.49,.66,.55][i%5]),'Madera')
    cable=[(lista[5]+.049,-.077,q+.038),(lista[5]+.135,-.078,q+.083),
           (lista[6]-.183,-.078,q+.063),(lista[6]-.062,-.078,q+.004),
           (lista[6]+.009,-.079,q-.01),(b+.019,-.079,z1+.017)]
    F.pipe(cable,.006,hierro,'Metal',5)

def apoyar(s):
    # Suelo de prueba exclusivo de Blender. El GLB de arquitectura solo lleva la casa.
    from Sur18.lajas import pavimento
    obj=next(i for i in s.objects if i.type=='MESH'and i.name.startswith('LiDAR 2025'))
    previa=obj.data
    m=leer('Pie0762.json');celdas={tuple(c)for c in m['celdas']}
    vertices=[tuple(v.co)for v in previa.vertices]
    ind={v[:2]:i for i,v in enumerate(vertices)}
    caras=[]
    for f in previa.polygons:
        x,y,_=f.center
        if (int((152.5-y)*2),int((152.5+x)*2)) not in celdas:caras.append(tuple(f.vertices))
    assert len(previa.polygons)-len(caras)==2*len(celdas)
    correspondencia=[]
    for x,y,z in m['vertices']:
        k=ind.get((x,y))
        if k is None:
            k=len(vertices);vertices.append((x,y,z))
        else:
            vertices[k]=(x,y,z)
        correspondencia.append(k)
    caras.extend(tuple(correspondencia[i]for i in f[:3])for f in m['triangulos'])
    mesh=bpy.data.meshes.new('LiDAR 2025 · prueba local bajo el frente 18')
    mesh.from_pydata(vertices,[],caras);mesh.materials.append(previa.materials[0]);mesh.update()
    for f in mesh.polygons:f.use_smooth=True
    pavimento(mesh,leer('Escaparate.json'))
    obj.data=mesh
    if previa.users==0:bpy.data.meshes.remove(previa)
