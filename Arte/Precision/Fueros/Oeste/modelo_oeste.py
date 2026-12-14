"""Montaje Blender de ensayo posterior a emitir_oeste.py. Sólidos cerrados y UV en metros."""
from pathlib import Path
import json,sys,math,random,os
D=Path(__file__).parent.resolve()
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parents[2]/'Geometria'))
import taller as t
t.root=D
os.environ.pop('RENDER',None)
v=t.read(D/'Perfil.json')
s,c,luces=t.setup('Los Fueros · tramo anterior al camino de servicio')
ref='Obra derivada de LiDAR-PNOA-cob3 2022-2025 CC BY 4.0 scne.es. IGN y © Junta de Castilla y León · ITACyL. Cartografía disponible gratuitamente en www.jcyl.es. Contraste con huellas DGC 40227 y © OpenStreetMap contributors.'
L=[t.Vector(p)for p in v['calle']];B=[t.Vector(p)for p in v['exterior']]
U=[-q for q in v['pk']];H=v['z_remate'];F=v['z_base']
K=len(L);cambio=next(i for i,q in enumerate(v['eje'])if q[0]>=-53.123)
R=random.Random(46802)
class Muro(t.Model):
    def __init__(self,*a):
        super().__init__(*a)
        self.S={}
    def finish(self,c):
        super().finish(c)
        for ob in self.objs:
            tip=ob.data.name.split(' · ')[-1]
            uv=ob.data.uv_layers.active.data
            for p in ob.data.polygons:
                for j in p.loop_indices:
                    i=ob.data.loops[j].vertex_index
                    v=ob.data.vertices[i].co+self.center
                    uv[j].uv=(v.x,v.y)if abs(p.normal.z)>.76 else(self.S[tip][i],v.z)
    def tubo(self,tag,calles):
        V,F,C=self.mesh.setdefault(tag,([],[],[]))
        S=self.S.setdefault(tag,[])
        for i,(j,tipo)in enumerate(calles):
            n=len(tipo)
            a=len(V)
            if i==0:F.append(list(range(a,a+n))[::-1])
            else:
                for b in range(n):
                    c=(b+1)%n
                    F.append([a-n+b,a-n+c,a+c,a+b])
            for p,col in tipo:
                V.append(t.Vector(p)-self.center)
                S.append(j);C.append(col)
        F.append(list(range(a,a+n)))
def anillo(i,d,modelo):
    j=min(i+1,K-1)
    def v(a):return (1-d)*a[i]+d*a[j]
    a,b=v(L),v(B);dist=(a-b).length
    return v(U),[((*a.lerp(b,x/dist if x>=0. else 1.+x/dist),h),col)for x,h,col in modelo(v(U),v(H),v(F),dist)]
M=Muro('FuerosOeste_ensayo',(-86.,-65.,76.),ref)
junta=t.col('8a7158')
def seccion(u,h,f,d):
    o=1 if u>=U[cambio]else 0
    cara=t.scale(t.col('c29b79'if o else 'b9a589'),.936+.045*math.sin(u*.75))
    trasera=t.col('b59c83')
    return [(.011,f,junta),(-.011,f,junta),(-.011,h-.18,trasera),(-.026,h-.008,junta),(.026,h-.008,junta),(.011,h-.18,cara),(.011,h-.49,t.scale(cara,.92))]
M.tubo('Mampostería clara',[anillo(i,0,seccion)for i in range(K)])
cifras=[]
for a,b in [(0,cambio-1),(cambio-1,cambio),(cambio,K-1)]:
    i=a;total=0
    while i<b:
        k=min(i+R.choice([2,2,3]),b)
        if k==b-1:k+=1
        marmol=t.scale(t.col('b6a99a'),R.uniform(.875,1.075))
        cara=t.scale(marmol,.865);tope=t.scale(marmol,1.077)
        def tapa(u,h,f,w):
            return [(.009,h-.191,cara),(-.009,h-.191,cara),(w,h-.174,cara),(w,h-.035,marmol),(-.034,h,tope),(.036,h,tope),(0.,h-.035,marmol),(0.,h-.174,cara)]
        seq=[anillo(i,.003/(U[i+1]-U[i]),tapa)]+[anillo(j,0,tapa)for j in range(i+1,k)]+[anillo(k-1,1.-.003/(U[k]-U[k-1]),tapa)]
        M.tubo('Piedra',seq)
        i=k;total+=1
    cifras.append(total)
t.camera(s,luces,(-46.6,-53.9,77.32),(-51.45,-58.1,76.1),29)
t.write(s,M,{'sobre_parte':[],'sustituye_visual':[],'origen':'EPSG:25830. Metros locales E−437250 N−4572050 H−900','referencia':ref,'perfil':'Perfil.json','mobiliario':'mobiliario_fuerosoeste.json','secciones':K,'tapas_de_estudio':cifras,'cambio_perfil':cambio,'limitaciones':'Entre ecos de septiembre de 2025. Apertura lateral del camino de servicio conservada. Forma de encuentro de dos niveles sin resolver en 0,62 m. Acabado y espesor aparentes. Las juntas son de estudio. Fondo de apoyo hasta el terreno vigente, no el pie histórico. Sin reconstrucción de la bóveda del túnel.'})
