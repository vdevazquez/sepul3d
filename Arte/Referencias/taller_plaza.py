"""Funciones de taller para el encuentro entre el Trigo y España. Metros locales directos."""
from pathlib import Path
import sys
aqui=Path(__file__).resolve().parent
sys.path.insert(0,str(aqui.parent/'Geometria'))
import taller
taller.root=aqui
from taller import *
from mathutils.geometry import tessellate_polygon
suelo=read(aqui.parent/'Nube'/'suelo2025.json')
def zsuelo(X,Y):
    i,j=(152.5-Y)*2,(152.5+X)*2
    a,b=int(i),int(j)
    u,v=i-a,j-b
    if u+v<=1:return (1-u-v)*suelo[a][b]+u*suelo[a+1][b]+v*suelo[a][b+1]
    return (u+v-1)*suelo[a+1][b+1]+(1-u)*suelo[a][b+1]+(1-v)*suelo[a+1][b]
def contorno(i):return [Vector(p) for p in parts[i][1][0]]
def recortar(P,f):
    Q=[]
    for a,b in zip(P,P[1:]+P[:1]):
        u,v=f(*a),f(*b)
        if u>0:Q.append(a)
        if (u>0)!=(v>0):Q.append(a+(b-a)*max(0.,min(1.,u/(u-v))))
    return [v for i,v in enumerate(Q) if (v-Q[i-1]).length>1e-4]
def altura(k,x,y):return k[0]*(x-50)+k[1]*(y+31)+k[2]
def faldones(M,i,planos,base,pared,teja):
    # La intersección se resuelve en triángulos para preservar entrantes de la huella.
    pol=contorno(i)
    for indices in tessellate_polygon([pol]):
        for k in planos:
            p=[pol[j] for j in indices]
            for m in planos:
                if k==m:continue
                p=recortar(p,lambda x,y:altura(m,x,y)-altura(k,x,y))
            if len(p)<3:continue
            muro=[(*v,altura(k,*v)-.114) for v in p]
            M.prism([(*v,base) for v in p],muro,pared,'Piedra',Vector)
            M.prism(muro,[(*v,altura(k,*v)) for v in p],teja,'Teja',Vector)
