// Simulación del último tramo del eje OSM 292662915. Comparación del paso y de la cámara.
// node prueba_desembarco.mjs --guardar
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import info from './medicion_desembarco.json' with {type:'json'}
const url=f=>new URL(f,import.meta.url),file=f=>readFileSync(url(f)),hash=f=>createHash('sha256').update(file(f)).digest('hex')
const paths=process.argv.slice(2).filter(t=>t.endsWith('.json'))
const candidato=paths[0]??'./Desembarco.json'
const src=['./medicion_desembarco.json','../Nube/suelo2025.json','../../PrototipoWeb/motor.js','../../PrototipoWeb/geo.js','../../PrototipoWeb/borde.js','../../PrototipoWeb/control.json','../../PrototipoWeb/contornos.json']
const sha=Object.fromEntries(src.map(t=>[t,hash(t)]))
const geo=url('../../PrototipoWeb/geo.js').href
const engine=url('../../PrototipoWeb/motor.js').href
const patch=JSON.parse(file(candidato))
const verts=patch.vertices.map(q=>q.map(Math.fround))
const cells=new Set(patch.celdas.map(([i,j])=>i*1000+j))
const address=(x,y)=>(Math.floor((152.5-y)*2)*1000+Math.floor((152.5+x)*2))
const bins=new Map()
for(const [i,j,k] of patch.triangulos){
 const [a,b,c]=[verts[i],verts[j],verts[k]],x=a[0],y=a[1],u=b[0]-x,v=b[1]-y,w=c[0]-x,r=c[1]-y,D=u*r-v*w
 assert(D>1e-8)
 const entry=[x,y,a[2],b[2]-a[2],c[2]-a[2],r/D,-w/D,-v/D,u/D]
 const lo=address(Math.min(x,b[0],c[0]),Math.max(y,b[1],c[1]))
 const hi=address(Math.max(x,b[0],c[0]),Math.min(y,b[1],c[1]))
 for(let m=Math.floor(lo/1000);m<=Math.floor(hi/1000);m++)for(let n=lo%1000;n<=hi%1000;n++){
  const h=m*1000+n
  if(!cells.has(h))continue
  if(!bins.has(h))bins.set(h,[])
  bins.get(h).push(entry)
 }
}
function cota(x,y){
 const q=bins.get(address(x,y))
 if(!q)return
 for(const [x0,y0,z0,bz,cz,ux,uy,vx,vy] of q){
  const dx=x-x0,dy=y-y0,u=ux*dx+uy*dy,v=vx*dx+vy*dy
  if(u>=-1e-8&&v>=-1e-8&&u+v<=1.00000001)return z0+u*bz+v*cz
 }
}
let activo=false
globalThis.ensayoSubida=(x,y)=>activo?cota(x,y):undefined
let hooks=registerHooks({load(path,context,next){
 const res=next(path,context)
 if(path!==geo)return res
 const src=Buffer.from(res.source).toString('utf8')
 const key='const patch=bordeZ(x,y)'
 assert(src.includes(key),'Revisar el punto de entrada en geo.js')
 return {...res,source:src.replace(key,'const patch=!globalThis.nativoSubida&&x>=-60.5&&x<=-55&&y>=36.5&&y<=41.5?globalThis.ensayoSubida(x,y):bordeZ(x,y)')}
}})
const {hill,height,wall,dist,arranqueSubida}=await import(geo)
const {World,spawn,bearing,C}=await import(engine)
hooks.deregister()
const dt=1/C.simulacionHz
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=info
const pos=(s,m)=>o.map((q,i)=>q+(s-L)*u[i]+m*v[i])
const pk=p=>L+p.reduce((t,y,i)=>t+(y-o[i])*u[i],0)
const round=v=>+v.toFixed(7)
const stats=a=>({max:round(Math.max(...a)),rms:round(Math.sqrt(a.reduce((q,x)=>q+x*x,0)/a.length)),p95:round(a.slice().sort((x,y)=>x-y)[Math.floor(.95*a.length)])})
function inicial(p,hasta,angulo=null){
 const a=spawn()
 a.lab=true;a.entry=-1;a.p=p;a.a=a.yaw=angulo??bearing(p,hasta)
 const w=new World(a)
 assert(w.configure(false,true))
 w.updateNPCs()
 return w
}
function tramo(m,run,dir,guide=false,gentle=false){
 const start=dir===1?87.85:92.65,end=dir===1?92.65:87.85
 const w=guide?inicial(dir===1?arranqueSubida.slice():hill.at(hill.length-.3),hill.at(dir===1?2:hill.length-2),dir===1?-1.145:null):inicial(pos(start,m),pos(end,m))
 if(guide)w.startWalk(hill,dir)
 let iter=0,stopped=0,s=start,z=height(w.data.p),dh=[],dc=[],dz2=[],prev=null,pdz=0,contactos=0,cruces=0,descensos=0
 let j=0
 while(iter<6700&&stopped<15&&(guide?!!w.follow:(end-s)*dir>0)){
  w.step(dt,guide?{}:{y:1,run});iter++
  const p=w.data.p
  const h=height(p);s=pk(p)
  const cam=w.camera(dt,false,gentle)
  if(s>88.1&&s<92.55){
   const dz=h-z
   if(++j>1)dz2.push(Math.abs(dz-pdz))
   if(dz*dir<-.00001)descensos++
   dh.push(Math.abs(dz));pdz=dz
   if(wall(p,C.radioElvira-.0005,true)||wall(cam.position,.12,true,cam.z))contactos++
   if(cam.z<height(cam.position)+.12)cruces++
   if(prev)dc.push(Math.hypot(cam.position[0]-prev.position[0],cam.position[1]-prev.position[1],cam.z-prev.z))
  }
  z=h;prev=cam;stopped=w.speed<.0001?stopped+1:0
 }
 const fin=guide?(w.info.startsWith('Fin')&&!w.follow):(end-s)*dir<=0
 assert(dh.length>0&&dc.length>0&&dz2.length>0)
 return {e_m:m,intento_carrera:run,sentido:dir,guia:guide,suave:gentle,pasos:iter,analizados:dh.length,completado:fin,delta_z_m:stats(dh),segunda_diferencia_m:stats(dz2),delta_camara_m:stats(dc),inversiones:descensos,toques:contactos,camara_bajo_margen:cruces}
}
function tests(nuevo){
 activo=nuevo
 const cases=[],guides=[]
 for(const m of [-1.25,-1,-.75,-.5,-.25,0,.25,.5,.75,1,1.25])for(const run of [false,true])for(const dir of [1,-1])cases.push(tramo(m,run,dir))
 for(const dir of [1,-1])for(const suave of [false,true])guides.push(tramo(0,false,dir,true,suave))
 const all=cases.concat(guides)
 const total=k=>all.reduce((a,t)=>a+t[k],0)
 return {n:all.length,sin_acabar:all.filter(t=>!t.completado).length,contactos:total('toques'),inversiones:total('inversiones'),camara_bajo_margen:total('camara_bajo_margen'),pasos_analizados:total('analizados'),max_delta_z_m:Math.max(...all.map(t=>t.delta_z_m.max)),max_delta_camara_m:Math.max(...all.map(t=>t.delta_camara_m.max)),max_segunda_diferencia_m:Math.max(...all.map(t=>t.segunda_diferencia_m.max)),guiados:guides,manuales:cases}
}
const d={node:process.version,sha,sha_malla:hash(candidato),hz:C.simulacionHz,metodo:'Se usa World.step y height. Se alterna en memoria la respuesta de bordeZ dentro del recorte de ensayo y se conserva el resto del motor. El primer grupo recorre once separaciones del eje en ambos sentidos con y sin solicitar carrera. El juego conserva el límite de velocidad de las escaleras. Luego se ejecutan las cuatro marchas guiadas completas, con cámara normal y suave. Las métricas se toman entre S 88,10 y 92,55 m, donde S es la proyección sobre el último tramo de la vía OSM 292662915.',previo:tests(false),propuesta:tests(true)}
let maxDif=0,consultas=0
const integrado=file('../../PrototipoWeb/borde.js').toString('utf8').includes('Desembarco.json')&&!paths.length
globalThis.nativoSubida=integrado
for(const [a,b] of patch.celdas)for(let i=0;i<50;i++)for(let j=0;j<50;j++){
 const x=b*.5-152.5+i*.01,y=152.5-a*.5-j*.01,z=cota(x,y)
 assert(Number.isFinite(z),'Sin altura '+[x,y])
 maxDif=Math.max(maxDif,Math.abs(height([x,y])-z));consultas++
}
assert(maxDif<1e-5)
d.control={consultas,diferencia_maxima_m:maxDif,integrado}
if(integrado){
 const real=tests(true)
 assert.deepEqual(real,d.propuesta)
 d.control.mismos_resultados=true
}
for(const f of src)assert.equal(hash(f),sha[f])
if(process.argv.includes('--guardar')&&!paths.length)writeFileSync(url('./prueba_desembarco.json'),JSON.stringify(d,null,2)+'\n')
for(const k of ['previo','propuesta']){
 const {guiados,manuales,...res}=d[k];console.log(k,res,guiados.map(t=>[t.pasos,t.delta_z_m.max,t.segunda_diferencia_m.max,t.delta_camara_m.max]))
}
assert.equal(d.propuesta.sin_acabar+d.propuesta.contactos+d.propuesta.camara_bajo_margen,0)
