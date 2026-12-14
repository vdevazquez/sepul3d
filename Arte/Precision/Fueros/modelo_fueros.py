"""Modelo métrico del pretil de Los Fueros, separado del suelo y de las entregas activas."""
from pathlib import Path
import json,sys,math,random,os
D=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parents[1]/'Geometria'))
import taller as t
t.root=D
os.environ.pop('RENDER',None)
v=t.read(D/'Perfil.json')
s,c,luces=t.setup('Los Fueros · remate estudiado desde la curva hasta el Trigo')
ref='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Contraste con huellas DGC 40227 y © OpenStreetMap contributors.'
L=[t.Vector(p)for p in v['calle']]
B=[t.Vector(p)for p in v['exterior']]
U=v['pk'];H=v['z_remate'];F=v['z_base']
R=random.Random(43697)
class Pretil(t.Model):
    # Continuidad de la UV en abscisa curvilínea y cota local para las caras vistas.
    def __init__(self,*a):
        super().__init__(*a)
        self.u={}
    def finish(self,c):
        super().finish(c)
        for ob in self.objs:
            tag=ob.data.name.split(' · ')[-1]
            uv=ob.data.uv_layers.active.data
            for p in ob.data.polygons:
                for l in p.loop_indices:
                    j=ob.data.loops[l].vertex_index
                    v=ob.data.vertices[j].co+self.center
                    if abs(p.normal.z)>.76:
                        uv[l].uv=(v.x,v.y)
                    else:
                        uv[l].uv=(self.u[tag][j],v.z)
def anillo(idx,f):
    d=L[idx].lerp(L[idx+1],f)
    e=B[idx].lerp(B[idx+1],f)
    def v(w):return (1-f)*w[idx]+f*w[idx+1]
    return d,e,v(U),v(F),v(H)
def barrido(tag,muestras):
    verts,faces,colors=M.mesh.setdefault(tag,([],[],[]))
    us=M.u.setdefault(tag,[])
    inicio=len(verts)
    for n,(q,u)in enumerate(muestras):
        ancho=len(q)
        if n==0:faces.append(list(range(inicio,inicio+ancho))[::-1])
        else:assert ancho==antiguo
        a=len(verts)
        for p,color in q:
            verts.append(t.Vector(p)-M.center)
            colors.append(color)
            us.append(u)
        if n:
            for j in range(ancho):
                k=(j+1)%ancho
                faces.append([a-ancho+j,a-ancho+k,a+k,a+j])
        antiguo=ancho
    faces.append(list(range(a,a+ancho)))
M=Pretil('Fueros_ensayo',(0.,-47.,77.),ref)
relleno=t.col('8a7158')
caliza=t.col('c29b79')
apoyo=t.col('b59c83')
def seccion(m,perfil):
    l,b,u,f,h=m
    q=[]
    # Las dos caras laterales se resuelven sobre la sección medida.
    # Se retiran unos milímetros las aristas de fábrica respecto del remate.
    for d,z,color in perfil:
        if d<0:v=b.lerp(l,-d/(b-l).length)
        else:v=l.lerp(b,d/(b-l).length)
        q.append(((*v,z),color))
    return q,u
bloques=[]
for i in range(len(L)):
    m=anillo(i if i<len(L)-1 else i-1,0 if i<len(L)-1 else 1)
    _,_,u,f,h=m
    lavado=.95+.053*math.cos(u*.74)+.024*math.sin(u*2.4)
    # Los cambios de color y el chaflán son acabado de estudio.
    bloques.append(seccion(m,[(.011,f,relleno),(-.011,f,relleno),(-.011,h-.18,t.scale(apoyo,lavado)),(-.026,h-.008,relleno),(.026,h-.008,relleno),(.011,h-.18,t.scale(caliza,lavado)),(.011,h-.612,t.scale(caliza,lavado*.905))]))
barrido('Mampostería clara',bloques)
# Tapas engatilladas en el cuerpo. Dimensión longitudinal variable meramente ilustrativa.
cuenta=0
i=0
while i<len(L)-1:
    k=min(i+R.choice([2,2,3]),len(L)-1)
    if k==len(L)-2:k+=1
    muestras=[anillo(i,.003/(U[i+1]-U[i]))]+[anillo(j,0)for j in range(i+1,k)]+[anillo(k-1,1-.003/(U[k]-U[k-1]))]
    marmol=t.scale(t.col('b6a99a'),R.uniform(.855,1.095))
    cara=t.scale(marmol,.865)
    remate=t.scale(marmol,1.077)
    piezas=[]
    for m in muestras:
        l,b,u,f,h=m
        ancho=(l-b).length
        piezas.append(seccion(m,[(.009,h-.191,cara),(-.009,h-.191,cara),(ancho,h-.174,cara),(ancho,h-.035,marmol),(-.034,h,remate),(.036,h,remate),(0.,h-.035,marmol),(0.,h-.174,cara)]))
    barrido('Piedra',piezas)
    cuenta+=1;i=k
t.camera(s,luces,(15.963274,-47.898465,79.64),(8.72,-44.08,78.40),21.6)
t.write(s,M,{'sobre_parte':[],'sustituye_visual':[],'origen':'EPSG:25830. Metros locales E−437250 N−4572050 H−900','referencia':ref,
    'perfil':'Perfil.json','superficie':'PieFueros.json','mobiliario':'mobiliario_fueros.json','secciones':len(L),'tapaderas_de_estudio':cuenta,
    'limitaciones':'Ajuste parcial de 46,22 m al vuelo de septiembre de 2025. Espesor efectivo, acabado, juntas, redondeo de aristas y tono de la piedra aproximados. El arranque occidental es un corte de estudio. El vuelo no resuelve la cara exterior completa.'})
