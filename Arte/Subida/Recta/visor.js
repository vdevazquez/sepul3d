// Se empaqueta en montar.mjs con los datos del taller y la matriz de control.
// La rasante original se conserva. Los recortes solo afectan a vértices de esta escena.
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {decompress} from 'fzstd'
import {transponer} from './columnas.js'
import {landscape} from './paisaje.js'
import {flight} from './vuelo.js'
import {edificiosListos,totalModelos} from './modelos.js'
import {detail} from './materiales.js'
import {persona,detalleFiguras} from './figuras.js'
import {situar} from './pisadas.js'
import {height}from'./geo.js'
const inicio=performance.now(),opt=new URLSearchParams(location.search),ensayo=opt.has('qa')
const id=k=>document.getElementById(k)
const sat=v=>Math.min(1,Math.max(0,v))
const fijo=(x,n=1)=>x.toFixed(n).replace('.',',')
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=eje
const xy=(s,e)=>o.map((q,i)=>q+(s-L)*u[i]+e*v[i])
const se=p=>[L+(p[0]-o[0])*u[0]+(p[1]-o[1])*u[1],(p[0]-o[0])*v[0]+(p[1]-o[1])*v[1]]
const alMundo=([x,y,z])=>new T.Vector3(x,z,-y)
const visor=id('visor'),plano=id('plano'),canvas=id('view'),seleccion=id('elegir')
const cam=new T.PerspectiveCamera(56,16/9,.052,740)
const renderer=new T.WebGLRenderer({canvas,antialias:!opt.has('sinMSAA'),alpha:false,powerPreference:'high-performance'})
const escena=new T.Scene(),luz=landscape(escena,renderer),vuelo=flight(escena)
const gl=renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
const planas=taller.vistas.concat({id:'C106',origen:c106.xyz,mira:c106.xyz.map((x,j)=>x+c106.frente[j]),focal:c106.focal_mm})
const base=modulos[10]
const min=88.61,max=90.72,vel=.76
const S={n:10,vista:'R01',pretil:true,muro:true,pico:true,arboles:true,sombras:true,dir:1,s:(min+max)/2}
const origen={...S}
const objetos={}
const datos={gl:info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),Three:T.REVISION,msaa:gl.getContextAttributes().antialias,
 modelos:totalModelos,pruebas:{},comprobacion:{},ajustes:[],medida:null}
