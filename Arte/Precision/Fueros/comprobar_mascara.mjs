import {cargar} from './motor.mjs'
import mask from './LF02.json' with {type:'json'}
import control from './Contraste_LF02.json' with {type:'json'}
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const m=await cargar(true),geo=m.superficie(mask)
const p=geo.attributes.position
const difuso=m.path(mask.borde_difuso)
let error=0,mezcla=0
for(let j=0;j<p.count;j++){
 const q=[p.getX(j),-p.getZ(j)],z=p.getY(j)
 error=Math.max(error,Math.abs(m.height(q)-z))
 if(difuso.near(q).d<mask.desvanecer)mezcla++
}
const res={...geo.userData,vertices:p.count,triangulos:geo.index.array.length/3,mezcla,error}
console.log(res)
assert(Math.abs(res.area-control.area_m2)<.0001)
assert(res.vertical<.00001)
assert(error<.00005)
if(process.argv.includes('--guardar'))writeFileSync(new URL('./Mascara.json',import.meta.url),JSON.stringify(res,null,1)+'\n')
