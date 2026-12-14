// Geometría del plano y la brújula. Sustituye únicamente el fondo fotográfico y la exportación de etiquetas.
// Registra las órdenes a Canvas. No requiere página, renderizador ni intercambio de datos por red.
import {readFileSync as f,writeFileSync as w}from'node:fs'
import {gunzipSync as g}from'node:zlib'
import {registerHooks}from'node:module'
import {fileURLToPath,pathToFileURL}from'node:url'
import {resolve,join}from'node:path'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
const proyecto=fileURLToPath(new URL('../../../../',import.meta.url))
const [destino='Mapa.json',...modos]=process.argv.slice(2)
if(!modos.length)modos.push('Marcha','Cruce','Extremo')
const sitio=k=>resolve(proyecto,'PrototipoWeb',k+'.js')
const ruta=k=>pathToFileURL(sitio(k)).href
const nombres=f(sitio('escena'),'utf8').match(/export const names=\{[^\n]+\}/)[0]
const sustituto=new Map([[ruta('paisaje'),'export const photo={image:{}}'],[ruta('escena'),nombres]])
const hook=registerHooks({load(url,c,siguiente){
 if(sustituto.has(url))return{format:'module',source:sustituto.get(url),shortCircuit:true}
 return siguiente(url,c)
}})
const {chart,coordinates,lookup}=await import(ruta('mapa'))
const {height,parts,dist}=await import(ruta('geo'))
hook.deregister()
const lectura=n=>JSON.parse(g(f(n+'.gz')))
const H=p=>createHash('sha256').update(f(p)).digest('hex')
const n=v=>Math.round(v*1e8)/1e8
const programas=Object.fromEntries(['juego','mapa','geo','escena'].map(k=>[k,H(sitio(k))]))
const resumen={prueba:'Flecha del mapa y de la brújula, inversión de coordenadas y posición del frente 0762. Se ejecuta chart en Node y se registran sus órdenes a Canvas. Se omite la imagen de fondo y se conserva la tabla de nombres de la escena.',programas,modos:{}}
const no=()=>{}
function lienzo(tam){
 let punto,angulo,marco
 const c={translate:(u,v)=>{punto=[u,v]},rotate:a=>{angulo=a},drawImage:(v,...p)=>{marco=p}}
 for(const k of ['beginPath','lineTo','fill','closePath','stroke','arc','save','clip','clearRect','fillRect','moveTo','fillText','strokeText','restore'])c[k]=no
 return [{width:tam,height:tam,getContext:()=>c},()=>({punto,angulo,marco})]
}
const testigos=[762,757,758,759].map(i=>{
 const q=parts[i][1][0]
 const p=[0,1].map(k=>q.reduce((s,x)=>s+x[k],0)/q.length)
 return [i,p]
})
for(const f of testigos)console.log(f[0],lookup(f[1]))
for(const m of modos){
 const paso=lectura(m),lector=lectura(m+'_lectura')
 const registros=JSON.parse(f(m+'.json')).registros
 assert.equal(paso.length,lector.length)
 let muestras=0,proyecciones=0,maxPie=0,maxUTM=0,maxGiro=0,estabilidad=0,maxPrueba=0
 const giros=[],deltas=[]
 const h=createHash('sha256')
 for(const [id,r]of registros.entries()){
  const pos=[r.inicio,Math.floor((r.inicio+r.fin)/2),r.fin-1]
  for(let i=r.inicio;i<r.fin;i++){
   const yaw=lector[i][2],foto=paso[i][8],s=paso[i]
   const giro=Math.abs(Math.atan2(Math.sin(foto-yaw),Math.cos(foto-yaw)))*180/Math.PI
   giros.push(giro)
   if(i>r.inicio)deltas.push(Math.abs(giro-giros.at(-2)))
   const q=s.slice(1,3)
   const [E,N,Z]=coordinates(q).split(' · ').map(parseFloat)
   maxUTM=Math.max(maxUTM,Math.abs(E-437250-q[0]),Math.abs(N-4572050-q[1]),Math.abs(Z-900-s[3]))
   h.update(JSON.stringify([E,N,Z,yaw]))
   if(!pos.includes(i)||id%19!==0&&id+1!==registros.length)continue
   muestras++
   const d={data:{p:q,yaw,m:[0,0],lab:true},active:new Set(),pos:{}}
   for(const [tam,grande,ortofoto]of [[360,false,false],[920,true,false],[920,true,true]]){
    const [ctx,datos]=lienzo(tam),toPoint=chart(ctx,d,grande,ortofoto),val=datos()
    const ver=toPoint(val.punto[0]/tam,val.punto[1]/tam)
    maxPie=Math.max(maxPie,dist(q,ver))
    maxGiro=Math.max(maxGiro,Math.abs(yaw-val.angulo))
    if(ortofoto){
      const [x,y,w,h]=val.marco
      maxPrueba=Math.max(maxPrueba,dist(toPoint(x/tam,y/tam),[-225,225]),dist(toPoint((x+w)/tam,(y+h)/tam),[225,-225]))
    }
    const a=toPoint(0,0),b=toPoint(1,1)
    for(const [id,p]of testigos){
      const u=(p[0]-a[0])/(b[0]-a[0]),v=(p[1]-a[1])/(b[1]-a[1])
      const z=toPoint(u,v)
      estabilidad=Math.max(estabilidad,dist(z,p))
      if(muestras<3)assert.equal(lookup(z),lookup(p))
    }
    proyecciones++
   }
  }
 }
 const pct=l=>{l.sort((a,b)=>a-b);return [.5,.95,1].map(p=>n(l[Math.floor((l.length-1)*p)]))}
 resumen.modos[m]={lecturas:paso.length,muestras,proyecciones,maximo_marcador_m:maxPie,error_coordenadas_m:maxUTM,error_giro_rad:maxGiro,inversion_m:estabilidad,marco_ortofoto_m:maxPrueba,
   diferencia_flecha_optica_grados_p50_p95_max:pct(giros),cambio_diferencia_grados_p50_p95_max:pct(deltas),sha256_coordenadas_y_rumbo:h.digest('hex')}
 assert.ok(maxPie<1e-8&&maxGiro<1e-8&&maxUTM<=.00503&&estabilidad<1e-8&&maxPrueba<1e-8)
 console.log(m,muestras,proyecciones,n(maxUTM),n(maxPie),resumen.modos[m].sha256_coordenadas_y_rumbo.slice(0,16))
}
resumen.testigos=testigos.map(([id,p])=>({id,etiqueta:lookup(p)}))
w(destino,JSON.stringify(resumen,null,1))
