import {miradaEscalera} from './parches.js'
import {aDistancia,reunirSuelo,nivelMovil} from './detalleVuelo.js'
import {horizonte,campo} from './horizonte.js'
import {pintar,relieve,paramentos} from './acabadoVilla.js'
import {tejido} from './superficieVilla.js'
import {ampliacion,usarPlanos} from './region.js'
import * as T from 'three'
import {photo,world} from './paisaje.js'
import {height,clamp,heights,extendida} from './geo.js'
import {direccion} from './territorio.js'
import ortofoto from './ortofoto.js'
export const norte=0
const hd=ortofoto.length===4
const planos=ortofoto.map(url=>{
 const t=new T.TextureLoader().load(url)
 t.colorSpace=T.SRGBColorSpace
 t.anisotropy=4
 return t
})
// Se calcula el gradiente de las coordenadas métricas antes de escoger
// cuadrante. La derivada de un salto de tesela arruinaría el nivel de mip.
const muestra=hd?`
 vec2 ux=dFdx(en)/754.,uy=dFdy(en)/754.;
 vec2 centro=mix(vec2(-375.),vec2(375.),step(vec2(0.),en));
 vec2 uvVilla=(en-centro)/754.+.5;
 vec3 b;
 if(en.y>=0.){
   if(en.x<0.)b=textureGrad(foto0,uvVilla,ux,uy).rgb;
   else b=textureGrad(foto1,uvVilla,ux,uy).rgb;
 }else{
   if(en.x<0.)b=textureGrad(foto2,uvVilla,ux,uy).rgb;
   else b=textureGrad(foto3,uvVilla,ux,uy).rgb;
 }`:'vec3 b=texture2D(foto0,mapa).rgb;'
