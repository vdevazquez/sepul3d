"""Desarrollo continuo del cuerpo y relieve de lectura para el lado público de la tapia."""
from bisect import bisect_right
from mathutils import Vector
from taller import col,scale
def nucleo(M,f,r,pos,N,T,curva):
    # Se comparten aristas entre las secciones contiguas. Los testeros quedan cerrados.
    tag='Piedra' if curva else 'Revoco'
    ve,fa,co=M.mesh.setdefault(tag,([],[],[]))
    base=len(ve)
    tinte=col('8e8676' if curva else 'd3c8b3')
    for j in range(len(pos)):
        for t,z in [(-r,f['base'][j]),(r,f['base'][j]),(r,f['alto'][j]-.096),(-r,f['alto'][j]-.096)]:
            p=pos[j]+N[j]*t
            ve.append(Vector((p.x,p.y,z))-M.center)
            co.append(tinte)
        k=base+j*4
        if not j:fa.append([k+3,k+2,k+1,k]);continue
        for a in range(4):
            b=(a+1)%4
            fa.append([k-4+a,k-4+b,k+b,k+a])
    fa.append([k,k+1,k+2,k+3])
def relieve(M,f,r,pos,N,T,zsuelo):
    # Fábrica irregular de la cara de lectura. El aparejo y el tamaño de las piezas son hipótesis visuales.
    from math import floor
    h=f['alto']
    cortes=T
    def cr(s):
        i=min(len(pos)-2,max(0,bisect_right(cortes,s)-1))
        u=(s-cortes[i])/(cortes[i+1]-cortes[i])
        return pos[i].lerp(pos[i+1],u),N[i].lerp(N[i+1],u),h[i]+u*(h[i+1]-h[i])
    def at(s,z,d):
        p,n,_=cr(s)
        a=p+n*d
        return Vector((a.x,a.y,z))
    def alto(s):return cr(s)[2]-.099
    def suelo(s):
        p,n,_=cr(s);return zsuelo(p+n*r)
    rng=M.r
    nivel=94.46
    while nivel<max(h):
        sig=nivel+rng.uniform(.176,.251)
        s=0.
        while s<cortes[-1]-.02:
            siguiente=min(cortes[-1],s+rng.uniform(.243,.595))
            color=scale(col(rng.choice(['b7ac95','c2b9a7','baae9b','b7a99a','c8c0aa','baa896'])),rng.uniform(.86,1.10))
            if siguiente-s<.036:break
            ch=rng.uniform(.004,.012)
            # Ninguna pieza rebasa la envolvente del remate.
            cortes_s=[s]+[v for v in cortes if s<v<siguiente]+[siguiente]
            for i,(l0,r0) in enumerate(zip(cortes_s,cortes_s[1:])):
                l=l0+(.004 if i==0 else .0001)
                a=r0-(.004 if i==len(cortes_s)-2 else .0001)
                if a-l<.026:continue
                if f['tramos'][bisect_right(cortes,(a+l)/2)-1]=='testero':continue
                t=nivel+.006
                b=min(sig-.005,alto(l));c=min(sig-.005,alto(a))
                if min(b,c)-t<.042 or max(b,c)<min(suelo(l),suelo(a))-.03:continue
                # Ocho vértices por cara. Se recorta cada piedra al cruzar el quiebro del trazado.
                inf=rng.uniform(.003,.011);sup=rng.uniform(.004,.014);e=min(.015,(a-l)*.16)
                p=[(l+e,t),(a-e,t),(a,t+inf),(a,c-sup),(a-e,c),(l+e,b),(l,b-sup),(l,t+inf)]
                M.prism([at(s,y,r-.013)for s,y in p],[at(s,y,r+ch)for s,y in p],color,'Piedra',Vector)
            s=siguiente
        nivel=sig
