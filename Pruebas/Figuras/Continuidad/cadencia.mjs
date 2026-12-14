/**
 * Igual física, distinto ritmo de redibujo. Solo interviene el World real.
 * Se deja pasar una llamada a camera() cada N actualizaciones del mundo.
 * Incluye el giro de inspección manual de los segundos 48 a 50.
 */
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {World,main,spawn} from '../Apoyo/Ramal/banco.mjs'
const archivo=s=>new URL(s,import.meta.url),sello=x=>createHash('sha256').update(x).digest('hex')
const guion=fs.readFileSync(archivo('../../reproducir.js'),'utf8'),reproducir=new Function('return ('+guion+'\n)')()
globalThis.window=globalThis
const DT=1/60
function simular(N,eye=false,gentle=false) {
 const w=new World(spawn()),d=w.data,camara=w.camera.bind(w)
 const lista=[]
 let dt=0,emitidas=0,ultimo={arm:0,z:0},errorManual=0
 const inicializar=()=>{if(!w.configure(false,true))throw Error('Árbol en el inicio')}
 globalThis.game={w,main,stage:{resize(){}},opt:{eye,gentle},applyLayers:inicializar,
  tick:(paso,entrada)=>{
   const yaw=d.yaw
   w.step(paso,entrada)
   if(entrada.look)errorManual=Math.max(errorManual,Math.abs((d.yaw-yaw)-entrada.turn*paso))
   lista.push([...d.p,...d.m,d.a,d.ma,d.entry,d.yaw,Number(d.s.ramal),w.speed,w.ms])
  },
  draw:()=>{}}
 inicializar()
 if(N)ultimo=camara(DT,eye,gentle)
 w.camera=paso=>{
  dt+=paso
  if(N&&lista.length%N===0){ultimo=camara(dt,eye,gentle);dt=0;emitidas++}
  return ultimo
 }
 reproducir({kind:'ruta'});const fin=advance(7000)
 if(!fin.done||!window.record[0][1]||!window.record[1][1])throw Error('La ruta no ha terminado correctamente')
 return {lista,r:{cada:N||null,eye,gentle,emitidas,actualizaciones:lista.length,acciones:window.record,errorManual,
   sha256:sello(JSON.stringify(lista))}}
}
const motor=process.env.MOTOR||archivo('../../../PrototipoWeb/motor.js')
const resultado={motor:sello(fs.readFileSync(motor)),guion:sello(guion),nota:'Cada nulo omite la cámara de principio a fin. Diferencias en metros y radianes.',
 modos:[]}
const referencia=simular(1)
for(const [n,e,s] of [[1,false,false],[2,false,false],[5,false,false],[5,false,true],[5,true,false],[0,false,false]]){
 const {lista,r}=n===1?referencia:simular(n,e,s)
 let angulo=0,metros=0,primero
 if(lista.length!==referencia.lista.length)throw Error('Los recorridos tienen longitudes distintas')
 for(let i=0;i<lista.length;i++){
  const a=lista[i],b=referencia.lista[i]
  const diferencia=Math.abs(a[7]-b[7])
  const p=Math.hypot(a[0]-b[0],a[1]-b[1]),m=Math.hypot(a[2]-b[2],a[3]-b[3])
  if(!primero&&Math.max(diferencia,p,m)>1e-10)primero=i+1
  angulo=Math.max(angulo,diferencia);metros=Math.max(metros,p,m)
 }
 resultado.modos.push({...r,primero:primero||null,angulo,metros})
 console.log(n,e,s,lista.length,angulo,metros,r.errorManual,r.sha256.slice(0,8))
}
resultado.identicas=resultado.modos.every(r=>r.sha256===referencia.r.sha256)
const destino=archivo((process.env.SERIE||'Banco')+'/')
fs.mkdirSync(destino,{recursive:true})
fs.writeFileSync(new URL('Cadencia.json',destino),JSON.stringify(resultado,null,2)+'\n')
