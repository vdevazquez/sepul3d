"""Mide el respaldo disponible en las caras orientadas hacia la calle, sin deducir huecos."""
from perfil import *
seleccion={493:[3,4],492:[0,1,2,3],491:[2],490:[5,6],489:[4],488:[4],324:[3],291:[4,5],290:[8],289:[0]}
def tomar(k,j):
    ring=parts[k][1][0]
    a,b=np.array(ring[j]),np.array(ring[(j+1)%len(ring)])
    longitud=np.linalg.norm(b-a)
    T=(b-a)/longitud
    # A la izquierda del perímetro horario de cada huella.
    N=np.array([-T[1],T[0]])
    assert N[1]<0,(k,j)
    ds=(xy-a)@T
    d=(xy-a)@N
    sector=(ds>.03)&(ds<longitud-.03)
    # Referencia de cubierta inmediatamente tras el frente, no alejada en la cumbrera.
    atras=sector&(d<-.07)&(d>-1.7)&(c==6)
    assert atras.any(),(k,j)
    tejado=np.median(z[atras])
    alto=sector&(abs(d)<.63)&(c==6)&(abs(z-tejado)<1.35)
    paño=sector&(abs(d)<.63)&(z<tejado-1.35)&(r>1.08)&(c!=7)
    pie=sector&(d>0)&(d<1.1)&(c==2)
    retornos=sh.contains(sh.Polygon(ring),pt)&(c==6)
    cobertura=np.unique(np.floor(ds[paño]*2)).size
    clases={str(int(i)):int(sum(paño&(c==i)))for i in np.unique(c[paño])}
    return dict(clases_intermedias=clases,parte=k,arista=j,A=a.tolist(),B=b.tolist(),l=red(longitud),distancia_eje=red(sh.LineString([a,b]).distance(vial)),ecos_tras_alero=int(sum(atras)),techo_z=stats(z[atras]),ecos_borde=int(sum(alto)),ecos_intermedios=int(sum(paño)),cobertura_05m=int(cobertura),al_pie=int(sum(pie)),desvio_planta=stats(d[paño])if paño.any()else None,interiores_6=stats(z[retornos])if retornos.any()else None)
def escribir():
    datos=[]
    for k,ii in seleccion.items():
        for j in ii:
            f=tomar(k,j)
            datos.append(f)
            print('%3d.%02d L%5.2f t %3d z%6.2f alero %3d paño %3d de %2d bloques pie %3d'%(k,j,f['l'],f['ecos_tras_alero'],f['techo_z']['mediana'],f['ecos_borde'],f['ecos_intermedios'],f['cobertura_05m'],f['al_pie']))
    guardar(D1/'Fachadas.json',datos)
if __name__=='__main__':escribir()
