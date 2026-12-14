// Rama de control físico para la cámara junto a las casas del Trigo.
import {pathToFileURL,fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
import {writeFileSync,readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {strict as assert} from 'node:assert'
const base=process.argv[2]||fileURLToPath(new URL('../..',import.meta.url))
const url=f=>pathToFileURL(resolve(base,'PrototipoWeb',f))
const {World,comienzo,angle}=await import(url('motor.js'))
const {dist,clamp,wall,usarNube}=await import(url('geo.js'))
const {sin,cos,hypot,max,min,abs,round,PI}=Math
const resultados=[]
const dt=1/60
function maniobra(arranque,espera,cantidad,ticks,ady,rueda,lowMotion,quieta){
 const d=comienzo();d.lab=usarNube
 const w=new World(d);w.configure(false,true)
 const seq=[]
 let prev=w.camera(dt,false,lowMotion)
 let i=0,primero
 const pasos=[[arranque,'w+'],[espera,''],[1,'r'],[ticks,quieta?'':'w',cantidad,ady,rueda],[90,'']]
 for(const [duracion,tecla,x=0,y=0,z=0] of pasos){
   if(tecla==='r'){
    const r=w.act('mula','tomar')
    assert(r.ok,'Recoger el ramal tras '+arranque+' pasos')
    primero=i+1
   }
   if(z)d.zoom=clamp(d.zoom+z*.004,1.15,5.9)
   for(let j=1;j<=duracion;j++){
    const mover=a=>round(a*j/duracion)-round(a*(j-1)/duracion)
    d.yaw+=mover(x)*.004;d.pitch=clamp(d.pitch+mover(y)*.003,-.42,1.05)
    i++
    w.step(dt,{y:+tecla.includes('w'),run:tecla.includes('+'),look:!!(x||y)})
    const q=w.camera(dt,false,lowMotion)
    const paso=hypot(dist(q.position,prev.position),q.z-prev.z),pendiente=180*angle(q.pitch-prev.pitch)/PI
    const c=wall(q.position,.125,d.lab,q.z)
    const prueba=w.camera(0,false,lowMotion)
    const repite=hypot(dist(q.position,prueba.position),q.z-prueba.z)
    const valor={i,tiempo:i/60,salto:paso,yaw:d.yaw,y:d.pitch,v:w.speed,p:d.p,m:d.m,alza:w.camLead,brazo:q.arm,largo:w.separacion,pos:[...q.position,q.z],frac:w.arm,opacidad:q.presencia,choque:c?.id??null,hombro:q.shoulder,pendiente,lado:w.side,repite}
    seq.push(valor);prev=q
   }
 }
 const peor=k=>seq.filter(r=>r.i>=primero).reduce((a,b)=>abs(a[k])<abs(b[k])?b:a)
 const pico=peor('salto'),cambio=peor('pendiente')
 const resumen={arranque,espera,cantidad,ticks,ady,rueda,lowMotion,quieta,primero,i,pico:pico.i,max:pico.salto,caida:cambio.pendiente,picoAng:cambio.i,
 muros:seq.filter(q=>q.choque).length,oculta:seq.filter(q=>q.hombro).length,repetido:max(...seq.map(q=>q.repite))}
 return resumen
}

// Una desviación de dos pasos al llegar al muro o bajar la rueda antes
// de la órbita puede cambiar el perfil que la lente encuentra al girar.
for(const a of [143,145,147,151,154,157,160,163])
 for(const ticks of [40,45,60])
  for(const suave of [false,true])
   for(const rueda of [0,240])
    for(const x of [-393,393])
     resultados.push(maniobra(a,12,x,ticks,16,rueda,suave,true))
const firma=nombre=>createHash('sha256').update(readFileSync(url(nombre))).digest('hex')
const fuentes=Object.fromEntries(['motor.js','geo.js','viraje.js','distancia.js','control.json'].map(n=>[n,firma(n)]))
const red=v=>+v.toFixed(7),peor=k=>resultados.reduce((a,b)=>abs(a[k])<abs(b[k])?b:a)
const sum=k=>resultados.reduce((s,v)=>s+v[k],0)
const informe={fuentes,hz:60,casos:resultados.length,pasos:sum('i'),muros:sum('muros'),
  salto_m:red(peor('max').max),variacion_pitch_grados:red(abs(peor('caida').caida)),
  lecturas_sin_avance_m:red(peor('repetido').repetido),peor:peor('max')}
console.log(informe)
if(process.argv[3])writeFileSync(process.argv[3],JSON.stringify({...informe,resultados},(_,x)=>typeof x==='number'?red(x):x,1)+'\n')
if(!process.argv.includes('--informativo')){
 assert.equal(resultados.length,192)
 assert.equal(informe.muros,0)
 assert(informe.lecturas_sin_avance_m<.00001)
 assert(informe.salto_m<.27)
}
