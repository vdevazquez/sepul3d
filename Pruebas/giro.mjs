/** Barrido al Reloj mientras se lleva la mula. Reproducción del control, sin pintar. */
import fs from 'node:fs'
import {resolve} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const aqui=fileURLToPath(new URL('.',import.meta.url))
const prueba=process.argv.find(s=>s.startsWith('--origen='))
const dir=prueba?resolve(prueba.slice(9)):resolve(aqui,'..')
const {World,spawn,angle}=await import(pathToFileURL(resolve(dir,'PrototipoWeb/motor.js')))
const {main,hill,wall,dist,height}=await import(pathToFileURL(resolve(dir,'PrototipoWeb/geo.js')))
const leer=f=>fs.readFileSync(resolve(dir,f),'utf8')
const archivos=['Pruebas/reproducir.js','Pruebas/maniobra.js','Pruebas/balcon.js','PrototipoWeb/motor.js','PrototipoWeb/geo.js']
const control=k=>Function('return ('+leer('Pruebas/'+k+'.js')+'\n)')()
const SHA256=Object.fromEntries(archivos.map(k=>[k,createHash('sha256').update(leer(k)).digest('hex')]))
const red=x=>+x.toFixed(5)
globalThis.window=globalThis
const resultados=[]
for(const suave of [false,true]){
 const w=new World(spawn()),d=w.data,datos=[]
 globalThis.game={w,main,hill,opt:{gentle:suave,eye:false},stage:{resize(){}},applyLayers:()=>w.configure(false,true),
  tick:(dt,u)=>w.step(dt,u),draw:()=>{
    const v=w.camera(0,false,suave),p=v.position,ant=datos.at(-1),s=i/60,om=ant?angle(v.yaw-ant.yaw)*60*180/Math.PI:0
    const choque=!!wall(p,.12,d.lab,v.z)||v.z<height(p)+.12||!!wall(d.p,.2745,d.lab)
    datos.push({s,yaw:v.yaw,pos:p,z:v.z,giro:om,cambio:ant?om-ant.giro:0,paso:ant?Math.hypot(dist(ant.pos,p),ant.z-v.z)*100:0,choque})
  }}
 control('maniobra')()
 control('balcon')()
 control('reproducir')({kind:'ruta'})
 for(let j=1;j<=1880;j++)advance(j)
 const tramo=datos.filter(f=>19<=f.s&&f.s<=30.7)
 const alrededor=datos.filter(f=>23.37<=f.s&&f.s<=23.59)
 const medir=(lista,k)=>{
    const v=lista.slice().sort((a,b)=>Math.abs(a[k])-Math.abs(b[k]))
    const q=t=>red(Math.abs(v[Math.ceil(t*v.length)-1][k]))
    return {mediana:q(.5),p95:q(.95),p99:q(.99),maximo:q(1),instante_s:red(v.at(-1).s)}
 }
 const parte=lista=>({n:lista.length,giro_grados_s:medir(lista,'giro'),cambio_giro_entre_muestras_grados_s:medir(lista,'cambio'),salto_camara_cm:medir(lista,'paso')})
 const inf={suave,choques:datos.filter(q=>q.choque).length,barrido:parte(tramo),transicion:parte(alrededor)}
 resultados.push(inf)
 console.log(suave,inf.choques,inf.barrido.giro_grados_s.maximo,inf.transicion.giro_grados_s.maximo,inf.transicion.cambio_giro_entre_muestras_grados_s.maximo,inf.barrido.salto_camara_cm.maximo)
 assert.equal(inf.choques,0)
 if(!prueba&&!suave){
   assert(inf.transicion.cambio_giro_entre_muestras_grados_s.maximo<5)
   assert(inf.barrido.giro_grados_s.maximo<55)
   assert(inf.barrido.salto_camara_cm.maximo<13)
 }
}
const r={metodo:'60 Hz. Barrido entre 19 y 30,7 s y ventana del tirón de 23,37 a 23,59 s. Magnitudes absolutas. Se evalúa la simulación de la cámara y el personaje sin dibujar.',SHA256,resultados}
if(process.argv.includes('--guardar'))fs.writeFileSync(resolve(aqui,prueba?'Web/giro05.json':'Web/giro.json'),JSON.stringify(r,null,2)+'\n')
