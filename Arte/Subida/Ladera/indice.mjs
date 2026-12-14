// Se elimina en memoria solo el descarte por caja para repetir la referencia anterior.
// Si cambia la implementación se interrumpe la prueba antes de mezclar variantes.
import {strict as assert} from 'node:assert'
export function sinIndice(s){
 const marca='edge={a,b,id,mode,top,bottom}'
 const caja=`edge={a,b,id,mode,top,bottom,
     x0:Math.min(a[0],b[0]),x1:Math.max(a[0],b[0]),y0:Math.min(a[1],b[1]),y1:Math.max(a[1],b[1])}`
 const inicio=' let best=radio,hit=null'
 const prueba='   if(z>e.top+.13)continue'
 const descarte=`   // Una celda llega a reunir decenas de secciones cortas de un mismo murete.
   // Descartar por caja sin reordenar empates ni tocar sus extremos o alturas.
   const margen=best+1e-8
   if(e.x0>p[0]+margen||e.x1<p[0]-margen||e.y0>p[1]+margen||e.y1<p[1]-margen)continue
${prueba}`
 const altura='z===-Infinity?(cota??=height(p)+1.84):z+.19'
 assert(s.includes(caja)&&s.includes(inicio+',cota')&&s.includes(descarte)&&s.includes(altura))
 return s.replace(caja,marca).replace(inicio+',cota',inicio).replace(descarte,prueba)
 .replace(altura,'z===-Infinity?height(p)+1.84:z+.19')
}
