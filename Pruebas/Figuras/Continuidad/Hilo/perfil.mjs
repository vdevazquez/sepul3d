/** Coordenadas del cuello, testera y orejas respecto al giro en el suelo.
 * Convención X derecha, U delante, Y arriba. La raíz del animal es (0,0,0).
 */
import {mula} from '../../../../PrototipoWeb/figuras.js'
import {Vector3} from '../../../../PrototipoWeb/node_modules/three/build/three.module.js'
import {createHash} from 'node:crypto'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const archivo=s=>new URL(s,import.meta.url)
const sello=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const V=()=>new Vector3(),p=V(),q=V()
const o=mula(),cuerpo=o.getObjectByName('Lomo, cinchas, aparejo y esquila'),cabeza=o.getObjectByName('Testera y cabezada')
const orejas=cabeza.children.filter(x=>x.name==='Oreja')
const cuello=135+104*2+54*4
assert(Math.abs(cuerpo.geometry.attributes.position.getY(cuello)-1.013)<.00001)
const red=n=>+n.toFixed(6),max=Math.max,min=Math.min,abs=Math.abs
function crear(tipo,pendiente){
 return {tipo,pendiente,muestras:0,puntos:0,limites:{},capsula:0,sinOrejas:0,cuerpoCompleto:0,
  muestrasCuello:[],perfil:new Float64Array(4400)}
}
function incluir(r,k,x,u,y){
 const a=r.limites[k]??={xmin:x,xmax:x,umin:u,umax:u,ymin:y,ymax:y}
 a.xmin=min(a.xmin,x);a.xmax=max(a.xmax,x);a.ymin=min(a.ymin,y);a.ymax=max(a.ymax,y)
 a.umin=min(a.umin,u);a.umax=max(a.umax,u)
}
function medir(r){
 r.muestras++
 const angulo=Math.atan(r.pendiente)
 const ca=Math.cos(angulo),sa=Math.sin(angulo)
 const a=.45*ca-1.12*sa,b=1.11*ca-1.3*sa
 for(const [obj,n,ini,fin] of [[cuerpo,'cuello',cuello,cuello+56],[cabeza,'testera'],...orejas.map(z=>[z,'orejas'])]){
  const g=obj.geometry.attributes.position
  let xmin=Infinity,xmax=-Infinity,umin=Infinity,umax=-Infinity,ymin=Infinity,ymax=-Infinity
  for(let i=ini||0;i<(fin||g.count);i++){
   p.fromBufferAttribute(g,i).applyMatrix4(obj.matrixWorld)
   const x=p.x,u=-p.z,y=p.y
   xmin=min(xmin,x);xmax=max(xmax,x);ymin=min(ymin,y);ymax=max(ymax,y)
   umin=min(umin,u);umax=max(umax,u)
   const dz=u-min(b,max(a,u)),dist=x*x+dz*dz
   const k=Math.round((u+1.3*sa)/ca*2000)
   if(dist>r.capsula){
    r.capsula=dist;r.testigo={x,u,y,n}
   }
   if(n!=='orejas'&&dist>r.sinOrejas)r.sinOrejas=dist
   if(x*x+u*u>.57**2)r.perfil[k]=max(r.perfil[k],abs(x))
   r.puntos++
  }
  incluir(r,n,xmin,umin,ymin);incluir(r,n,xmax,umax,ymax)
  incluir(r,'centro_'+n,(xmin+xmax)*.5,(umin+umax)*.5,(ymin+ymax)*.5)
 }
 for(const h of [1.013,1.235,1.455,1.513]){
  const f=[1.013,1.235,1.455,1.513].indexOf(h)
  p.set(0,h,-[.496,.556,.71,.78][f]).applyMatrix4(cuerpo.matrixWorld)
  incluir(r,'eje'+f,p.x,-p.z,p.y)
 }
 for(const [k,obj] of [['articulacion',cabeza],['anilla',o.userData.agarre]]){
  obj.getWorldPosition(p)
  incluir(r,k,p.x,-p.z,p.y)
 }
}
function cerrar(r){
 r.capsula=Math.sqrt(r.capsula);r.sinOrejas=Math.sqrt(r.sinOrejas)
 const angulo=Math.atan(r.pendiente),ca=Math.cos(angulo),sa=Math.sin(angulo)
 const a=[]
 for(let i=0;i<r.perfil.length;i++)if(r.perfil[i])a.push([i/2000*ca-1.3*sa,r.perfil[i]])
 const resolver=d=>{
  let m=0
  const u=d*ca-1.3*sa
  for(const [p,r]of a)m=max(m,(u-p)**2+r*r)
  return Math.sqrt(m)+.00025
 }
 let mejor=1,radio=resolver(mejor)
 for(let k=160;k<211;k++){
  const d=k/200,v=resolver(d)
  if(v<radio){mejor=d;radio=v}
 }
 delete r.perfil;delete r.cuerpoCompleto;delete r.muestrasCuello
 r.disco={mejor,radio,en095:resolver(.95),en1:resolver(1)}
 return r
}
const grupos=[]
const pendientes=(process.env.PENDIENTES||'0,.15,-.15,.30,-.30').split(',').map(Number)
const casos=[['reposo',0,0,false],['paso',1.32,0,false],['guiada',2.22,0,true],['S1',1.77,1,true],['S2',1.77,1,true],['doble',1.77,2,true],['paradaConCarga',0,2,true]]
for(const [tipo,v,carga,ramal]of casos){
 const bandas=pendientes.map(m=>crear(tipo,m))
 for(let i=0;i<=168;i++){
  o.userData.animate(i/24,v,carga,ramal,undefined,{S1:tipo==='S1'||carga===2?'mula':'corral',S2:tipo==='S2'||carga===2?'mula':'corral'})
  const tono=cuerpo.rotation.x
  for(const r of bandas){
   cuerpo.rotation.x=tono+Math.atan(r.pendiente)
   cuerpo.updateMatrixWorld(true)
   medir(r)
  }
 }
 const x=bandas.map(cerrar)
 grupos.push(...x)
 console.log(tipo,...x.map(r=>[red(r.pendiente),red(r.capsula),red(r.disco.mejor),red(r.disco.radio)]))
}
const salida={figuras:sello(archivo('../../../../PrototipoWeb/figuras.js')),unidades:'Metros. X positivo a la derecha, U hacia delante, Y hacia arriba. Pendiente es desnivel por metro horizontal.',casos,grupos}
fs.writeFileSync(archivo(process.env.SALIDA||'Perfil.json'),JSON.stringify(salida,(k,v)=>typeof v==='number'?red(v):v,2)+'\n')
