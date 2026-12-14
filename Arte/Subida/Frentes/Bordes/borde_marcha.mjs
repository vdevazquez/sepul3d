// Estudio aislado. Se conserva la huella de todos los edificios y se superponen los prismas de prueba.
import {readFileSync as file,writeFileSync as save} from 'node:fs'
import {registerHooks} from 'node:module'
import assert from 'node:assert/strict'
const url=f=>new URL(f,import.meta.url),read=f=>JSON.parse(file(url(f))),web='../../../../PrototipoWeb/'
const lista=['Cierre','Patio'],extra=lista.flatMap(id=>read('./prismas_'+id.toLowerCase()+'.json').map(p=>({...p,id})))
registerHooks({load(path,ctx,next){
 if(path!==url(web+'contornos.json').href)return next(path,ctx)
 const datos=read(web+'contornos.json').filter(p=>!lista.includes(p.id))
 return {format:'json',source:JSON.stringify([...datos,...extra]),shortCircuit:true}
}})
const {World,spawn,C,bearing}=await import(web+'motor.js')
const {height,wall,hill,dist,path,closest,lerp,move}=await import(web+'geo.js')
const formas=read('./Formas.json'),cierre=formas.Cierre,dt=1/C.simulacionHz,red=a=>+a.toFixed(5),round=p=>p.map(red)
const borde=cierre.posiciones.map((p,j)=>p.map((x,k)=>x+cierre.direcciones[j][k]*(cierre.ancho/2+.014)))
const exterior=path(borde)
const ensayo=(tramo,origen,destino,run,limite)=>{
 const d=spawn();d.lab=true;d.entry=-1;d.p=origen.slice();d.a=d.yaw=bearing(origen,destino)
 const w=new World(d)
 if(!w.configure(false,true))return {tramo,run,inicio_imposible:true}
 w.updateNPCs()
 let tocar=0,cam=0,v=0,i=0,dmin=1e6,llegada=null,fin=false
 for(;i<650;i++){
   const anterior=w.data.p
   w.step(dt,{x:0,y:1,run})
   const p=w.data.p,eye=w.camera(dt,false,false),h=wall(p,C.radioElvira+.0005,true)
   if(wall(p,C.radioElvira-.0005,true))tocar++
   if(wall(eye.position,.12,true,eye.z)||eye.z<height(eye.position)+.12)cam++
   v=Math.max(v,w.speed);dmin=Math.min(dmin,dist(p,destino))
   if(limite&&h?.id==='Cierre'){llegada=p;fin=true;break}
   if(dist(p,destino)<.041){fin=true;break}
   if(i>10&&dist(p,anterior)<1.e-6)break
 }
 return {tramo,run,pasos:i+1,vmax_ms:red(v),fin,limite,contacto_cierre:llegada&&round(llegada),dmin_m:red(dmin),ultimo:round([...w.data.p,height(w.data.p)]),penetraciones:tocar,camaras:cam}
}
const resultados=[]
for(const p of read('./Contraste.json').PV37.puntos){
 const meta=p.xyz.slice(0,2)
 for(const run of [false,true])resultados.push(ensayo(p.id,hill.near(meta).q,meta,run,true))
}
const rec=path(cierre.posiciones)
for(let s=.38;s<rec.length-1.6;s+=.44){
 const meta=rec.at(s),ini=hill.near(meta).q
 for(const run of [false,true])resultados.push(ensayo('CP'+red(s),ini,meta,run,true))
}
// Paralelas trazadas en el exterior del paño por tramos rectos entre sus secciones. Movimiento nativo, sin multiplicador de velocidad.
const recorridos=[]
for(const e of [.31,.49,.8,1.10])for(const destino of ['hasta_pared','hasta_giro','hacia_plaza']){
 const puntos=borde.map((p,j)=>p.map((x,k)=>x+cierre.direcciones[j][k]*e))
 // El último tramo llega a la cara del edificio y ya no es paralelo al corredor.
 if(destino!=='hasta_pared')puntos.pop()
 if(destino==='hacia_plaza'){
   // Paralela de prueba a la fachada 004. Solo comprueba gálibo, sin accesos a la finca.
   const a=[-18.62,20.76],b=[-19.38,16.85],t=b.map((x,k)=>(x-a[k])/dist(a,b)),n=[-t[1],t[0]]
   for(const s of [1.50,2.4,3.4])puntos.push(a.map((x,k)=>x+t[k]*s+n[k]*(e+.457)))
 }
 for(const sentido of [1,-1])for(const u of [1.65,4.2]){
  let p=sentido==1?puntos[0]:puntos.at(-1),recorrido=0,fallo,mayor=0
  const origen_imposible=wall(p,C.radioElvira,true)?.id??null
  for(const meta of (sentido==1?puntos.slice(1):puntos.slice(0,-1).reverse())){
   while(dist(meta,p)>1.e-5){
    const q=move(p,lerp(p,meta,Math.min(1,dt*u/dist(meta,p))),C.radioElvira,true)
    if(dist(p,q)<1e-6||dist(meta,p)<=dist(meta,q)){fallo=round(p);break}
    mayor=Math.max(mayor,Math.abs(height(p)-height(q)));recorrido+=dist(p,q);p=q
   }
   if(fallo)break
  }
  recorridos.push({destino,e,sentido,origen_imposible,obstaculo:fallo?wall(p,C.radioElvira+.001,true)?.id:null,velocidad_ms:u,recorrido_m:red(recorrido),salto_m:red(mayor),fallo:fallo||null})
 }
}
for(const r of resultados.filter(e=>!e.fin))console.log('Pendiente',r.tramo,r.run,r.ultimo)
for(const r of recorridos.filter(e=>e.fallo&&e.destino!=='hasta_pared'))console.log('Freno',r)
console.log('Radiales',resultados.length,'llegadas',resultados.filter(e=>e.fin).length,'penetración o cámara',resultados.filter(e=>e.camaras||e.penetraciones).length)
console.log('Paralelas',recorridos.length,'completas',recorridos.filter(e=>!e.fallo&&!e.origen_imposible).length)
if(process.argv.includes('--guardar'))save(url('./Paso_exterior.json'),JSON.stringify({resultados,recorridos})+'\n')
