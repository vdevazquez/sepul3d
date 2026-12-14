"""Resultados intermedios de control mecánico."""
from optica import *
from portales import base,M
PUNTOS_O={
 'N arco':{17:(191,430),19:(440,542)},
 'S arco':{17:(223,432),19:(517,542)},
 'N umbral':{17:(190,500.4),19:(441,640.1)},
 'S umbral':{17:(221,505.9),19:(518,642.)},
 'Reja baja mitad':{17:(204,500.9),19:(478.9,636.3)},
}
PUNTOS_E={
 'S umbral':{25:(178,586.6),41:(186,485.7)},
 'N umbral':{25:(299,592.5),28:(291,577.),41:(296,490.7)},
 'Reja baja mitad':{25:(241,588.9),28:(244,574.),41:(242,487.8)},
 'Peldaño inferior S':{25:(93,644.0)},
 'Peldaño inferior N':{25:(389,644.),28:(358,616)},
}
def resumen(a):
    o,t,n=base(*( (1,0,.281) if a.lado=='O' else(5,4,.515)))
    for j,c in a.camaras.items():
        b=o+t*c.o[0]+n*c.o[1];u=M.suelo(b[None])[0]
        print('cam',j,b.round(3),'altura',round(c.o[2]-u,3))
    for i,d in(PUNTOS_O if a.lado=='O' else PUNTOS_E).items():
        v=cruce(a.camaras,d);print(i,*([v[0].round(3),round(v[1],3)]if v else ['---']))
        for j,p in d.items():
            if j in a.camaras:print(' ',j,a.camaras[j].plano(p,1,0).round(3))
if __name__=='__main__':
    for lado in ('O','E'):
        a=Ajuste(lado,excluir=['N zócalo torre']).calcular()
        resumen(a)
