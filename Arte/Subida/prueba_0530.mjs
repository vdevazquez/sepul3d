// Prueba de marcha sobre la geometría candidata y el suelo previo.
// La sustitución temporal de la consulta de altura solo existe en el proceso de Node.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import pie from './Pie0530.json' with {type:'json'}
import info from './control_0530.json' with {type:'json'}
const url=f=>new URL(f,import.meta.url),file=f=>readFileSync(url(f)),hash=f=>createHash('sha256').update(file(f)).digest('hex')
const sources=['./Pie0530.json','../Nube/suelo2025.json','../../PrototipoWeb/motor.js','../../PrototipoWeb/geo.js','../../PrototipoWeb/borde.js','../../PrototipoWeb/control.json','../../PrototipoWeb/contornos.json']
const sha=Object.fromEntries(sources.map(t=>[t,hash(t)]))
const geo=url('../../PrototipoWeb/geo.js').href
const engine=url('../../PrototipoWeb/motor.js').href
assert.equal(sha['./Pie0530.json'],info.sha256_malla)
const verts=pie.vertices.map(q=>q.map(Math.fround))
const faces=pie.triangulos.map(([i,j,k])=>{
 const [a,b,c]=[verts[i],verts[j],verts[k]],x=a[0],y=a[1],u=b[0]-x,v=b[1]-y,w=c[0]-x,r=c[1]-y,D=u*r-v*w
 assert(D>1e-8)
 return [x,y,a[2],b[2]-a[2],c[2]-a[2],r/D,-w/D,-v/D,u/D]
})
function cota(x,y){
 for(const [x0,y0,z0,bz,cz,ux,uy,vx,vy] of faces){
  const dx=x-x0,dy=y-y0,u=ux*dx+uy*dy,v=vx*dx+vy*dy
  if(u>=-1e-8&&v>=-1e-8&&u+v<=1.00000001)return z0+u*bz+v*cz
 }
}
let activo=false
globalThis.p0530=(x,y)=>activo?cota(x,y):undefined
let hooks=registerHooks({load(path,context,next){
 const res=next(path,context)
 if(path!==geo)return res
 const src=Buffer.from(res.source).toString('utf8')
 const key='const patch=bordeZ(x,y)'
 assert(src.includes(key),'Revisar el punto de entrada del verificador en geo.js')
 return {...res,source:src.replace(key,'const patch=!globalThis.nativo0530&&x>=-10.5&&x<=-3&&y>=19&&y<=29?globalThis.p0530(x,y):bordeZ(x,y)')}
}})
const {parts,hill,height,wall,dist}=await import(geo)
const {World,spawn,bearing,C}=await import(engine)
hooks.deregister()
const dt=1/C.simulacionHz
const [a,b]=parts[530][1][0],l=dist(a,b)
const u=b.map((x,j)=>(x-a[j])/l),v=[-u[1],u[0]]
const point=(p,dir,along,sign,s)=>p.map((x,i)=>x+dir[i]*along+sign[i]*s)
const local=(s,m)=>point(a,u,s,v,m)
const line=(q,p,dir)=>q.reduce((t,y,i)=>t+(y-p[i])*dir[i],0)
const {origen_s_e:o,direccion_s:t,direccion_exterior_e:n}=info
const lado=(s,m)=>point(o,t,s,n,m)
function iniciar(p,hasta){
 const a=spawn()
 a.lab=true;a.entry=-1;a.p=p;a.a=a.yaw=bearing(p,hasta)
 const w=new World(a)
 assert(w.configure(true,true))
 w.updateNPCs()
 return w
}
const round=v=>+v.toFixed(7)
function tramo(m,run,dir){
 const start=dir===1?3:5.25,end=dir===1?5.25:3
 const w=iniciar(local(start,m),local(end,m))
 let iter=0,stopped=0,s=start,z=height(w.data.p),dh=0
 while(iter<200&&stopped<15&&(end-s)*dir>0){
  w.step(dt,{y:1,run});iter++
  const p=w.data.p
  const h=height(p);s=line(p,a,u);dh=Math.max(dh,Math.abs(h-z));z=h
  stopped=w.speed<.0001?stopped+1:0
 }
 const fin=(end-s)*dir<=0
 assert(fin||stopped===15)
 return {distancia_m:m,modo:run?'carrera':'marcha',sentido:dir,pasos:iter,completado:fin,d_final_m:round(s),max_delta_z_aceptado_m:round(dh)}
}
function transversal(s,run){
 const p=lado(s,.725)
 if(wall(p,C.radioElvira,true))return null
 const w=iniciar(p,lado(s,-.65));let desp=10,dz=0,z=height(p)
 for(let j=0;j<130;j++){
  w.step(dt,{y:1,run})
  desp=Math.min(desp,line(w.data.p,o,n))
  const h=height(w.data.p);dz=Math.max(dz,Math.abs(h-z));z=h
  if(desp<-.30)break
 }
 return {distancia_linde_m:s,modo:run?'carrera':'marcha',entro_en_nivel_bajo:desp<-.30,distancia_minima_al_linde_m:round(desp),max_delta_z_aceptado_m:round(dz)}
}
function tests(nuevo){
 activo=nuevo
 const cases=[],extras=[],cortes=[]
 for(const m of [.2751,.3,.35,.4,.45,.5,.75])for(const run of [false,true])for(const dir of [1,-1])cases.push(tramo(m,run,dir))
 for(let i=0;i<56;i++)for(const run of [false,true])for(const dir of [1,-1])extras.push(tramo(round(.2751+i*.01),run,dir))
 for(let i=0;i<=40;i++)for(const run of [false,true]){const r=transversal(round(.10+i*.025),run);if(r)cortes.push(r)}
 const block=arr=>({marcha:arr.filter(t=>!t.completado&&t.modo==='marcha').length,carrera:arr.filter(t=>!t.completado&&t.modo==='carrera').length,max_delta_z_m:Math.max(...arr.map(t=>t.max_delta_z_aceptado_m))})
 const cap=info.apoyos.map(([x,y,z])=>Math.abs(height([x,y])-z))
 const q=[0,.05,.1,.275,.5].map(e=>height(local(4.7,e)))
 return {bloqueos:block(cases),pruebas_laterales:cases,adicionales:{n:extras.length,bloqueos:block(extras)},acercamientos_transversales:{n:cortes.length,entradas_al_lado_bajo:cortes.filter(v=>v.entro_en_nivel_bajo).length,distancia_minima_al_linde_m:Math.min(...cortes.map(c=>c.distancia_minima_al_linde_m)),casos:cortes.filter(c=>c.entro_en_nivel_bajo)},max_error_15_apoyos_m:Math.max(...cap),cotas_s_470_m:q.map(z=>round(z+900))}
}
let maxErr=0
for(let i=0;i<=250;i++)for(let j=0;j<=250;j++){
 const x=-5.5+i*.01,y=19+j*.01,z=cota(x,y)
 assert(Number.isFinite(z),'Sin altura '+[x,y])
 if(!i||!j||i===250||j===250)maxErr=Math.max(maxErr,Math.abs(height([x,y])-z))
}
assert(maxErr<1e-5)
const d={node:process.version,sha,hz:C.simulacionHz,metodo:'Se usa World.step y height. Se alterna en memoria la respuesta de bordeZ dentro del recorte de 2,50 m de lado. Se conserva el resto del motor. El primer grupo reproduce las distancias y sentidos de Precision/Interferencias. El segundo grupo recorre 56 separaciones de 27,51 a 82,51 cm. La tercera prueba aproxima al avatar al linde desde la calle con rumbo perpendicular. No cubre todas las direcciones ni autoriza el paso.',control_1cm:{consultas:251*251,error_max_perimetro_m:maxErr},previo:tests(false),propuesta:tests(true)}
// Comparación del recorte virtual con la función integrada del prototipo.
if(file('../../PrototipoWeb/borde.js').toString('utf8').includes('Pie0530.json')){
 globalThis.nativo0530=true
 let dif=0
 for(let i=0;i<=250;i++)for(let j=0;j<=250;j++){
  const x=-5.5+i*.01,y=19+j*.01
  dif=Math.max(dif,Math.abs(height([x,y])-cota(x,y)))
 }
 assert(dif<1.e-5)
 const real=tests(true)
 assert.deepEqual(real,d.propuesta)
 d.integrado={consultas:251*251,diferencia_maxima_m:dif,mismos_resultados:true,metodo:'Se usa bordeZ del prototipo en las 334 pruebas y se compara con el recorte de ensayo.'}
}
for(const f of sources)assert.equal(hash(f),sha[f])
writeFileSync(url('./prueba_0530.json'),JSON.stringify(d,null,2)+'\n')
for(const mode of [d.previo,d.propuesta])console.log(mode.bloqueos,mode.adicionales,mode.acercamientos_transversales.n,mode.acercamientos_transversales.entradas_al_lado_bajo,mode.max_error_15_apoyos_m,mode.cotas_s_470_m)
assert.equal(d.propuesta.bloqueos.marcha+d.propuesta.bloqueos.carrera,0)
assert.equal(d.propuesta.adicionales.bloqueos.marcha+d.propuesta.adicionales.bloqueos.carrera,0)
assert.equal(d.propuesta.acercamientos_transversales.entradas_al_lado_bajo,0)
