"""Instrumentos locales de alzado. La abscisa avanza de izquierda a derecha vista desde calle.
Cada línea de cornisa se sustituye por su propia poligonal de aristas DGC, sin enderezarla.
"""
from taller import *
from bisect import bisect_right
class Paño:
    def __init__(self,M,xy):
        self.M=M
        self.xy=[Vector(p) for p in xy]
        self.u=[0.]
        self.norm=[]
        self.tangent=[]
        for a,b in zip(self.xy,self.xy[1:]):
            t=(b-a).normalized()
            self.tangent.append(t)
            self.norm.append(Vector((t.y,-t.x)))
            self.u.append(self.u[-1]+(b-a).length)
        self.w=self.u[-1]
        self.miter=[self.norm[0]]+[(p+q)/(1+p.dot(q)) for p,q in zip(self.norm,self.norm[1:])]+[self.norm[-1]]
        M.map=self.map
    def map(self,q):
        s,d,z=q
        j=max(0,min(len(self.u)-2,bisect_right(self.u,s)-1))
        t=(s-self.u[j])/(self.u[j+1]-self.u[j])
        xy=self.xy[j]+self.tangent[j]*(s-self.u[j])+self.miter[j].lerp(self.miter[j+1],t)*d
        return Vector((*xy,z))
    def bands(self,s,u,d,D,z,Z,color,tag='Piedra'):
        cuts=[s]+[v for v in self.u if s+.003<v<u-.003]+[u]
        for x,X in zip(cuts,cuts[1:]):self.M.box(x,X,d,D,z,Z,color,tag)
    def wire(self,z,dip=.071,off=.155):
        # Conservar el quiebro del paramento en los cambios de alineación.
        w=self.w
        stations=sorted(set(self.u+[.07*w,.23*w,.42*w,.68*w,.89*w]))
        self.M.pipe([(x,off,z-dip*sin(pi*x/w)) for x in stations],.014,col('383434'),res=6)
    def drain(self,x,z,Z,d=.39,tone='74726d'):
        self.M.pipe([(x,d,Z-.09),(x,d,Z-.23),(x,.19,Z-.43),(x,.19,z)],.057,col(tone),res=8)
        h=z+1.6
        while h<Z-.54:
            self.M.box(x-.07,x+.07,.04,.235,h,h+.038,col('443d38'),'Metal')
            h+=2.06
    def lamp(self,x,z):
        # Volumen y ménsula aproximados. Sin iluminación eléctrica añadida.
        M=self.M;B=M.box;iron=col('3b3732')
        B(x-.09,x+.09,.03,.18,z-.24,z+.27,iron,'Metal')
        M.pipe([(x,.14,z+.126),(x,.54,z+.126),(x,.77,z+.17)],.032,iron,res=7)
        M.pipe([(x,.15,z-.177),(x,.47,z+.106)],.02,iron,res=6)
        M.pipe([(x,.385+.098*cos(j*pi/7),z-.015+.098*sin(j*pi/7)) for j in range(15)],.011,iron,res=5)
        M.cyl((x,.77,z+.16),(x,.77,z+.265),.051,iron,res=6,r2=.093)
        def ring(d,h):return [(x+u*d,.77+v*d,z+h) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        M.prism(ring(.125,.263),ring(.199,.71),col('bab5a5'),'Cristal')
        M.prism(ring(.15,.202),ring(.132,.265),iron,'Metal')
        M.prism(ring(.235,.709),ring(.221,.77),iron,'Metal')
        M.prism(ring(.224,.768),ring(.041,.918),iron,'Metal')
        for p,q in zip(ring(.125,.251),ring(.198,.727)):M.cyl(p,q,.017,iron,res=4)
        M.cyl((x,.77,z+.917),(x,.77,z+1.01),.037,iron,res=6,r2=.009)
    def rail(self,x,X,z,d,h=.918,style=0):
        M=self.M;B=M.box;iron=col('343136')
        for zz in [z+.025,z+h]:
            self.bands(x-.014,X+.014,d-.021,d+.019,zz-.025,zz+.018,iron,'Metal')
            if d>.26:
                for xx in [x,X]:B(xx-.016,xx+.016,.05,d+.013,zz-.02,zz+.019,iron,'Metal')
        if style:self.bands(x,X,d-.012,d+.009,z+.217,z+.235,iron,'Metal')
        count=max(5,round((X-x)/(.128 if style else .154)))
        for j in range(count+1):
            u=x+(X-x)*j/count
            w=.011 if j not in [0,count] else .02
            B(u-w,u+w,d-.015,d+.015,z,z+h,iron,'Metal')
            if style:
                B(u-.019,u+.019,d-.021,d+.021,z+.395,z+.489,iron,'Metal')
                if j<count:
                    v=u+(X-x)*.5/count
                    M.plate([(u,z+.115),(v,z+.196),(v+.011,z+.19),(u+.011,z+.109)],d-.009,d+.009,iron,'Metal')
                    M.plate([(u,z+.125),(v,z+.045),(v+.011,z+.051),(u+.011,z+.131)],d-.009,d+.009,iron,'Metal')
        if d>.26:
            for xx in [x,X]:
                for j in range(1,4):
                    o=.05+(d-.045)*j/4
                    B(xx-.013,xx+.013,o-.013,o+.013,z,z+h,iron,'Metal')
    def slab(self,x,X,z,d,support,tone,style=0):
        tag='Madera' if support=='canes' else 'Piedra'
        self.bands(x-.043,X+.043,.015,d+.038,z-.124,z-.026,tone,tag)
        self.bands(x-.011,X+.011,.015,d+.017,z-.028,z,scale(tone,1.08),tag)
        if support=='canes':
            n=max(1,round((X-x)/.51))
            for j in range(n+1):
                u=x+.133+(X-x-.266)*j/n
                self.M.box(u-.052,u+.052,0,d-.031,z-.259,z-.107,scale(tone,.75),tag)
        self.rail(x,X,z,d,style=style)
    def grate(self,x,X,z,Z,d=.161,n=8):
        B=self.M.box;iron=col('373335')
        for j in range(1,n+1):
            u=x+(X-x)*j/(n+1)
            B(u-.014,u+.014,d-.016,d+.016,z,Z,iron,'Metal')
        for h in [(z+Z)*.5,z+.152,Z-.15]:B(x,X,d-.015,d+.016,h-.014,h+.013,iron,'Metal')
    def entry(self,x,X,z,Z,frame,timber,trim=.126,shutter=None,solid=False):
        B=self.M.box
        if trim:
            for u in [x-trim,X]:B(u,u+trim,.015,.11,z-.072,Z+trim,frame)
            B(x,X,.015,.113,Z,Z+trim,frame)
            B(x,X,.015,.145,z-.086,z,frame)
        B(x,X,.024,.073,z,Z,col('342c2b'),'Madera')
        if solid:
            B(x+.045,X-.045,.072,.089,z,Z-.07,timber,'Madera')
            n=5 if X-x>1.3 else 4
            for j in range(n):
                u=x+.061+(X-x-.122)*j/n
                B(u,u+(X-x-.12)/n-.017,.088,.103,z+.067,Z-.071,scale(timber,self.M.r.uniform(.78,1.1)),'Madera')
            for u in [x+.04,(x+X)/2-.026,X-.095]:
                B(u,u+.053,.1,.132,z,Z-.04,scale(timber,.75),'Madera')
            for h in [z+.18,z+(Z-z)*.53,Z-.19]:B(x+.064,X-.064,.1,.126,h,h+.058,scale(timber,.87),'Madera')
            u=(x+X)/2
            B(u+.065,u+.149,.12,.17,z+.91,z+.97,col('927646'),'Metal')
        else:
            B(x+.035,X-.035,.072,.087,z+.047,Z-.043,scale(col('495d64'),self.M.r.uniform(.75,1.12)),'Cristal')
            for u in [x+.012,(x+X)/2-.024,X-.06]:
                B(u,u+.048,.083,.1,z+.02,Z-.029,timber,'Madera')
            for h in [z+.041,(z+Z)*.5,Z-.083]:B(x+.024,X-.024,.083,.104,h,h+.043,timber,'Madera')
            if shutter:
                low=z+(Z-z)*shutter[1]
                B(x+.031,X-.031,.106,.114,low,Z-.024,shutter[0],'Madera')
                for j in range(1,round((Z-low)/.112)):
                    h=low+j*.112
                    B(x+.028,X-.028,.112,.123,h,h+.012,scale(shutter[0],.78),'Madera')