const loader=new GLTFLoader()
const decodificar=texto=>Uint8Array.fromBase64?Uint8Array.fromBase64(texto):Uint8Array.from(atob(texto),x=>x.charCodeAt(0))
const suma=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('')
async function cargar(clave){
 const bin=transponer(decompress(decodificar(especiales[clave])),true).buffer
 const q=taller.alternativas[clave]
 const model=(await loader.parseAsync(bin,'')).scene
 if(opt.has('verificar')&&crypto.subtle){
   const digest=await suma(bin)
   if(digest!==q.sha)throw Error('Control de procedencia incorrecto en '+clave)
   datos.comprobacion[clave]=digest
 }
 const [map,bumpMap]=detail('Piedra')
 let caras=0
 model.traverse(m=>{
  if(!m.isMesh)return
  m.castShadow=true;m.receiveShadow=true
  caras+=m.geometry.index.count/3
  const material=m.material
  if(m.geometry.attributes.uv){
   material.map=map;material.bumpMap=bumpMap
   material.bumpScale=clave.startsWith('n')?.011:.014
   material.roughness=.92
  }
  material.color.multiplyScalar(clave.startsWith('n')?.77:.86)
 })
 if(caras!==q.triangulos)throw Error('Cambió el recuento de caras de '+clave)
 model.name='Recta · '+clave
 escena.add(model);objetos[clave]=model
}
function parche(g,geometrias,label,rejilla){
 const p=g.attributes.position
 const extras=rejilla?new Map(nodos.map(([i,j,x,y,z0,z1])=>[611*i+j,[x,y,z0,z1]])):null
 let lista=[],jardin=0
 let dzmin=0,dzmax=0
 const [l,h]=taller.extremos_t,[e0,e1]=taller.extremos_e
 for(let i=0;i<p.count;i++){
   const x=p.getX(i),y=-p.getZ(i)
   if(x< -68||x> -49||y<31||y>64)continue
   const z=p.getY(i),[s,e]=se([x,y]),t=s-taller.k*e
   const dt=Math.min(t-l-.015,h-t),de=Math.min(e-e0+.235,e1-e+.235)
   const peso=Math.min(sat(dt/.415),sat(de/.32))
   const a=sat((t-base.s_inferior+.5*base.huella)/(base.huella*10))
   const apoyo=base.z_inferior+a*(base.z_superior-base.z_inferior)-.285
   let nueva=z+peso*Math.min(0,apoyo-z)
   const retorno=extras?.get(i)
   if(retorno){
     const [a,b,c,d]=retorno
     if(Math.abs(x-a)+Math.abs(y-b)>.00001||Math.abs(c-z)>.0002||nueva!==z)throw Error('No coincide la banda de jardín en el nodo '+i)
     jardin++;nueva=d
   }
   if(Math.fround(nueva)!==z){
     lista.push({i,z,nueva,jardin:!!retorno})
     dzmin=Math.min(dzmin,nueva-z);dzmax=Math.max(dzmax,nueva-z)
   }
 }
 if(!lista.length)return null
 if(rejilla&&jardin!==nodos.length)throw Error('Faltan retornos de la banda de jardín')
 datos.ajustes.push({label,vertices:p.count,afectados:lista.length,jardin,dzmin,dzmax})
 // Los bloques del suelo comparten posiciones y normales. Acumular exclusivamente las caras del entorno.
 const dominios=new Set(lista.map(q=>q.i)),intactas=g.attributes.normal
 const vecinos=new Set(dominios),caras=[]
 for(const m of geometrias){
   const I=m.index.array
   for(let j=0;j<I.length;j+=3){
     const a=I[j],b=I[j+1],c=I[j+2]
     if(dominios.has(a)||dominios.has(b)||dominios.has(c)){
       vecinos.add(a);vecinos.add(b);vecinos.add(c)
     }
   }
 }
 for(const m of geometrias){
   const I=m.index.array
   let afecta=false
   for(let j=0;j<I.length;j+=3){
     const a=I[j],b=I[j+1],c=I[j+2]
     if(vecinos.has(a)||vecinos.has(b)||vecinos.has(c)){caras.push([a,b,c]);afecta=true}
   }
   if(afecta&&m.boundingBox&&m.boundingSphere){
     m.boundingBox.expandByScalar(Math.max(-dzmin,dzmax))
     m.boundingBox.getBoundingSphere(m.boundingSphere)
   }
 }
 const norma=new T.Vector3(),a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3()
 const inc=new Map([...vecinos].map(i=>[i,{n:new T.Vector3(),n0:new T.Vector3().fromBufferAttribute(intactas,i)}]))
 let previo
 return (gradas,muro)=>{
   const key=Number(gradas)+2*Number(muro&&jardin>0)
   if(previo===key)return
   previo=key
   for(const q of lista)p.setY(q.i,(q.jardin?muro:gradas)?q.nueva:q.z)
   for(const {n}of inc.values())n.set(0,0,0)
   for(const f of caras){
     a.fromBufferAttribute(p,f[0]);b.fromBufferAttribute(p,f[1]);c.fromBufferAttribute(p,f[2])
     norma.crossVectors(b.sub(a),c.sub(a))
     for(const i of f)inc.get(i)?.n.add(norma)
   }
   for(const [i,t]of inc){
     const q=key?t.n.normalize():t.n0
     intactas.setXYZ(i,q.x,q.y,q.z)
   }
   intactas.needsUpdate=true;p.needsUpdate=true
 }
}
function cortarCanto(){
 // Interrumpir las diagonales que unían las dos cotas a través de la fábrica.
 const clave=(a,b,c)=>[a,b,c].sort((a,b)=>a-b).join(',')
 const pendientes=new Set(canto.sustituye.map(f=>clave(...f)))
 const encuentros=new Set(canto.sustituye.flat())
 const cambios=[]
 let material
 escena.traverse(m=>{
   if(!m.isMesh||m.userData.fija!=='suelo'||m.geometry.attributes.position.count!==611*611)return
   const g=m.geometry,old=g.index,ids=old.array
   const descartes=[]
   for(let j=0;j<ids.length;j+=3){
     const x=ids[j]
     if(encuentros.has(x)&&pendientes.has(clave(x,ids[j+1],ids[j+2]))){
       descartes.push(j)
       pendientes.delete(clave(x,ids[j+1],ids[j+2]))
     }
   }
   if(!descartes.length)return
   const nuevos=[]
   let q=0
   for(let j=0;j<ids.length;j+=3){
     if(descartes[q]===j){q++;continue}
     nuevos.push(ids[j],ids[j+1],ids[j+2])
   }
   cambios.push({g,old,nuevo:new T.Uint32BufferAttribute(nuevos,1)})
   material=m.material
 })
 if(pendientes.size)throw Error('Faltan '+pendientes.size+' caras del borde de la terraza')
 const p=[],uv=[],uv1=[],uv2=[],colors=[]
 for(const [x,y,z]of canto.vertices){
   p.push(x,z,-y)
   uv.push(x/1.82,y/1.82);uv1.push(x/450+.5,y/450+.5);uv2.push(x/305+.5,y/305+.5)
   const f=.91+.047*Math.sin(x*1.72+Math.cos(y*.68))+.026*Math.cos(y*2.7+x)
   colors.push(f,f,f)
 }
 const geo=new T.BufferGeometry()
 for(const [k,q,n]of [['position',p,3],['uv',uv,2],['uv1',uv1,2],['uv2',uv2,2],['color',colors,3]])geo.setAttribute(k,new T.Float32BufferAttribute(q,n))
 geo.setIndex(canto.triangulos.flat());geo.computeVertexNormals()
 const junta=new T.Mesh(geo,material)
 junta.receiveShadow=true;junta.name='Terreno · contacto con el paño en estudio';escena.add(junta)
 datos.canto={antes:canto.sustituye.length,despues:canto.triangulos.length,bloques:cambios.length}
 let prev
 return activo=>{
   if(activo===prev)return
   prev=activo
   junta.visible=activo
   for(const {g,old,nuevo}of cambios)g.setIndex(activo?nuevo:old)
 }
}


