/** Ensayo de la lectura de la mano izquierda al pasar los dos caminantes.
 * Conservar las poses de Stage. La oclusión se separa por capas a 1280×720.
 * El atributo de piel separa la mano del puño de la manga. */
import{readFileSync,mkdirSync,writeFileSync}from'node:fs'
import{fileURLToPath}from'node:url'
import{registerHooks}from'node:module'
import{createHash}from'node:crypto'
import assert from'node:assert/strict'
const base=new URL('../../',import.meta.url)
const caso=s=>new URL(s,base),local=s=>fileURLToPath(new URL(s,import.meta.url))
const salida=local((process.env.SERIE||'Actual')+'/')
mkdirSync(salida,{recursive:true})
const leer=r=>readFileSync(r,'utf8')
const archivo=(k,f)=>process.env[k]||fileURLToPath(caso('../../../PrototipoWeb/'+f+'.js'))
const fuentes={motor:archivo('MOTOR','motor'),ramal:archivo('RAMAL','ramal'),figuras:archivo('FIGURAS','figuras'),
 escena:archivo('ESCENA','escena'),geo:archivo('GEO','geo'),contactoMula:archivo('CONTACTO','contactoMula'),pisadas:archivo('PISADAS','pisadas')}
const rutas=Object.fromEntries(Object.entries(fuentes).map(([id,r])=>[caso('../../../PrototipoWeb/'+id+'.js').href,leer(r)]))
// Desactiva solo el desplazamiento del ojo para medirlo sin cambiar
// la respuesta de la cámara durante la mirada libre.
if(process.env.CERO){
 const id=caso('../../../PrototipoWeb/motor.js').href
 const linea='const ajuste=.15*this.apoyoMano'
 assert.equal(rutas[id].split(linea).length,2,'La versión del motor carece de este ajuste')
 rutas[id]=rutas[id].replace(linea,'const ajuste=0')
}
registerHooks({load(url,ctx,next){
 if(rutas[url])return{format:'module',shortCircuit:true,source:rutas[url]}
 return next(url,ctx)
}})
const {T,World,main,banco,persona,spawn}=await import(caso('../Apoyo/Ramal/banco.mjs'))
const {huellaSombra}=await import(caso('../../../PrototipoWeb/sombraContacto.js'))
const suave=!!process.env.SUAVE
const st=banco(suave),w=new World(spawn())
for(let j=0;j<2;j++){
 const v=persona(j?'vecina':'vecino')
 st.nodes['paso'+j]=v
 st.scene.add(v)
}
Object.assign(st.opt,{eye:false,cars:false,trees:true})
st.resize=()=>{}
st.shadows.mula=huellaSombra(st.nodes.mula,1.7,1.7*1.65)
function tick(dt,input){w.step(dt,input);st.pisadas.avanzar(w)}
function draw(dt,previa){st.draw(w,dt,false,previa)}
function applyLayers(){assert(w.configure(false,true))}
globalThis.window=globalThis
globalThis.game={w,main,stage:st,opt:st.opt,applyLayers,tick,draw}
applyLayers();draw(1/60,false)
const func=s=>new Function('return ('+s+'\n)')()
const maniobra=process.env.MANIOBRA||caso('Maniobra/ManiobraV2.js')
func(leer(maniobra))()
func(leer(caso('../../reproducir.js')))({kind:'ruta'})
const fuente=leer(caso('medir.js'))
const x=fuente.slice(fuente.indexOf(' const g=game'),fuente.indexOf(' function actor('))
const pix=x.replace('const W=1280/divisor,H=720/divisor,Z=c.near,marcas=new Set(fotos)','const W=1280,H=720,Z=c.near')
 .replace('const x0=max(0,','const x0=max(xmin,').replace('x1=min(W-1,','x1=min(xmax,')
 .replace('const y0=max(0,','const y0=max(ymin,').replace('y1=min(H-1,','y1=min(ymax,')
 .replace('function pieza(o,tipo){','function pieza(o,clase){let tipo=clase')
 .replace('const a=q[i+2],b=q[u+2],d=q[f+2]',
  'if((clase===1||clase===20)&&(o.geometry.attributes.hilo.getW(indices[j])%32===5)!==(clase===1))continue;const a=q[i+2],b=q[u+2],d=q[f+2]')
function muestrear(){
 const r=s.gestoRamal,k=r.bajo,n=r.mano.getWorldPosition(v),ad=flotante(n)
 const palmaPixel=ad.slice()
 const cabos=s.cord.filter(o=>o.visible)
 const pts=cabos.slice(0,2).map(o=>flotante(v.set(0,.5,0).applyMatrix4(o.matrixWorld)))
 const h=[ad,...pts]
 xmin=Math.max(0,Math.floor(Math.min(...h.map(a=>a[0]))-50));xmax=Math.min(W-1,Math.ceil(Math.max(...h.map(a=>a[0]))+50))
 ymin=Math.max(0,Math.floor(Math.min(...h.map(a=>a[1]))-50));ymax=Math.min(H-1,Math.ceil(Math.max(...h.map(a=>a[1]))+50))
 proy.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse)
 for(let j=ymin;j<=ymax;j++){z.fill(0,j*W+xmin,j*W+xmax+1);tag.fill(0,j*W+xmin,j*W+xmax+1)}
 function flotante(q){q.project(c);return[(q.x+1)*W/2,(1-q.y)*H/2]}
 const leer=()=>{
  let d=0,a=0,b=0
  for(let j=ymin;j<=ymax;j++)for(let i=j*W+xmin;i<=j*W+xmax;i++){
   if(tag[i]===1)d++
   if(tag[i]===2)a++
   if(tag[i]===3)b++
  }
  return [d,a,b]
 }
 pieza(k,1)
 const dedos=leer()
 for(let i=0;i<2&&i<cabos.length;i++)pieza(cabos[i],2+i)
 const raw=leer()
 e.traverseVisible(o=>{if(o.isMesh&&o.material.visible)pieza(o,o===k?20:4)})
 const persona=leer()
 const frente=o=>/Oreja|Testera|Morro|Mandíbula/.test(o.name)
 m.traverseVisible(o=>{if(o.isMesh&&o.material.visible&&frente(o))pieza(o,5)})
 const mascara=leer()
 m.traverseVisible(o=>{if(o.isMesh&&o.material.visible&&!frente(o))pieza(o,6)})
 const animal=leer()
 for(const p of [s.nodes.paso0,s.nodes.paso1])p.traverseVisible(o=>{if(o.isMesh&&o.material.visible)pieza(o,7)})
 return {palmaPixel,pts,solo:dedos[0],raw,persona,mascara,animal,final:leer()}
}
const raster=new Function('game',pix+'\nlet xmin,xmax,ymin,ymax;return ('+muestrear.toString()+')')(game)

