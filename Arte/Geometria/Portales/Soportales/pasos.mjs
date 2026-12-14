/** Trazas en memoria del motor, sin modificaciones de estado persistente ni estaciones de misión. */
import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const bytes=p=>readFileSync(new URL(p,import.meta.url))
const huella=p=>createHash('sha256').update(bytes(p)).digest('hex')
// La prueba puede reponer las dos configuraciones tras adoptar una de ellas.
// Solo se cambia el array en memoria de este proceso. El juego no se recompila.
const variante=process.argv.includes('--fondo')
const original='../../../../PrototipoWeb/contornos.json'
const antes=JSON.parse(bytes(original)).filter(c=>!(c.id==='Sur19'&&c.elemento?.startsWith('España 19 · ')))
const nuevos=JSON.parse(bytes('Cierre19.json')).map(c=>({...c,id:'Sur19'}))
const source=JSON.stringify(variante?[...antes,...nuevos]:antes)
registerHooks({load(url,ctx,next){
 if(url===new URL(original,import.meta.url).href)return {format:'json',source,shortCircuit:true}
 return next(url,ctx)
}})
const {World,spawn,C,bearing}=await import('../../../../PrototipoWeb/motor.js')
const {height,dist,invadido,wall,move}=await import('../../../../PrototipoWeb/geo.js')
const z=JSON.parse(bytes('Luces.json')),traza=[]
const sumas=Object.fromEntries(['motor.js','geo.js','control.json','contornos.json','viraje.js','distancia.js','contactoMula.js','borde.js','../Arte/Referencias/Sur18/techo.js','../Arte/Subida/Ladera/camara.js'].map(k=>[k,huella('../../../../PrototipoWeb/'+k)]))
const dt=1/C.simulacionHz
const larga=process.argv.includes('--larga')
const pruebas=larga?z.franjas.filter(f=>f.numero!==7).map(o=>{
 const [a,b]=o.puntos,delta=dist(a,b),T=b.map((q,i)=>(q-a[i])/delta)
 const ext=[T[1],-T[0]]
 const planos=[.65,1,1.25]
 return planos.map(offset=>({boca:String(o.numero)+' L '+offset,ini:a.map((r,i)=>r+.45*T[i]+offset*ext[i]),fin:b.map((r,i)=>r-.45*T[i]+offset*ext[i])}))
}).flat():z.bocas
for(const f of pruebas){
 for(const direccion of [1,-1])for(const run of [false,true])for(const first of [false,true]){
  const at=d=>[0,1].map(i=>f.centro[i]+d*f.N[i])
  const a=larga?(direccion===1?f.ini:f.fin):at(direccion===1?-.75:.80),b=larga?(direccion===1?f.fin:f.ini):at(direccion===1?.80:-.75)
  const impide=wall(a,C.radioElvira,true)||invadido(a,C.radioElvira)
  // El interior de una huella está cerrada incluso si el centro es lejano a los bordes.
  if(impide||direccion===-1&&f.cruza_dgc){
   traza.push({boca:f.boca,direccion,run,first,a,b,omitir:impide?'Inicio sobre obstáculo':'No iniciar dentro de '+f.cruza_dgc})
   continue
  }
  const d=spawn()
  d.p=a.slice();d.yaw=d.a=bearing(a,b);d.lab=true
  const w=new World(d)
  const delta=dist(a,b)
  let p0=a,subidaMax=0,cambios=0,invasiones=0,choques=0,bloqueo=0
  const fotogramas=[]
  for(let i=0;i<(larga?540:180);i++){
   w.step(dt,{y:1,run})
   const p=d.p.slice()
   const cam=w.camera(dt,first)
   const h=height(p)
   const avance=directional(p,a,b)/delta
   const dz=h-height(p0)
   subidaMax=Math.max(subidaMax,Math.abs(dz))
   if(cam.shoulder)cambios++
   if(wall(p,C.radioElvira-.0005,true)||invadido(p,C.radioElvira-.0005))invasiones++
   if(wall(cam.position,.19,true,cam.z))choques++
   fotogramas.push([[p[0],p[1],h+(first?C.ojo:1.38)],[...cam.position,cam.z],h,[cam.yaw,cam.pitch,cam.shoulder]])
   if(dist(p,p0)<1e-6)bloqueo++;else bloqueo=0
   p0=p
   if(avance>=delta-1e-5||bloqueo>=10)break
  }
  traza.push({boca:f.boca,direccion,run,first,a,b,llego:dist(p0,b)<.076,error:dist(p0,b),posicion:p0,subidaMax,cambios,invasiones,choques,fotogramas})
 }
}
function directional(p,a,b){return (p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1])}
process.stdout.write(JSON.stringify({huellas:sumas,con_extension:variante,sha_efectivo:createHash("sha256").update(source).digest("hex"),hz:C.simulacionHz,traza}))
