// Compara la retracción sobre la escalera de Trigo 3 sin tocar los archivos del juego.
// Un único cambio en memoria permite variar cuánto antes empieza el acercamiento.
import {registerHooks} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const url=f=>new URL(f,import.meta.url),file=f=>readFileSync(url(f)),hash=f=>createHash('sha256').update(file(f)).digest('hex')
const geo='../../PrototipoWeb/geo.js',motor='../../PrototipoWeb/motor.js',contornos='../../PrototipoWeb/contornos.json'
const src=[geo,motor,contornos],sha=Object.fromEntries(src.map(n=>[n,hash(n)]))
const patron=/anticipar\(access\.s\[7\]-[.\d]+,[.\d]+,[.\d]+\)/
const texto=file(motor).toString('utf8')
assert(patron.test(texto))
const hook=registerHooks({load(path,context,next){
 const res=next(path,context)
 if(path!==url(motor).href)return res
 const source=texto.replace(patron,'anticipar(access.s[7]-globalThis.centroDePrueba,.56,globalThis.radioDePrueba)')
 return {...res,source}
}})
const {World,spawn,C,bearing}=await import(motor)
const {access,dist,height,wall}=await import(geo)
hook.deregister()
function trial(gentle){
 const d=spawn();d.lab=true;d.entry=-1;d.p=access.at(.4);d.a=d.yaw=bearing(d.p,access.at(2))
 const w=new World(d)
 assert(w.configure(false,true));w.startWalk(access,1)
 const dt=1/C.simulacionHz,step=[]
 let last,prior,blocked=0,hidden=0,ms=0,mid=0,peak=0,acc=0,occ=0
 for(let i=0;i<3200;i++){
  w.step(dt,{})
  const cam=w.camera(dt,false,gentle),q=access.near(d.p)
  if(cam.shoulder)hidden++
  if(wall(d.p,C.radioElvira-.0005,true)||wall(cam.position,.12,true,cam.z)||cam.z<height(cam.position)+.12)blocked++
  if(last){
   const vec=[cam.position[0]-last.position[0],cam.position[1]-last.position[1],cam.z-last.z]
   const mag=Math.hypot(...vec)
   if(prior)acc=Math.max(acc,Math.hypot(...vec.map((u,j)=>u-prior[j])))
   if(mag>ms){ms=mag;mid=q.m;occ=wall(cam.position,.75,true,cam.z)?.id??'libre'}
   if(q.m>22.5&&q.m<28.85){step.push(mag);peak=Math.max(mag,peak)}
   prior=vec
  }
  last=cam;if(!w.follow)break
 }
 assert(w.info.startsWith('Fin'))
 step.sort((a,b)=>a-b)
 const round=t=>+t.toFixed(7)
 return [gentle?'suave':'normal',round(ms),round(mid),occ,round(acc),round(peak),round(step[Math.floor(.95*step.length)]),blocked,hidden]
}
const series=[]
for(const [a,b] of [[.93,.53],[1.03,.63],[1.08,.68],[1.13,.73],[1.18,.78],[1.23,.83],[1.28,.88],[1.33,.93],[1.38,.98],[1.43,1.03],[1.48,1.08],[1.53,1.13],[1.58,1.18]]){
 globalThis.centroDePrueba=a;globalThis.radioDePrueba=b
 for(const gentle of [false,true]){
  const row=[a,b,...trial(gentle)]
  console.log(row.join(' '));series.push(row)
 }
}
for(const v of src)assert.equal(hash(v),sha[v])
if(process.argv.includes('--guardar')){
 const cols='desplazamiento_centro_m;radio_m;modo;maximo_m;distancia_eje_m;obstaculo_mas_proximo;segunda_diferencia_maxima_m;maximo_en_escalera_m;p95_en_escalera_m;contactos;ocultaciones'
 writeFileSync(url('./Barrido_trigo.csv'),[cols,...series.map(q=>q.join(';'))].join('\n')+'\n')
}