function reservar(){
 const a=new Map()
 escena.traverse(m=>{
   if(!m.isMesh||!(m.userData.fija==='suelo'||m.name==='Firme_ES01'))return
   const g=m.geometry,p=g.attributes.position
   if(!a.has(p))a.set(p,{g,geometrias:new Set(),label:m.name||(p.count===611*611?'Rejilla':'Exterior')})
   a.get(p).geometrias.add(g)
 })
 const zonas=[]
 for(const {g,geometrias,label}of a.values()){
   const q=parche(g,geometrias,label,label==='Rejilla')
   if(q)zonas.push(q)
 }
 if(!datos.ajustes.some(x=>x.jardin===nodos.length))throw Error('No se pudo identificar la cuadrícula')
 const ajustarCanto=cortarCanto()
 return (gradas,muro)=>{zonas.forEach(f=>f(gradas,muro));ajustarCanto(muro)}
}
let ajuste
let elvira
const cerca=()=>S.vista==='P1'||S.vista==='P2'
const tiempo=()=>2+(S.dir===1?S.s-min:max-S.s)/vel
function pose(){
 elvira.visible=cerca()
 if(!elvira.visible)return
 const m=modulos[S.n]
 const yaw=Math.atan2(u[0],u[1])+(S.dir===1?0:Math.PI),t=S.s
 const actual=situar(elvira,xy(t,0),yaw)
 const suelo=(x,z)=>superficie(m,t+S.dir*(m.k*x-z))-elvira.position.y
 elvira.userData.lecturaRecta=m?((r,q)=>compas(m,r,S.dir,q,t)):null
 elvira.userData.animate(tiempo(),vel,0,false,m?suelo:actual)
 elvira.updateMatrixWorld(true)
}
const resetCam=()=>{cam.up.set(0,1,0);cam.clearViewOffset();cam.zoom=1}
const angulo=(alto,f)=>2*Math.atan(alto/(2*f))*180/Math.PI
function encuadrar(){
 resetCam()
 const foto=taller.opticas[S.vista],vista=planas.find(x=>x.id===S.vista)
 cam.aspect=16/9
 if(foto){
   const [w,h]=foto.tamano,[cx,cy]=foto.centro,[X,Y,Z]=foto.rotacion_blender
   cam.aspect=w/h;cam.fov=angulo(h,foto.f_px)
   cam.position.copy(alMundo(foto.posicion))
   cam.quaternion.setFromRotationMatrix(new T.Matrix4().set(...X,0,...Z,0,...Y.map(n=>-n),0,0,0,0,1))
   cam.updateProjectionMatrix()
   cam.projectionMatrix.elements[8]=1-(2*cx+1)/w
   cam.projectionMatrix.elements[9]=(2*cy+1)/h-1
   cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
   cam.updateMatrixWorld()
   const dif=foto.prueba_xyz.map((xyz,i)=>{
     const p=alMundo(xyz).project(cam)
     const [x,y]=foto.prueba_pinhole[i]
     return Math.hypot((p.x+1)*w*.5-.5-x,(1-p.y)*h*.5-.5-y)
   })
   const error=Math.max(...dif)
   datos.pruebas[S.vista]=error
   if(error>.01)throw Error('No coincide la proyección '+S.vista+' ('+error+')')
 }else{
   if(vista){
     cam.fov=angulo(36/cam.aspect,vista.focal)
     cam.position.copy(alMundo(vista.origen));cam.lookAt(alMundo(vista.mira))
   }else if(cerca()){
     const t=S.s,z=base.z_inferior+(t-base.s_inferior+.5*base.huella)*base.contrahuella/base.huella
     const perfil=S.vista==='P1',frente=perfil?xy(t+.13,2.24):xy(t-2.85*S.dir,.2)
     const ojo=perfil?z+.98:Math.max(height(frente)+.66,z+(S.dir===1?1.18:2.48))
     cam.fov=perfil?49:52
     cam.position.copy(alMundo([...frente,ojo]))
     cam.lookAt(alMundo([...xy(t,0),z+(perfil?.72:.69)]))
   }else throw Error('Cámara ausente')
   cam.updateProjectionMatrix();cam.updateMatrixWorld()
 }
}
const pista=()=>{
 switch(S.vista){
  case 'R01':return 'Altura de 1,65 m en el eje. Comparación frontal de las tres soluciones.'
  case 'C106':return 'El lienzo bajo las copas ya pertenece a la base.'
  case 'R02':return 'Cámara de inspección a 1,62 m sobre el suelo de referencia.'
  case 'R03':return 'Vista de la cara interior del muro desde el atrio.'
  case 'R04':return 'Cámara técnica a 4,25 m del suelo de referencia.'
  case 'K30':case 'K04':return 'Punto de vista estimado. La cámara conserva la focal y omite la distorsión radial.'
  case 'P1':case 'P2':return S.dir===1?'Paso longitudinal de subida. Apoyo central sin giros ni carga.':'Paso longitudinal de bajada. Apoyo central sin giros ni carga.'
 }
}
let ultimo=10,rodando=false,marca=0,accion=0
const controles=['pretil','muro','pico','arboles','sombras']
const botones=[...document.querySelectorAll('[data-n]')]
function ficha(){
 const v=modulos[S.n]
 if(v)ultimo=S.n
 for(const el of botones)el.setAttribute('aria-pressed',String(+el.dataset.n===S.n))
 if(seleccion.value!==S.vista)seleccion.value=S.vista
 id('vistaNota').textContent=pista()
 id('huella').textContent=v?fijo(v.huella*100)+' cm':'—'
 id('tabica').textContent=v?fijo(v.contrahuella*100)+' cm':'—'
 id('resumen').textContent=S.n===9?'Nueve líneas oscuras se distinguen en la vista lejana. Falta resolver el borde superior.':S.n===10?'El borde claro superior puede constituir otra grada. Es la hipótesis con menor error de proyección directa en las dos vistas.':S.n===11?'Prueba del margen de lectura. El canto inferior ya se curva en la foto y puede pertenecer al tramo de abajo.':'Superficie continua de referencia, sin gradas dibujadas ni muros experimentales.'
 id('tituloVista').textContent=seleccion.selectedOptions[0].text+'   ·   '+(v?S.n+' en estudio':'Base')
 for(const k of controles){
    id(k).disabled=(['pretil','muro','pico'].includes(k)&&!v)||(k==='pico'&&!S.muro)
    id(k).checked=!!S[k]&&!id(k).disabled
 }
 id('paso').value=Math.round(sat((S.s-min)/(max-min))*1000)
 id('altura').textContent='Eje '+fijo(S.s,2)+' m'
 id('impulso').textContent=rodando?'Pausa':cerca()?'Caminar':'Ver pasos'
 id('cambiar').textContent=S.dir===1?'Bajar':'Subir'
}
function resolver(){
 const v=S.n>0,muro=v&&S.muro
 ajuste(v,muro)
 for(const [k,q]of Object.entries(objetos)){
   q.visible=k==='terraza'?muro:k==='remate'?muro&&S.pico:k==='lateral'?v&&S.pretil:(+k.slice(1)===S.n)
 }
 vuelo(false,S.arboles)
 luz(xy(89,0),9*60,true,false,false,false,S.sombras)
}
const recuadro=()=>{
 const [w,h]=[plano.clientWidth,plano.clientHeight],ancho=Math.max(1,Math.floor(Math.min(w,h*cam.aspect)))
 const ratio=Math.min(1.5,devicePixelRatio||1)
 const W=ensayo&&opt.has('ancho')?Math.max(240,Math.min(1600,Math.floor(+opt.get('ancho')*Math.min(1,cam.aspect*9/16)))):Math.min(Math.round(ancho*ratio),cam.aspect<1?960:1728)
 const H=Math.round(W/cam.aspect)
 const exterior=Math.max(1,Math.round(ancho/cam.aspect))
 if(canvas.width!==W||canvas.height!==H)renderer.setSize(W,H,false)
 canvas.style.width=ancho+'px';canvas.style.height=exterior+'px'
}
function dibujar(grabar=false){
 const t=performance.now()
 ficha();resolver();pose();encuadrar();recuadro()
 renderer.render(escena,cam)
 if(!grabar)return
 gl.finish()
 const ms=performance.now()-t
 const pos=q=>[q.x,-q.z,q.y],lados=Object.keys(objetos).filter(k=>objetos[k].visible)
 const huellas=[]
 if(elvira.visible)for(const pie of elvira.userData.apoyos){
    const p=pie.getWorldPosition(new T.Vector3())
    huellas.push({pos:pos(p),vuelo:pie.userData.vuelo})
 }
 return {estado:{...S},ms,px:[canvas.width,canvas.height],vista:[...pos(cam.position),...cam.quaternion.toArray(),cam.fov],activos:lados,huellas,
 cara:renderer.info.render.triangles,llamadas:renderer.info.render.calls,buffers:renderer.info.memory.geometries,texturas:renderer.info.memory.textures,
 errorGL:gl.getError(),png:canvas.toDataURL('image/png')}
}
function ciclo(ahora){
 accion=0
 if(rodando&&marca){
   S.s+=Math.min(.075,Math.max(0,(ahora-marca)*.001))*S.dir*vel
   if(S.s>=max||S.s<=min){S.s=Math.min(max,Math.max(min,S.s));rodando=false}
 }
 marca=ahora
 dibujar()
 if(rodando&&!accion)accion=requestAnimationFrame(ciclo)
}
function actualizar(){
 if(!accion)accion=requestAnimationFrame(ciclo)
}
function pausa(){rodando=false;marca=0}
function cambiar(q){pausa();Object.assign(S,q);if(S.n)ultimo=S.n;S.s=Math.min(max,Math.max(min,S.s));actualizar()}
function siguiente(){
 if(rodando){pausa();actualizar();return}
 if(!cerca())S.vista='P1'
 if(S.dir>0?S.s>max-.001:S.s<min+.001)S.s=S.dir>0?min:max
 if(!elvira.visible)S.s=S.dir>0?min:max
 marca=0;rodando=true;actualizar()
}
function prepararEventos(){
 for(const el of botones)el.onclick=()=>cambiar({n:+el.dataset.n})
 for(const k of controles)id(k).onchange=e=>cambiar({[k]:e.target.checked})
 seleccion.onchange=()=>cambiar({vista:seleccion.value})
 id('impulso').onclick=siguiente
 id('cambiar').onclick=()=>cambiar({dir:-S.dir,vista:cerca()?S.vista:'P1'})
 id('paso').oninput=e=>cambiar({s:min+(+e.target.value/1000)*(max-min),vista:cerca()?S.vista:'P1'})
 id('reset').onclick=()=>cambiar(origen)
 id('ayuda').onclick=()=>{pausa();actualizar();id('guia').showModal()}
 id('grande').hidden=!document.fullscreenEnabled
 id('grande').onclick=async()=>{if(document.fullscreenElement)await document.exitFullscreen();else await visor.requestFullscreen()}
 document.addEventListener('keydown',e=>{
   if(e.altKey||e.ctrlKey||e.metaKey||id('guia').open)return
   if(e.target.tagName==='SELECT'&&(e.code.startsWith('Arrow')||e.code==='Space'))return
   if(e.code==='Space'&&e.target.tagName==='BUTTON'&&e.target.matches(':focus-visible'))return
   const n={Digit1:9,Digit2:10,Digit3:11,KeyB:S.n?0:ultimo}[e.code]
   if(n!==undefined)cambiar({n})
   else if(e.code==='Space')siguiente()
   else if(e.code==='ArrowRight'||e.code==='ArrowLeft')cambiar({s:S.s+(e.code==='ArrowRight'?1:-1)*.025,vista:cerca()?S.vista:'P1'})
   else return
   e.preventDefault()
 })
 window.addEventListener('resize',actualizar)
 document.addEventListener('fullscreenchange',actualizar)
 canvas.addEventListener('webglcontextlost',()=>fallo('Se interrumpió WebGL. Vuelve a abrir el archivo.'))
 document.addEventListener('visibilitychange',()=>{if(document.hidden){pausa();actualizar()}})
}
async function abrir(){
 const varios=Object.keys(especiales).map(cargar)
 const vistas=await Promise.all(edificiosListos)
 if(vistas.length!==totalModelos||vistas.some(x=>x!==null))throw Error('No terminaron de cargar todos los edificios')
 await Promise.all(varios)
 ajuste=reservar()
 elvira=persona('elvira');detalleFiguras(elvira,true)
 elvira.traverse(m=>{if(m.isMesh)m.castShadow=m.receiveShadow=true})
 escena.add(elvira)
 dibujar()
 if(ensayo)gl.finish()
 prepararEventos()
 id('tapa').hidden=true
 datos.inicio_ms=performance.now()-inicio
 if(ensayo)window.cuaderno={datos,estado:()=>({...S,rodando}),captura:q=>{
   pausa();Object.assign(S,q)
   return dibujar(true)
 }}
}
abrir().catch(fallo)