const {height,cameraRay,dist,wall,lerp,main:linea}=await import(caso('../../../PrototipoWeb/geo.js'))
const cuerpo=fuente.slice(fuente.indexOf(' const g=game'),fuente.indexOf(' let n=0,ultimo'))
const contextual=new Function('game','const divisor=4,fotos=[];'+cuerpo+';return '+function cuadro(){
 proy.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse)
 z.fill(0);tag.fill(0)
 if(e.visible)actor(e,1)
 let rostro=0,figura=0
 for(let i=0;i<tag.length;i++)if(tag[i]){figura++;if(tag[i]===2)rostro++}
 if(m.visible)actor(m,3)
 let visible=0,solapa=0
 for(let i=0;i<tag.length;i++){
  if(tag[i]===2)solapa++
  if(tag[i]===1||tag[i]===2)visible++
 }
 for(let t=0;t<2;t++){
  const p=s.nodes['paso'+t]
  if(p.visible)p.traverseVisible(o=>{if(o.isMesh)pieza(o,6+t)})
 }
 const conteo=new Uint32Array(8)
 for(let i=0;i<tag.length;i++)conteo[tag[i]]++
 return {rostroAntes:rostro,cara:conteo[2],caraMula:solapa,cuerpo:conteo[1]+conteo[2],figura,
  mula:conteo[3]+conteo[4]+conteo[5],testera:conteo[4],viajero:conteo[6]+conteo[7]}
}.toString())(game)
const metrica=[],cam=[],old=w.camera.bind(w)
w.camera=(dt,first,gentle)=>{
 const v=old(dt,first,gentle),d=w.data
 if(dt>0){
  const lectura={i:Math.round(d.t*60),p:d.p,pk:linea.near(d.p).m,a:d.a,rumbo:d.yaw,m:d.m,ma:d.ma,q:v.position,z:v.z,pitch:v.pitch,yaw:v.yaw,arm:v.arm,side:w.side,
    actual:w.apoyoMano??0,pecho:w.retomaLateral??0,
    ray:cameraRay(d.p,height(d.p)+1.38,v.position,v.z,d.lab,w.fixed),pared:wall(v.position,2,d.lab,v.z)?.d??2,animal:dist(v.position,d.m),alto:v.z-height(v.position)}
  cam.push(lectura)
 }
 return v
}
const fin=1630
for(let n=0;n<=fin;n++){
 window.advance(2*n)
 if(n<1120||n>1330)continue
 const d=w.data,p=st.cam.position,cabeza=st.cabeza.getWorldPosition(new T.Vector3())
 const eye=height(d.p)+1.38
 const pk=linea.near(d.p).m
 const q=[p.x,-p.z],z=p.y
 const ray=cameraRay(d.p,eye,q,z,d.lab,w.fixed),luz=wall(q,2,d.lab,z)?.d??2
 let despeje=2
 for(let j=1;j<=65;j++)despeje=Math.min(despeje,wall(lerp(d.p,q,j/65),2,d.lab,eye+(z-eye)*j/65)?.d??2)
 const r=raster(),distancia=dist(q,d.m),cota=z-height(d.m),altura=z-height(q),portal=st.cam.position.distanceTo(cabeza)
 const figura=st.nodes.elvira.getObjectByName('Cabeza y tocado').getWorldPosition(new T.Vector3()).project(st.cam)
 const rostro=[(1+figura.x)*640,(1-figura.y)*360]
 metrica.push({n,t:n/30,pk,...contextual(),p:d.p,q,yaw:d.yaw,ray,luz,despeje,distancia,cota,altura,portal,rostro,...r})

}
assert.equal(metrica.length,211)
assert.equal(cam.length,3260)
const nombre=suave?'Suave':'Normal'
const firma=contenido=>createHash('sha256').update(contenido).digest('hex')
const firmas=Object.fromEntries(Object.entries(rutas).map(([url,contenido])=>[url.split('/').at(-1),firma(contenido)]))
firmas.continuidad=firma(leer(caso('../../../PrototipoWeb/continuidad.js')))
firmas.maniobra=firma(leer(maniobra))
firmas.reproducir=firma(leer(caso('../../reproducir.js')))
firmas.medidor=firma(leer(local('medir.mjs')))
firmas.raster=firma(fuente)
const registro={suave,ajusteDesactivado:!!process.env.CERO,firmas,metrica,cam}
writeFileSync(salida+nombre+'.json',JSON.stringify(registro,(k,v)=>typeof v==='number'?+v.toFixed(7):v)+'\n')
console.log(nombre,metrica.length,cam.length)