pizarra=col('636469');viga=col('563b2b');madera=col('604531');sombra=col('8c795e')
piedra=col('caaa80');dintel=col('b99a73');tono=col('dbc79f');metal=col('373632');forja=col('2a2825')
cal=col('d7b17e');teja=col('916348');vidrio=col('626c71')
class Frente:
    def __init__(self,M,a,b):
        self.M=M
        self.a=a
        self.W=(b-a).length
        self.t=(b-a).normalized()
        self.n=Vector((-self.t.y,self.t.x))
    def __call__(self,v):
        x,y,z=v
        return Vector((*(self.a+self.t*x+self.n*y),z))
    def suelo(self,x,y):return zsuelo(*self((x,y,0)).xy)
    def caja(self,x,y,w,fondo,h):
        return {'puntos':[[round(t,4)for t in self((x+i*w*.5,y+j*fondo*.5,0))[:2]]for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],'alto':round(h,3)}
    def box(self,*args):self.M.box(*args,mapper=self)
    def cyl(self,*args):self.M.cyl(*args,mapper=self)
    def pipe(self,*args):self.M.pipe(*args,mapper=self)
    def vano(self,x,w,h,H,k=0,color=piedra,verde=False,cerca=False):
        a,b=x-w*.5,x+w*.5
        self.box(a-.127,b+.127,-.099,-.005,h-.059,H+.136,color)
        self.box(a,b,-.123,-.079,h,H,col('302b27'),'Madera')
        for s in (-1,1):
            X=x+s*(w+.113)*.5
            self.box(X-.061,X+.061,-.171,-.062,h,H,color)
        self.box(a-.128,b+.128,-.185,-.081,H,H+.124,color)
        self.box(a-.131,b+.131,-.19,-.068,h-.074,h+.008,color)
        if k=='ventilacion':
            for j in range(7):
                X=a+(j+.53)*w/7
                self.cyl((X,-.148,h),(X,-.148,H),.014,forja,'Metal',5)
            return
        if k=='tablones':
            for j in range(8):
                A=a+.036+j*(w-.049)/8
                self.box(A,A+(w-.049)/8-.01,-.151,-.107,h+.051,H-.044,scale(madera,self.M.r.uniform(.69,1.008)),'Madera')
            self.box(a+.091,b-.084,-.172,-.136,h+.201,h+.26,metal,'Metal')
            self.box(a+.091,b-.084,-.172,-.136,H-.31,H-.257,metal,'Metal')
            self.cyl((x+.10,-.18,h+.943),(x+.10,-.212,h+.943),.042,metal,'Metal',8)
            return
        u=x-.446*w;v=x+.446*w
        self.box(u,v,-.133,-.082,h+.08,H-.08,viga,'Madera')
        pal=col('68674f') if verde else vidrio
        if k=='escaparate':
            self.box(u+.014,v-.014,-.141,-.121,h+.11,H-.111,scale(pal,.94),'Cristal')
        else:
            for a0,b0 in [(u+.027,x-.045),(x+.045,v-.027)]:
                self.box(a0,b0,-.139,-.125,h+.11,H-.098,scale(pal,self.M.r.uniform(.79,1.17)),'Cristal')
                if k in ['cristal','doble']:
                    for z in [h+.61,H-.708]:
                        self.box(a0,b0,-.151,-.132,z,z+.034,madera,'Madera')
                if k=='doble':self.box(a0,b0,-.146,-.13,h+.074,h+.591,madera,'Madera')
        if verde:
            for j in range(1,round((H-h-.154)/.047)):
                z=h+.073+.047*j
                self.box(u,v,-.145,-.132,z,z+.013,col('454c3f'),'Madera')
        if cerca:
            base=h+.087;altura=min(H-.063,h+.953)
            self.reja(a+.017,b-.017,-.186,base,altura-base,ornamento=False)
    def reja(self,a,b,y,h,H=1.006,ornamento=True):
        n=round((b-a)/.145)
        for z in ([h+.037,h+.178,h+H] if ornamento else [h+.037,h+H]):
            self.box(a-.017,b+.017,y-.016,y+.016,z-.015,z+.015,forja,'Metal')
        for i in range(n+1):
            x=a+(b-a)*i/n
            self.cyl((x,y,h+.027),(x,y,h+H),.012,metal,'Metal',5)
            if i%2==0:
                self.cyl((x,y,h+H*.372),(x,y,h+H*.412),.031,forja,'Metal',6,.016)
                self.cyl((x,y,h+H*.614),(x,y,h+H*.671),.014,forja,'Metal',6,.031)
            if ornamento and i<n:
                self.pipe([(x,y,h+.159),(x+.107,y,h+.147),(x+.083,y,h+.069),(x+.028,y,h+.081),(x+.036,y,h+.126)],.0072,forja,'Metal',5)
    def balcon(self,a,b,h,vuelo=.753,ornamento=True,apoyos=2):
        for z,Z,d,k in [(-.242,-.151,vuelo-.095,dintel),(-.151,-.079,vuelo-.023,piedra),(-.079,-.023,vuelo+.042,tono),(-.023,.014,vuelo+.018,dintel)]:
            self.box(a,b,-d,-.092,h+z,h+Z,k)
        for i in range(apoyos):
            x=a+.208+(b-a-.416)*i/(max(1,apoyos-1))
            self.box(x-.126,x+.126,-.34,-.063,h-.429,h-.203,dintel)
            self.box(x-.137,x+.137,-vuelo+.106,-.084,h-.309,h-.186,piedra)
            self.cyl((x-.118,-.282,h-.367),(x+.118,-.282,h-.367),.094,tono,'Piedra',7)
        self.reja(a+.064,b-.064,-vuelo+.025,h,.983,ornamento)
        for x in [a+.064,b-.064]:
            for z in [h+.038,h+.978]:self.box(x-.014,x+.014,-vuelo+.024,-.078,z-.017,z+.017,metal,'Metal')
            for j in range(1,5):
                y=-.119-(vuelo-.115)*j/5.33
                self.cyl((x,y,h+.03),(x,y,h+.96),.012,forja,'Metal',5)
            self.cyl((x,-vuelo+.026,h+.943),(x,-vuelo+.026,h+1.118),.042,forja,'Metal',6,.009)
    def aplique(self,x,h):
        self.box(x-.058,x+.058,-.196,-.072,h-.605,h-.21,forja,'Metal')
        self.pipe([(x,-.162,h-.513),(x,-.401,h-.382),(x,-.623,h-.332),(x,-.661,h-.225)],.021,metal,'Metal',6)
        def luz(w,z):return [(x+u*w,-.66+v*w,z+h) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.M.prism(luz(.102,-.229),luz(.194,.153),col('e8d8c3'),'Cristal',self)
        self.M.prism(luz(.216,.149),luz(.048,.277),metal,'Metal',self)
        for a,b in zip(luz(.102,-.229),luz(.194,.153)):self.cyl(a,b,.014,metal,'Metal',6)
        self.cyl((x,-.661,h+.264),(x,-.661,h+.333),.054,metal,'Metal',7,.028)
    def alero(self,z,ancho=.245):
        self.box(.006,self.W-.006,-ancho,-.022,z-.174,z-.085,dintel)
        self.box(.006,self.W-.006,-ancho-.053,-.037,z-.086,z-.025,tono)
        self.cyl((0,-ancho-.061,z+.011),(self.W,-ancho-.061,z+.011),.062,pizarra,'Metal',8)
    def tubo(self,x,h,H):
        self.pipe([(x,-.165,h),(x,-.165,H-.282),(x,-.303,H)],.048,pizarra,'Metal',8)
        for z in [h+.681,h+2.688,H-1.727]:self.cyl((x,-.165,z),(x,-.165,z+.046),.054,metal,'Metal',7)
def preparar(name,pieza,pivote,ficha,centro,cuadros):
    s,c,l=setup(name)
    s.render.resolution_x=1440;s.render.resolution_y=980
    M=Model(pieza,pivote,ficha)
    floor2025(s,l,centro,24)
    camaras=[]
    for etiqueta,origen,obj,lente in cuadros:
        eye=(*origen,zsuelo(*origen)+1.65)
        cam=camera(s,l,eye,obj,lente)
        cam.name=etiqueta+' · 1,65 m';camaras.append(cam)
    s.cycles.max_bounces=2
    s.cycles.adaptive_threshold=.027
    w=s.world.node_tree
    ilum=w.nodes['Background'];ilum.inputs['Strength'].default_value=.94
    sky=w.nodes.new('ShaderNodeBackground')
    sky.inputs['Color'].default_value=(.401,.669,1.,1.)
    sky.inputs['Strength'].default_value=1.65
    mezcla=w.nodes.new('ShaderNodeMixShader')
    w.links.new(w.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mezcla.inputs[0])
    w.links.new(ilum.outputs[0],mezcla.inputs[1]);w.links.new(sky.outputs[0],mezcla.inputs[2])
    w.links.new(mezcla.outputs[0],w.nodes['World Output'].inputs[0])
    return s,M,camaras
def terminar(s,M,camaras,datos):
    datos.update(origen='EPSG:25830 trasladado. Metros Blender, glTF (x,z,−y).',referencia=M.reference)
    write(s,M,datos)
    if os.getenv('RENDER') and not os.getenv('UNICA'):
        for idx,cam in enumerate(camaras[:2]):
            s.camera=cam
            s.render.filepath=str(aqui/'Capturas'/(M.name.replace('_ensayo','_vista'+str(idx+1))+'.png'))
            bpy.ops.render.render(write_still=True)