const lista=t=>t.image?.complete?Promise.resolve():new Promise((resolve,reject)=>{
  let intentos=0
  function comprobar(){
   if(t.image?.complete&&t.image.naturalWidth)resolve()
   else if(++intentos>1000)reject(Error('No se pudo abrir la ortofoto local del IGN.'))
   else setTimeout(comprobar,25)
  }
  comprobar()
})
export const imagenes=()=>Promise.all([...planos,photo,campo].map(lista))
export const colores=['#c8c0ab','#309da9','#efa641','#62c683']
const fondo=0x172b2c
function huellas(carta){
 // La estadística sale del inventario, nunca de los píxeles de esta capa de consulta.
 const c=document.createElement('canvas'),n=4096
 c.width=c.height=n
 const a=c.getContext('2d',{alpha:false})
 a.fillStyle=colores[0];a.fillRect(0,0,n,n)
 a.setTransform(n/1500,0,0,-n/1500,n/2,n/2)
 for(let i=1;i<4;i++)for(const b of carta.bloques){
  if(b.estado!==i)continue
  a.beginPath()
  for(const r of b.anillos){
    a.moveTo(...r[0])
    for(const p of r)a.lineTo(...p)
    a.closePath()
  }
  a.fillStyle=a.strokeStyle=colores[i];a.lineWidth=.43;a.fill('evenodd');a.stroke()
 }
 const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace
 return tex
}
function cartografiar(carta){
 let estados
 const cache=new Map()
 return function material(uso,anterior){
  const key=uso+(anterior.aoMap?'ao':'')
  if(cache.has(key))return cache.get(key)
  const imagenPlana=uso==='foto',progreso=uso==='avance',suelo=uso==='suelo'||uso==='silente'
  const mat=imagenPlana?new T.MeshBasicMaterial():new T.MeshLambertMaterial({
    color:suelo?anterior.color:0xffffff,map:progreso?null:anterior.map,vertexColors:!progreso,aoMap:suelo?anterior.aoMap:null,
    side:progreso?T.DoubleSide:T.FrontSide
  })
  if(progreso&&!estados)estados=huellas(carta)
  const tejado=uso==='masa'&&usarPlanos?tejido('Teja'):null
  if(tejado){mat.bumpMap=tejado.relieve;mat.bumpScale=.057}
  mat.customProgramCacheKey=()=>key
  mat.onBeforeCompile=obj=>{
    planos.forEach((value,i)=>obj.uniforms['foto'+i]={value})
    obj.uniforms.casco={value:photo}
    obj.uniforms.campoFoto={value:campo}
    if(uso==='masa'||uso==='suelo')pintar(obj,uso==='suelo')
    if(progreso)obj.uniforms.progreso={value:estados}
    if(tejado){
      obj.uniforms.barroVilla={value:tejado.map}
      obj.vertexShader='attribute vec3 tejaUV;varying vec3 canalVilla;\n'+obj.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n canalVilla=tejaUV;')
      obj.fragmentShader='uniform sampler2D barroVilla;varying vec3 canalVilla;\n'+obj.fragmentShader.replace('#include <normal_fragment_maps>',`
       #ifdef USE_BUMPMAP
        normal=perturbNormalArb(-vViewPosition,normal,pasoVilla,faceDirection);
       #endif
      `)
    }
    obj.vertexShader='varying vec3 enVilla,normalRoca;\n'+obj.vertexShader.replace('#include <project_vertex>',`
     normalRoca=mat3(modelMatrix)*normal;
     enVilla=(modelMatrix*vec4(transformed,1.)).xyz;
     #include <project_vertex>`)
    obj.fragmentShader=`varying vec3 enVilla,normalRoca;
     uniform sampler2D campoFoto,carga,calle,foto0,foto1,foto2,foto3,casco,progreso;
     `+obj.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec2 en=vec2(enVilla.x,-enVilla.z);
      vec2 mapa=en/1500.+.5;
      float orilla=max(abs(en.x),abs(en.y));
      vec3 a=texture2D(casco,en/450.+.5).rgb;
      ${muestra}
      vec3 aire=mix(a,b,smoothstep(208.,224.8,orilla));
      ${uso==='suelo'?"aire=mix(aire,texture2D(campoFoto,en/5000.+.5).rgb,smoothstep(729.,747.5,orilla));":""}
      `+({
       foto:'diffuseColor.rgb=aire;',
       suelo:relieve,
       silente:`float gris=dot(aire,vec3(.27,.65,.08));
       diffuseColor.rgb=vec3(.042,.061,.061)+vec3(.23,.29,.28)*gris;`,
       masa:paramentos,
       avance:'diffuseColor.rgb=texture2D(progreso,mapa).rgb*.78;'
      }[uso]))
  }
  cache.set(key,mat)
  return mat
 }
}
function bordes(){
 const geo=new T.BufferGeometry(),pos=[],val=[]
 // Los bordes son la sección del recorte de 299 celdas, no una continuación del relieve.
 const r=747.5
 for(const [a,b] of [[[r,-r],[r,r]],[[r,r],[-r,r]],[[-r,r],[-r,-r]],[[-r,-r],[r,-r]]]){
  const coordenada=k=>a.map((v,i)=>v+(b[i]-v)*k/299)
  for(let i=0;i<299;i++){
   const p=coordenada(i),q=coordenada(i+1)
   for(const [v,alto]of [[p,true],[q,true],[q,false],[q,false],[p,false],[p,true]]){
    pos.push(v[0],alto?height(v):-125,-v[1])
    val.push(...(alto?[.095,.078,.051]:[.009,.02,.02]))
   }
  }
 }
 geo.setAttribute('position',new T.Float32BufferAttribute(pos,3))
 geo.setAttribute('color',new T.Float32BufferAttribute(val,3))
 return new T.Mesh(geo,new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true}))
}
function anillo(b){
 const puntos=[]
 for(const r of b.anillos)for(let i=0;i<r.length;i++){
   const p=r[i],q=r[(i+1)%r.length]
   for(const a of [p,q])puntos.push(a[0],(b.cima??ampliacion.get(b.id)?.cima??heights[b.id][1])+.3,-a[1])
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(puntos,3))
 const line=new T.LineSegments(g,new T.LineBasicMaterial({color:0xffe994,depthTest:false,transparent:true}))
 line.renderOrder=10
 return line
}
export function mirador(stage,visita,carta){
 const {scene,renderer,cam,flight,light}=stage,{e}=visita
 const cielo=scene.children.find(o=>o.material?.uniforms?.solar)
 const sol=scene.children.find(o=>o.isDirectionalLight),lado=bordes(),entorno=horizonte()
 const vuelo=new T.PerspectiveCamera(51,1,.28,7200)
 const plano=new T.OrthographicCamera(-1,1,1,-1,.4,7200)
 const frustum=new T.Frustum(),vp=new T.Matrix4(),rayo=new T.Raycaster()
 const material=cartografiar(carta)
 const casas=[],ocultos=[]
 const conjunto=reunirSuelo()
 const opciones=new URLSearchParams(location.search)
 const previo=opciones.has('detalle12'),agrupar=!opciones.has('teselasSueltas')
 let cacheSolar
 renderer.domElement.addEventListener('webglcontextrestored',()=>{cacheSolar=null})
 // Las sombras se calculan con la malla completa en cada parada. Para recorrer una
 // zona estática reutilizamos también su matriz de luz, independiente de la vista.
 function conservarSol(pie,movil){
   if(!sol.castShadow){cacheSolar=null;return false}
   const centro=sol.target.position,ext=sol.shadow.camera.right
   const llave=[pie,e.capa,e.arboles,e.coches,Math.round(e.hora*240)].join('/')
   if(movil&&sol.shadow.map&&cacheSolar&&llave===cacheSolar.llave&&
      centro.distanceTo(cacheSolar.centro)<cacheSolar.ext*.33&&Math.abs(ext/cacheSolar.ext-1)<.23)return true
   cacheSolar={centro:centro.clone(),ext,llave}
   return false
 }
 let camara=vuelo,seleccion,marco
 function actualizar(){
  const ratio=innerWidth/innerHeight
  const p=e.modo==='pie'?e.pie:e.centro
  camara=e.modo==='pie'?cam:e.vertical?plano:vuelo
  if(camara===cam){
   cam.aspect=ratio;cam.position.set(p[0],(e.apoyo?.id?e.apoyo.z:extendida?miradaEscalera(p,height):height(p))+1.65,-p[1])
   cam.rotation.set(e.inclinacion,-e.rumbo,0,'YXZ')
  }else if(camara===plano){
   const h=e.radio/2/Math.min(1,ratio)
   Object.assign(plano,{left:-h*ratio,right:h*ratio,top:h,bottom:-h})
   plano.position.copy(world(p,1600));plano.rotation.set(-Math.PI/2,-e.rumbo,0,'YXZ')
  }else{
   const [sx,sy]=direccion(e.rumbo),r=e.radio*Math.cos(e.picada)
   vuelo.aspect=ratio
   vuelo.position.copy(world(p)).add(new T.Vector3(-r*sx,e.radio*Math.sin(e.picada),r*sy))
   vuelo.position.y=Math.max(vuelo.position.y,height([vuelo.position.x,-vuelo.position.z])+5)
   vuelo.rotation.set(-Math.atan2(vuelo.position.y-height(p),r),-e.rumbo,0,'YXZ')
  }
  camara.updateProjectionMatrix();camara.updateMatrixWorld()
  vp.multiplyMatrices(camara.projectionMatrix,camara.matrixWorldInverse)
  frustum.setFromProjectionMatrix(vp)
  return camara
 }
 function proyectar(p,h=0){
  const a=world(p,h)
  if(!frustum.containsPoint(a))return null
  a.project(camara)
  return [(1+a.x)*innerWidth/2,(1-a.y)*innerHeight/2,a.z]
 }
 function mirar(x,y,edificio=false){
  rayo.setFromCamera({x:x*2/innerWidth-1,y:1-y*2/innerHeight},camara)
  const {origin:a,direction:v}=rayo.ray
  if(edificio&&e.capa!=='foto'){
   const hit=rayo.intersectObjects(casas,false)[0]
   if(hit)return [hit.point.x,-hit.point.z]
  }
  if(v.y>-.005)return null
  let t=(height(e.centro)-a.y)/v.y,p
  for(let i=0;i<10;i++){
    p=[a.x+t*v.x,-a.z-t*v.z]
    const b=(height(p)-a.y)/v.y
    if(Math.abs(b-t)<.03)break
    t=.38*t+.62*b
  }
  return p
 }
 function activar(){
  if(!stage.paisaje)return
  for(const m of scene.children)if(!stage.paisaje.has(m)&&!m.name.startsWith('Estudio_')){
   ocultos.push([m,m.visible]);m.visible=false
  }
 }
 function cerrar(){
  cacheSolar=null
  for(const [m,v]of ocultos)m.visible=v
  ocultos.length=0
 }
 function dibujar(movil=false){
   actualizar()
   const pie=e.modo==='pie',orto=e.capa==='foto',avance=e.capa==='avance'
   const p=pie?e.pie:e.centro,detalles=!orto&&!avance&&e.capa!=='base'
   flight(detalles&&e.coches,detalles&&e.arboles)
   const dosel=flight.vegetacion(detalles&&e.arboles,camara,movil,e.vertical&&!pie?e.radio:0)
   light(p,e.hora*60,e.capa!=='base'&&!orto,false,false,false,(!movil||(!previo&&!opciones.has('sinSolMovil')))&&!orto&&(pie||e.radio<800),camara.position,movil,e.vertical&&!pie?e.radio:0)
   const adaptar=movil&&!previo&&!orto&&e.capa==='modelo'
   if(adaptar)conjunto.comenzar()
   const nivel=movil&&!pie&&!orto?(e.radio>=215?3:e.radio>=90?2:e.radio>=54?1:0):0
   const tmp=[],ocultar=[],index=[],antes=scene.background,niebla=scene.fog.density
   const c=sol.shadow.camera
   const esfera=cielo.position.clone(),orden=cielo.renderOrder,tinte=scene.fog.color.clone()
   if(!pie){
     scene.background=new T.Color(fondo);scene.fog.density=orto?0:Math.min(.00076, .12/e.radio)
     // Mantener el horizonte atmosférico cuando el campo de visión
     // alcanza el límite del terreno. La cartografía sigue recortada.
     cielo.visible=!e.vertical&&e.capa==='modelo'&&e.panorama
     if(cielo.visible){
       cielo.position.copy(camara.position)
       cielo.renderOrder=-9999
       const horizonte=1.-T.MathUtils.smoothstep(e.picada,.42,.715)
       scene.fog.density=T.MathUtils.lerp(scene.fog.density,Math.min(.000965,.43/e.radio),horizonte)
       scene.fog.color.lerp(cielo.material.uniforms.base.value,horizonte*.93)
     }
     if(!orto&&!e.vertical&&(!e.panorama||avance))scene.add(lado)
     if(sol.castShadow){
      const ext=clamp(.72*e.radio,29,650)
      sol.position.sub(sol.target.position).normalize().multiplyScalar(110+2*ext).add(sol.target.position)
      Object.assign(c,{left:-ext,right:ext,bottom:-ext,top:ext,far:200+4*ext})
      c.updateProjectionMatrix()
     }
   }
   casas.length=0
   scene.traverseVisible(m=>{
    const f=m.userData.exterior?'suelo':m.userData.fija
    if(f==='pared')casas.push(m)
    const fuera=orto&&f!=='suelo'&&(m.isMesh||m.isLine)||avance&&(f==='firme'||m.isLine)
    if(fuera){ocultar.push(m);m.visible=false;return}
    if(movil&&(f==='suelo'||f==='pared')){
      const nivelActual=adaptar?nivelMovil(m,camara,(!pie&&e.vertical)?e.radio:0):nivel
      const orig=nivelActual?aDistancia(m,nivelActual):null
      if(orig){
        index.push([m,orig])
        if(pie)m.userData.indiceTemporal=true
        if(!m.geometry.index.count){ocultar.push(m);m.visible=false;return}
      }
    }
    const uso=f==='suelo'?(orto?'foto':avance?'silente':'suelo'):f==='pared'?(avance?'avance':m.userData.masa?'masa':null):null
    if(!uso)return
    tmp.push([m,m.material]);m.material=material(uso,m.material)
    if(adaptar&&agrupar&&f==='suelo'&&conjunto.añadir(m,frustum)){
       ocultar.push(m);m.visible=false
    }
   })
   if(adaptar&&agrupar)conjunto.adjuntar(scene)
   if(e.capa==='modelo'&&e.panorama)scene.add(entorno)
   if(seleccion!==e.seleccion?.b){
     seleccion=e.seleccion?.b
     if(marco){marco.geometry.dispose();marco.material.dispose()}
     marco=seleccion?anillo(seleccion):null
   }
   if(marco&&!pie)scene.add(marco)
   const solFijo=conservarSol(pie,movil)
   const antesSol=sol.shadow.autoUpdate
   if(solFijo)sol.shadow.autoUpdate=false
   try{
    renderer.render(scene,camara)
    const {triangles,calls}=renderer.info.render
    return {triangles,calls,dosel,sol:sol.castShadow,w:renderer.domElement.width,h:renderer.domElement.height}
   }finally{
    sol.shadow.autoUpdate=antesSol
    conjunto.quitar()
    for(const [m,i] of index){m.geometry.setIndex(i);if(pie)delete m.userData.indiceTemporal}
    for(const [m,a]of tmp)m.material=a
    for(const m of ocultar)m.visible=true
    scene.background=antes;scene.fog.density=niebla;cielo.visible=true
    cielo.position.copy(esfera);cielo.renderOrder=orden;scene.fog.color.copy(tinte)
    if(lado.parent)scene.remove(lado)
    if(entorno.parent)scene.remove(entorno)
    if(marco?.parent)scene.remove(marco)
    if(!pie){Object.assign(c,{left:-29,right:29,bottom:-29,top:29,far:200});c.updateProjectionMatrix()}
   }
 }
 return {dibujar,proyectar,mirar,actualizar,activar,cerrar,resolucion:hd?.25:1,get camara(){return camara}}
}
