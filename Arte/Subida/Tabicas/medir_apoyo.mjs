// Control independiente de la cota bajo las botas sobre el recorte geométrico.
// Igual pose y cinemática para la malla continua, el relieve sin ajuste, la raíz
// guiada por el cuerpo y el cambio de cota del pie.
import {readFileSync,writeFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {createRequire}from'node:module'
import assert from 'node:assert/strict'
import{sitio,web,datos,planeamiento}from'./variante.mjs'
import{superficieTabicas}from'./tabicas.js'
const T=createRequire(resolve(web,'package.json'))('three')
const {persona,sueloVisual}=await import(resolve(web,'figuras.js'))
const {height}=await import(resolve(web,'geo.js'))
const {situar}=await import(resolve(web,'pisadas.js'))
const {huellaSombra,apoyar}=await import(resolve(web,'sombraContacto.js'))
const mode=process.env.APOYO||'completo'
const archivo=process.env.INTEGRADO?'Suela_H06_':'Suela_'
const lectura=f=>JSON.parse(readFileSync(f))
const {direccion_ascendente:t,normal_positiva:n,longitud_eje_m:L,extremo:o}=lectura(resolve(planeamiento,'../medicion_desembarco.json'))
const pos=(s,d)=>o.map((q,j)=>q+(s-L)*t[j]+d*n[j])
const escalas=lectura(resolve(sitio,'Prueba_visible.json')).piezas
const zVis=superficieTabicas(datos,mode!=='intacto')
const z=(x,y)=>zVis(x,y)??height([x,y])
const yaw=Math.atan2(t[0],t[1])
const actor=persona('elvira')
const sondas=[],obj=new T.Vector3(),rastro=[]
const sh=huellaSombra(actor,1.1,1.254)
const g=actor.userData.apoyos[0].geometry.attributes.position
for(let i=0;i<12;i++){
 const a=new T.Vector3().fromBufferAttribute(g,i),b=new T.Vector3().fromBufferAttribute(g,(i+1)%12)
 assert(Math.abs(a.y)<1e-6)
 for(let j=0;j<3;j++)for(let k=1;k<=4;k++)sondas.push(a.clone().lerp(b,j/3).lerp(new T.Vector3(0,0,-.046),1-.25*k))
}
const red=x=>Math.round(x*1e6)/1e6
function sombra(actor,sh){
 sh.updateMatrixWorld(true)
 const {position:a}=sh.geometry.attributes,i=sh.geometry.index?.array??Array.from({length:sh.geometry.drawRange.count},(_,j)=>j)
 let lo=Infinity,hi=-Infinity,n=0
 const A=new T.Vector3(),B=A.clone(),C=A.clone(),p=A.clone()
 for(let j=0;j<i.length;j+=3){
  A.fromBufferAttribute(a,i[j]);B.fromBufferAttribute(a,i[j+1]);C.fromBufferAttribute(a,i[j+2])
  p.copy(A).add(B).add(C).multiplyScalar(1/3)
  if(Math.hypot(p.x/1.1,p.z/1.254)>.42)continue
  p.applyMatrix4(sh.matrixWorld)
  const dz=p.y-.009-z(p.x,-p.z)
  hi=Math.max(hi,dz);lo=Math.min(lo,dz);n++
 }
 return [red(lo),red(hi),n]
}
function probar(actor,serie,s,d,ang,time,v){
 const xy=pos(s,d)
 const piso=situar(actor,xy,ang)
 actor.userData.animate(time,v,0,false,piso)
 actor.updateMatrixWorld(true)
 const suelas=[]
 for(const pie of actor.userData.apoyos){
  const puntos=sondas.map(p=>{
    obj.copy(p).applyMatrix4(pie.matrixWorld)
    return obj.y-z(obj.x,-obj.z)
  })
  suelas.push({piso:red(Math.min(...puntos)),alto:red(Math.max(...puntos)),vuelo:red(pie.userData.vuelo??0)})
 }
 apoyar(sh,actor,piso)
 const sm=sombra(actor,sh)
 rastro.push({serie,s:red(s),d:red(d),suela:suelas,sombra:sm,origen:red(actor.position.y)})
}
function actorNuevo(){return persona('elvira')}
const ensayos=[]
for(const e of escalas){
 const a=e.arista_xy,x=a[Math.floor(a.length/2)]
 const pk=L+x.reduce((q,y,j)=>q+(y-o[j])*t[j],0)
 const d=x.reduce((q,y,j)=>q+(y-o[j])*n[j],0)
 ensayos.push([e.n,pk,d])
 for(const dir of [1,-1]){
   const persona=actorNuevo()
   for(let u=-18;u<=18;u++)probar(persona,'quieta_'+e.n+'_'+dir,pk+u*.02,d,yaw+(dir<0?Math.PI:0),1+u*.0,0)
   const andando=actorNuevo()
   for(let k=0;k<=84;k++)probar(andando,'andar_'+e.n+'_'+dir,pk+dir*((k-42)*1.15/60),d,yaw+(dir<0?Math.PI:0),3+k/60,1.15)
 }
}
probar(actorNuevo(),'Bota',78.665,1.16,yaw-Math.atan2(.09,1.8),2.391,0)
function comp(r){
 const pies=r.flatMap(q=>q.suela)
 const apoyados=pies.filter(q=>q.vuelo<=.0001)
 const a=r.map(q=>Math.min(...q.suela.map(f=>f.piso)))
 const saltos=r.slice(1).flatMap((x,i)=>x.serie===r[i].serie?[Math.abs(x.origen-r[i].origen)]:[])
 const np=(q,key='piso')=>Math.min(...q.map(o=>o[key]))
 return {poses:r.length,sondas:pies.length*sondas.length,maxPenetracion:-np(pies),apoyos:apoyados.length,
   apoyosConPenetracion:apoyados.filter(q=>q.piso<-.001).length,enElAire:r.filter((q,i)=>a[i]>.01).length,
   peorEnElAire:Math.max(...a),mayorSaltoRaiz:Math.max(...saltos),maxDespegueSombra:Math.max(...r.map(q=>q.sombra[1])),
   maximaPenetracionSombra:-Math.min(...r.map(q=>q.sombra[0])),extremo:r[a.indexOf(Math.min(...a))]}
}
const out={modo:mode,umbrales_m:ensayos,muestra:rastro.at(-1),resumen:comp(rastro),quieta:comp(rastro.filter(q=>q.serie.startsWith('quieta'))),andar:comp(rastro.filter(q=>q.serie.startsWith('andar')))}
console.log(mode,out.resumen,out.muestra)
writeFileSync(resolve(sitio,archivo+mode+'.json'),JSON.stringify(out,null,1)+'\n')
if(process.env.RASTRO)writeFileSync(resolve(sitio,'Detalle_suela_'+mode+'.json'),JSON.stringify(rastro))
