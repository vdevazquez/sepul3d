"""Dos umbrales temporales para la misma rejilla. Sin alterar la topografía."""
from pathlib import Path
D=Path(__file__).resolve().parent
g=(D.parent/'geoSegmento7.js.txt').read_text()
i='Math.abs(height(p)-height(c))>Math.max(.09,dist(p,c)*1.15)'
assert g.count(i)==1
funcion="""
// Solo para medir este borde. El alcance de la prueba se limita al recorte
// con dos bandas de suelo apoyadas por el vuelo. No se añaden muros.
function pendientePrueba(p,c,r){
 const h=height(p),z=height(c),l=dist(p,c)
 if(p[0]<-33||p[0]>-25||p[1]<71||p[1]>77)return Math.abs(h-z)>Math.max(.09,l*1.15)
 if(l<1e-8)return false
 BASE
}
"""
for version,regla in [('Pendiente','return Math.abs(h-z)>1.15*l+1e-7'),
 ('Anticipar','''const punto=d=>[p[0]+(c[0]-p[0])*d/l,p[1]+(c[1]-p[1])*d/l]
 const radio=Math.min(.41,.9*r)
 const frente=height(punto(radio)),antes=height(punto(-radio))
 const subir=Math.abs(frente-h),atras=Math.abs(antes-h)
 if(subir>1.15*radio&&subir>atras+.004)return true
 return Math.abs(h-z)>Math.max(.09,l*1.15)''')]:
 f=g.replace(i,'pendientePrueba(p,c,r)')+funcion.replace('BASE',regla)
 (D/(version+'.js.txt')).write_text(f)
