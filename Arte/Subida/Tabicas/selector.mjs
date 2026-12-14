// Reproduce los cuatro estados de la vista de mapa sin modificar módulos del juego.
import{Worker,workerData,parentPort}from'node:worker_threads'
import{createHash}from'node:crypto'
import{fileURLToPath}from'node:url'
import{readFileSync,writeFileSync}from'node:fs'
import{resolve}from'node:path'
import assert from'node:assert/strict'
import{sitio,web,datos}from'./variante.mjs'
const sha=txt=>createHash('sha256').update(txt).digest('hex')
const href=workerData
if(href){
 globalThis.location=new URL(href)
 const {bordeZ,bordeApoyo,usarTabicas,usarNube,bordeFaces,bordeVertices,marchaFaces,marchaVertices,bordeCells}=await import(resolve(web,'borde.js'))
 const {height}=await import(resolve(web,'geo.js'))
 const {sueloVisual}=await import(resolve(web,'figuras.js'))
 const z=[],h=[],dif=[]
 for(const [i,j,k,t]of datos.triangulos){
  if(t!==0)continue
  const v=[i,j,k].map(n=>datos.vertices[n].map(Math.fround))
  const x=(v[0][0]+v[1][0]+v[2][0])/3,y=(v[0][1]+v[1][1]+v[2][1])/3,p=(v[0][2]+v[1][2]+v[2][2])/3
  const m=height([x,y]),a=sueloVisual([x,y])
  assert.ok(Number.isFinite(m)&&Number.isFinite(a))
  if(usarNube){
   assert.equal(bordeZ(x,y),m)
   assert.equal(bordeApoyo(x,y),a)
   assert.ok(Math.abs((usarTabicas?p:m)-a)<1e-6)
  }else{assert.equal(bordeApoyo(x,y),undefined);assert.equal(bordeZ(x,y),undefined)}
  z.push(m);h.push(a);dif.push(Math.abs(m-a))
 }
 const sd=q=>sha(JSON.stringify(q))
 parentPort.postMessage({consulta:location.search,usarNube,usarTabicas,n:z.length,celdas:bordeCells.size,caras_borde:bordeFaces.length,caras_marcha:marchaFaces.length,
  posiciones:sd(z),suela:sd(h),malla_marcha:sd([marchaVertices,marchaFaces]),malla_dibujo:sd([bordeVertices,bordeFaces]),delta_max:Math.max(...dif)})
}else{
 const estados=[]
 for(const q of ['','?perfilContinuo=1','?mdt05=1','?mdt05=1&perfilContinuo=1']){
  const x=await new Promise((resolve,reject)=>{
    const worker=new Worker(new URL(import.meta.url),{workerData:'http://127.0.0.1/'+q})
    worker.once('message',resolve);worker.once('error',reject)
    worker.once('exit',code=>{if(code!==0)reject(new Error('Fallo de lectura del selector'))})
  })
  estados.push(x)
  assert.equal(x.usarTabicas,q==='')
  assert.equal(x.usarNube,!q.includes('mdt05'))
 }
 const [activo,continuo,a,b]=estados
 assert.deepEqual({...a,consulta:b.consulta},b)
 assert.equal(activo.posiciones,continuo.posiciones)
 assert.equal(activo.malla_marcha,continuo.malla_marcha)
 assert.equal(continuo.malla_dibujo,continuo.malla_marcha)
 assert.equal(continuo.suela,continuo.posiciones)
 assert.notEqual(activo.suela,continuo.suela)
 assert.equal(activo.caras_borde-continuo.caras_borde,5222-898)
 const ref=Object.fromEntries(['borde','figuras','pisadas','sombraContacto','geo','tramado','juego'].map(k=>[k+'.js',sha(readFileSync(resolve(web,k+'.js')))]))
 writeFileSync(resolve(sitio,'Selector_H06.json'),JSON.stringify({ref,estados},null,1)+'\n')
 console.log(estados.map(s=>[s.consulta,s.n,s.delta_max]))
}
