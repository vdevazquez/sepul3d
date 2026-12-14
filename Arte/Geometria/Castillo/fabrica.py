"""Superficie de volumen cerrada. Escala macroscópica apoyada en medición de vuelo.
La microgeometría ilustra el desgaste, sin atribuir dimensión individual a los mampuestos.
"""
import math
from math import sin,cos,pi
from mathutils import Vector
from taller import col,scale
def inter(a,knots):
    if a<knots[0][0]:return knots[0][1]
    for (x,y),(X,Y) in zip(knots,knots[1:]):
        if a<=X:return y+(Y-y)*(a-x)/(X-x)
    return knots[-1][1]
def arc(x,y,r,angles,levels):
    return [(x+r*cos(a*pi/180),y+r*sin(a*pi/180),inter(a,levels)) for a in angles]
def wall(M,frame,loop,bottom,rows,base,tone='a48c6d',step=.378,rough=.049,slots=(),point=None,remate=None,estrecho=False):
    """Perfil en coordenadas u,v del alzado y cotas Z locales. Sin pasos ni superficies de colisión.
    Un rehundido se construye solo en una cara observada. Siempre mantiene el fondo."""
    rng=M.r
    perimeter=[]
    for a,b in zip(loop,loop[1:]+loop[:1]):
        d=math.dist(a[:2],b[:2]);n=max(1,round(d/step))
        for i in range(n):
            t=i/n
            perimeter.append(tuple(u+(v-u)*t for u,v in zip(a,b)))
    n=len(perimeter)
    direct=sum(a[0]*b[1]-b[0]*a[1]for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]))>0
    if not direct:perimeter.reverse()
    # Desarrollo desde el vértice más alejado de plaza.
    i0=min(range(n),key=lambda i:perimeter[i][1])
    perimeter=perimeter[i0:]+perimeter[:i0]
    dist=[0.]
    for a,b in zip(perimeter,perimeter[1:]+perimeter[:1]):
        dist.append(dist[-1]+math.dist(a[:2],b[:2]))
    distances={}
    color=col(tone)
    verts,faces,colors=M.mesh.setdefault('Mampostería',([],[],[]))
    start=len(verts)
    def add(p,c):
        verts.append(frame((p[0],p[1],p[2]-base))-M.center)
        colors.append(c);return len(verts)-1
    def addworld(p,c):
        verts.append(p);colors.append(c);return len(verts)-1
    rows_all=[];positions=[]
    for j in range(rows+1):
        ids=[];pos=[]
        for i,(u,v,h) in enumerate(perimeter):
            x0,y0,_=perimeter[i-1];x1,y1,_=perimeter[(i+1)%n]
            length=math.hypot(x1-x0,y1-y0)
            tx=(x1-x0)/length;ty=(y1-y0)/length
            height=h-bottom
            wiggle=rough*rng.uniform(-.419,.614)
            d=min(.066,.2*min(math.hypot(x1-u,y1-v),math.hypot(x0-u,y0-v))) *rng.uniform(-1,1)
            if estrecho:
                # El borde delgado se mantiene prismático, con la variación de
                # altura observada y rugosidad de milímetros en el plano.
                wiggle*=.056;d*=.092
            dz=rng.uniform(-.24,.24)*(height/rows)if j and j<rows else (rng.uniform(-.082,.078)if j else 0)
            pos.append((u+ty*wiggle+tx*d,v-tx*wiggle+ty*d,bottom+height*j/rows+dz))
            if remate:pos[-1]=remate(*pos[-1])
            c=scale(color,rng.uniform(.736,1.169))
            ids.append(add(pos[-1],c));distances[ids[-1]]=dist[i]+d
        rows_all.append(ids);positions.append(pos)
    holes={}
    for x,y,z,rate in slots:
        chosen=min(((sum((mid[k]-r)**2 for k,r in enumerate((x,y,z))),j,i)for j in range(rows-3*(rows>7)-6,rows) if j>=0 for i in range(n)for mid in [tuple((a+b)*.5 for a,b in zip(positions[j][i],positions[j+1][(i+1)%n]))]))
        dd,j,i=chosen
        if dd<.177:holes[j,i]=rate
    def tri(a,b,c,d):
        if rng.random()<.5:faces.extend([[a,b,c],[a,c,d]])
        else:faces.extend([[a,b,d],[b,c,d]])
    def recess(ids,rate):
        points=[verts[k]for k in ids];center=sum(points,Vector())*.25
        outward=(points[1]-points[0]).cross(points[3]-points[0]).normalized()
        prev=ids
        for radius,depth,shade in [(rate,.007,.589),(rate*.84,-.095,.138)]:
            nxt=[addworld(center+(p-center)*radius*rng.uniform(.821,1.08)+outward*depth,scale(color,shade))for p in points]
            ends=[distances[k]for k in ids]
            if max(ends)-min(ends)>.5*dist[-1]:ends=[v+dist[-1]if v<.5*dist[-1]else v for v in ends]
            avg=sum(ends)/4
            for key,at in zip(nxt,ends):distances[key]=(avg+radius*(at-avg))%dist[-1]
            for a in range(4):tri(prev[a-1],prev[a],nxt[a],nxt[a-1])
            prev=nxt
        tri(*prev)
    for j,(A,B)in enumerate(zip(rows_all,rows_all[1:])):
        for i in range(n):
            k=(i+1)%n;ids=[A[i],A[k],B[k],B[i]]
            if (j,i) in holes:recess(ids,holes[j,i])
            else:tri(*ids)
    capsets=[]
    for j in [0,-1]:
        if estrecho:
            from mathutils.geometry import tessellate_polygon
            flat=[Vector((*k[:2],0))for k in positions[j]]
            tex=tessellate_polygon([flat])
            assert len(tex)==len(flat)-2
            for triad in tex:
                ids=[rows_all[j][k]for k in triad]
                faces.append(ids[::-1] if j==0 else ids)
            capsets.append(set(rows_all[j]))
        else:
            cen=Vector(point or (sum(k[0]for k in perimeter)/n,sum(k[1]for k in perimeter)/n))
            z=bottom if j==0 else sum(k[2]for k in perimeter)/n-.181
            origin=add((*cen,z),scale(color,.87))
            for i,a in enumerate(rows_all[j]):
                b=rows_all[j][(i+1)%n]
                faces.append([origin,b,a]if not j else [origin,a,b])
    M.desarrollos.append((start,len(verts),distances,bottom,dist[-1],capsets))
    return {'perimetro_uv_m':round(dist[-1],4),'filas':rows,'puntos_por_seccion':n,'rehundidos_ciegos':len(holes),'coronacion_m':[round(v,4)for v in [min(x[2]for x in positions[-1]),max(x[2]for x in positions[-1])]]}
