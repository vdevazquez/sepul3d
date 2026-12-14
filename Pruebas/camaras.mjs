// Comparación numérica entre la cámara de inspección del juego y Blender.
// En Blender las filas NDC se aplican a (este, norte, cota, 1). En WebGL Y es vertical.
import {createRequire} from 'node:module'
import {writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import vistas from '../PrototipoWeb/vistas.json' with {type:'json'}
import opticas from '../Arte/Geometria/Opticas.json' with {type:'json'}
import C from '../PrototipoWeb/control.json' with {type:'json'}
import {height} from '../PrototipoWeb/geo.js'
const {PerspectiveCamera,Vector3}=createRequire(new URL('../PrototipoWeb/package.json',import.meta.url))('three')
const maxima=a=>Math.max(...a.map(Math.abs))
const salida=[]
for(let {id,p,objetivo:q,focal} of vistas){
 const b=opticas[id],W=b.ancho_px,H=b.alto_px
 const cam=new PerspectiveCamera(360/Math.PI*Math.atan(36/(2*focal*W/H)),W/H,.045,600)
 const z=height(p)+C.ojo
 cam.position.set(p[0],z,-p[1]);cam.lookAt(q[0],q[2],-q[1]);cam.updateMatrixWorld()
 const error_ojo_mm=1000*Math.hypot(p[0]-b.xyz[0],p[1]-b.xyz[1],z-b.xyz[2])
 let max=0,n=0
 for(const d of [1,2,4,8,16,32,64]){
  for(const u of [-1,-.5,0,.5,1])for(const v of [-1,-.5,0,.5,1]){
   const a=new Vector3(u,v,.5).unproject(cam).sub(cam.position).normalize().multiplyScalar(d).add(cam.position)
   const r=[a.x,-a.z,a.y,1]
   const h=b.ndc_filas.map(f=>f.reduce((s,y,j)=>s+y*r[j],0))
   const err=Math.hypot((h[0]/h[3]-u)*W/2,(h[1]/h[3]-v)*H/2)
   assert(Number.isFinite(err)&&h[3]>0,id)
   max=Math.max(max,err);n++
  }
 }
 salida.push({id,error_ojo_mm,error_max_px:max,pruebas:n})
}
const out={criterio:'Comparación con los parámetros guardados en Blender. Altura sobre la superficie del juego de 1,65 m. Cada encuadre con la relación de aspecto de Blender. Sin cámaras fotográficas ni aérea. Prueba de transferencia, no prueba de exactitud territorial.',
 distancias_m:[1,2,4,8,16,32,64],por_distancia:25,numero:salida.length,controles:salida.reduce((t,r)=>t+r.pruebas,0),
 maxima_posicion_mm:maxima(salida.map(r=>r.error_ojo_mm)),maximo_px:maxima(salida.map(r=>r.error_max_px)),camaras:salida}
console.log(out.numero,out.controles,out.maxima_posicion_mm,out.maximo_px,salida.filter(o=>o.error_ojo_mm>.1||o.error_max_px>.1).slice(0,5))
assert(out.numero>=95)
assert.deepEqual(vistas.map(v=>v.id).sort(),Object.keys(opticas).filter(k=>!['C17','C48','C76'].includes(k)).sort())
assert(out.maxima_posicion_mm<.1&&out.maximo_px<.2)
if(process.argv.includes('--guardar'))writeFileSync(new URL('Camaras.json',import.meta.url),JSON.stringify(out,null,2)+'\n')

