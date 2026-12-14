"""Conjuntos de bloques ya presentes. Las seis cotas distinguen piedra y herrajes adyacentes."""
from collections import Counter
import csv,math
from pathlib import Path
G=Path(__file__).resolve().parents[2]
def clave(x,X,y,Y,z,Z):
    return tuple(round(t,4)for t in (min(x,X),max(x,X),min(y,Y),max(y,Y),min(z,Z),max(z,Z)))
def repertorio():
    with (G.parent/'Referencias/Castillo.csv').open(encoding='utf-8')as f:
        frentes={t['id']:tuple(float(t[q]) for q in ('d0_m_est','d1_m_est','z0_m_est','z1_m_est'))for t in csv.DictReader(f,delimiter=';')}
    grupos={}
    def incluir(g,*v):
        k=clave(*v)
        assert k not in grupos
        grupos[k]=g
    # Dimensiones de los cuerpos cerrados preexistentes en el modelo base.
    # No se añaden perfiles nuevos ni se interviene en las placas.
    for vano in ['PB_izquierda','PB_derecha','PB_portal','P1_izquierda','P1_centro','P1_derecha','P2_izquierda','P2_derecha']:
        x,X,z,Z=frentes[vano]
        tam=.244 if vano.startswith('P1')else .135
        grupo='PB'if vano.startswith('PB')else 'altas'
        for s in (-1,1):
            p=x if s<0 else X
            incluir(grupo,p,p+s*tam,-.071,.054,z-.06,Z+.176)
            incluir(grupo,p+s*tam,p+s*(tam+.043),-.001,.099,z-.064,Z+.19)
            incluir(grupo,p,p+s*.046,-.016,.087,z-.038,Z+.074)
            if grupo=='PB':
                n=6 if vano=='PB_portal'else 3
                r=(Z-z)/n
                for j in range(n):incluir(grupo,p+s*.05,p+s*.132,.034,.071,z+j*r,z+(j+.936)*r)
        incluir(grupo,x,X,-.131,.057,Z,Z+.152)
        incluir(grupo,x-tam-.052,X+tam+.052,.036,.13,Z+.135,Z+.19)
        incluir(grupo,x-tam,X+tam,-.014,.092,z-.097,z)
    for k in ('P1_cornisa','P2_alero'):
        x,X,z,Z=frentes[k]
        for j in range(4):incluir('altas',x-.053,X+.053,-.025,.072+j*.041,z+(Z-z)*j/4,z+(Z-z)*(j+1)/4)
    for a,b in [(0,4.724),(6.602,math.hypot(3.34,9.36))]:
        incluir('zócalo',a,b,0,.142,-.72,.38)
        incluir('PB',a,b,.006,.173,.38,.49)
        incluir('altas',a,b,.001,.12,.49,.59)
    a,b,_,_=frentes['PB_tramo']
    for t,d in [(.191,.49),(.396,.32),(.613,.157)]:
        incluir('peldaño',a,b,-.18,d,-.56,t-.021)
        incluir('PB',a,b,.984*d,d+.021,t-.056,t)
    assert len(grupos)==116
    return grupos

def posiciones(vertices):
    x,y,z=zip(*vertices)
    return clave(min(x),max(x),min(y),max(y),min(z)-78.88,max(z)-78.88)
def proyeccion(g,coords,w,h):
    # Las bandas inferiores del atlas quedan ocultas bajo la plaza. Se aprovecha
    # esa franja para molduras, zócalo y peldaños sin juntar el patrón de sillares
    # con sus perfiles. Cada rectangular conserva la longitud de su lado mayor.
    xmin,xmax,bajo,alto={'PB':(.016,4.956,1.146,1.334),'altas':(.008,w-.008,1.365,1.609),
                        'zócalo':(.016,4.956,.014,1.114),'peldaño':(5.012,w-.016,.014,1.214)}[g]
    q=list(zip(*coords))
    mi=list(map(min,q));ma=list(map(max,q))
    dist=[b-a for a,b in zip(mi,ma)]
    largo,corto,normal=sorted(range(3),key=lambda j:-dist[j])
    assert dist[normal]<.00002
    # Todo el desarrollo se mantiene en el atlas sin repetir por el borde.
    factor=min(1.,(xmax-xmin)/dist[largo])
    factor_v=min(1.,(alto-bajo)/dist[corto])
    izq=xmin+max(0.,xmax-xmin-dist[largo])*((mi[0]*.373+mi[2]*.115)%1.)
    assert min(factor,factor_v)>.988
    centro=(bajo+alto)*.5
    return [((izq+(p[largo]-mi[largo])*factor)/w,
             (centro+(p[corto]-.5*(mi[corto]+ma[corto]))*factor_v)/h)for p in coords]
