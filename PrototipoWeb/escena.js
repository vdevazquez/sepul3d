import {encuadrar} from './retrato.js'
import {prepararActores} from './actuacion.js'
import {fundirCuerpo} from './hombro.js'
import {actualizarRamal} from './ramal.js'
import {pisadas,situar} from './pisadas.js'
import {enElAire} from './semillas.js'
import {maxGrupos} from './llegada.js'
import {materialesLigeros,paseUnico} from './ahorro.js'
import {huellaSombra,apoyar} from './sombraContacto.js'
import {visibilidad} from './visibilidad.js'
import {flight} from './vuelo.js'
import * as T from 'three'
import {landscape,world} from './paisaje.js'
import {persona,personaFila,rumboFila,mula,objeto,detalleFiguras,sueloVisual} from './figuras.js'
import {height,places,dist,main,lerp,clear,clamp,wall} from './geo.js'
import {C,angle,bearing,people,offset} from './motor.js'
const face={ines:Math.PI,puesto:Math.PI,corral:Math.PI,carro:0,lope:1.55,domingo:2.5,cuenta:2.9,martin:-1.55,yusuf:Math.PI,sol: -.5,sancha:Math.PI,grano:1.2,huellas:.6}
export const names={ines:'Inés',grano:'Trigo',huellas:'Huellas',mula:'Mula',corral:'Corral',lope:'Lope',domingo:'Domingo',martin:'Martín',sol:'Sol',sancha:'Sancha',yusuf:'Yúsuf',cuenta:'Cuenta',oveja1:'Oveja',oveja2:'Oveja',oveja3:'Oveja'}
const id=k=>document.getElementById(k)
export class Stage{
 constructor(opt){
  this.opt=opt
  const scene=this.scene=new T.Scene(),camera=this.cam=new T.PerspectiveCamera(C.fovVertical,innerWidth/innerHeight,.052,740)
  const renderer=this.renderer=new T.WebGLRenderer({canvas:id('view'),antialias:!new URLSearchParams(location.search).has('sinMSAA'),alpha:false,powerPreference:'high-performance'})
  this.filtro=visibilidad(renderer,scene,camera)
  this.light=landscape(scene,renderer);this.flight=flight(scene);this.paisaje=new Set(scene.children)
  this.ahorro=materialesLigeros(renderer,scene,camera);this.renderizar=paseUnico(renderer)
  this.room=new T.Scene()
  this.room.background=new T.Color(0x173031)
  const key=new T.DirectionalLight(0xffdaae,2.4);key.position.set(-2,3,-2)
  this.room.add(key,new T.HemisphereLight(0xc9dcef,0xd5a783,1.9))
  this.dioramas={}
  for(const k of ['molino','horno']){
   const o=this.dioramas[k]=objeto(k);this.room.add(o)
  }
  this.nodes={};this.shadows={};this.labels={};this.angles={}
  const add=(name,obj,size=1.1)=>{
   scene.add(obj);this.nodes[name]=obj
   obj.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true}})
   if(size){
    const sh=huellaSombra(obj,size,size*(name==='mula'?1.65:1.14))
    this.shadows[name]=sh;scene.add(sh)
   }
   if(names[name]){
    const label=document.createElement('span');label.textContent=names[name];label.hidden=true
    id('labels').appendChild(label);this.labels[name]=label
   }
  }
  for(const k of ['elvira',...people])add(k,persona(k))
  add('mula',mula(),1.7)
  this.cabeza=this.nodes.mula.getObjectByName('Testera y cabezada')
  this.centroCabeza=new T.Vector3()
  this.pisadas=pisadas(this.nodes)
  for(const k of ['carro','corral','cuenta','grano','huellas','puesto','oveja1','oveja2','oveja3'])add(k,objeto(k),['grano','huellas'].includes(k)?0:['carro','puesto','corral'].includes(k)?2.7:1)
  for(let i=0;i<7;i++)add('fila'+i,personaFila(i))
  for(let i=0;i<2;i++)add('paso'+i,persona(i?'vecina':'vecino'))
  for(let i=0;i<maxGrupos;i++)add('rastro'+i,objeto('grano'),0)
  this.caida=enElAire(scene)
  const rope=new T.Mesh(new T.CylinderGeometry(.012,.012,1,6),new T.MeshStandardMaterial({color:0x9a7849}))
  this.cord=Array.from({length:10},()=>{const m=rope.clone();scene.add(m);return m})
  this.marker=new T.Mesh(new T.RingGeometry(C.radioElvira-.018,C.radioElvira,32).rotateX(-Math.PI/2),new T.MeshBasicMaterial({color:0xff9b58,side:T.DoubleSide,depthTest:false,transparent:true}));scene.add(this.marker)
  this.resize()
 }
 resize(){
  this.renderer.setPixelRatio(1)
  const proporcion=this.opt.eco?Math.min(.6,this.opt.scale):this.opt.scale
  this.renderer.setSize(Math.round(innerWidth*proporcion),Math.round(innerHeight*proporcion),false)
  this.cam.aspect=innerWidth/innerHeight;this.cam.updateProjectionMatrix()
 }
 draw(w,dt,menu,cameraReady=false){
  const d=w.data,{s,p,m,t}=d,cam=this.cam,opt=this.opt,renderer=this.renderer
  if(s.escena!=='calle'){
   for(let [k,obj] of Object.entries(this.dioramas))obj.visible=k===s.escena
   cam.position.set(-1.35,2,-4.12);cam.lookAt(-Math.min(1.35,cam.aspect*.72),1.01,0)
   renderer.render(this.room,cam);return
  }
  const view=this.view=w.camera(cameraReady?0:dt,opt.eye,opt.gentle)
  cam.position.set(view.position[0],view.z,-view.position[1]);cam.rotation.set(-view.pitch,-view.yaw,0,'YXZ')
  cam.updateMatrixWorld()
  this.flight(d.lab&&opt.cars,d.lab&&opt.trees);this.flight.vegetacion(d.lab&&opt.trees,cam,opt.eco);this.light(p,opt.solar??s.minuto,d.lab,opt.debug,opt.traces,opt.ortho,opt.light&&!opt.eco)
  const seen=new Set(),rotulos=[],tagged=[],current=w.nearby()
  const body=(k,pt,yaw,v=0,count=0,held=false)=>{
   const o=this.nodes[k],range=dist(p,pt)
   if(!o||range>43&&k!=='elvira')return
   if(k==='elvira'&&view.shoulder)return
   const cerca=dist(view.position,pt)
   if(k!=='elvira'&&k!=='puesto'&&k!=='mula'&&cerca<.39)return
   if(!this.porte)detalleFiguras(o,dist(view.position,pt)<6)
   if(people.includes(k)&&range<3.6&&v<.04)yaw=bearing(pt,p)
   const prev=this.angles[k]??yaw
   if(people.includes(k))yaw=this.angles[k]=prev+clamp(angle(yaw-prev),-dt*4,dt*4)
   let ground=this.pisadas.vigente(w,k,pt,yaw,v,count)
   if(!ground){
    ground=situar(o,pt,yaw)
    o.userData.animate(t,v,count,held,ground,(k==="mula"||k==="corral"||k==="puesto"&&(!s.diaDesenlace||s.reparacionTardia))?s.sacos:undefined)
   }
   // Mirando desde arriba, la planta por sí sola puede ocultar un animal
   // visible. En pendiente protege también la cabeza después de animarla.
   if(k==='mula'&&cerca<1.28&&(view.z-sueloVisual(pt)<2.12||
     this.cabeza.getWorldPosition(this.centroCabeza).distanceToSquared(cam.position)<.74**2))return
   if(k==='elvira')this.sueloElvira=ground
   o.visible=true;seen.add(k)
   const sh=this.shadows[k]
   if(sh)apoyar(sh,o,ground)
   if(this.labels[k]&&!(k==="mula"&&dist(view.position,pt)<2.05)&&opt.names&&!menu&&range<15&&(k!=='mula'||!s.ramal)&&clear(p,pt,.08,d.lab)){
    const point=world(pt,(k==='huellas'||k==='grano')?.38:k.startsWith('oveja')?1.18:k==='cuenta'?1.6:2.04)
    const alto=point,medio=world(pt,
      k==='huellas'||k==='grano'?.06:k.startsWith('oveja')?.55:k==='cuenta'?.87:k==='corral'?.8:1.32)
    rotulos.push([k,range,alto,medio])
   }
  }
  body('elvira',p,d.a,w.speed,0,s.ramal)
  body('mula',m,d.ma,w.ms,w.state.carga,s.ramal)
  for(const k of w.state.activos){
   const ronda=k==='lope'&&w.vecinos.lope
   body(k,w.pos[k],ronda&&ronda.v>.04?ronda.a:(face[k]??0),ronda?ronda.v:0)
  }
  body('puesto',places.puesto,Math.PI,0,w.state.pan)
  body('carro',[56.8,-20.4],0,0,0,false)
  body('corral',places.corral,Math.PI,0,Object.values(s.sacos).filter(a=>a==='corral').length,s.intrusion||s.permiso||s.pacto||s.reparacionTardia)
  for(const k of ['huellas','cuenta'])body(k,places[k],face[k])
  if(d.hilo){
   for(const [i,pt] of d.trail.entries())body(w.indicio===i?'grano':'rastro'+i,pt,i*1.25)
  }else{
   body('grano',places.grano,face.grano)
   for(let i=0;i<24;i++){
   const k=i*.75
   if(d.entry>=0&&d.entry<k)continue
   const q=main.at(k)
   body('rastro'+i,[q[0],q[1]+Math.sin(i*1.94)*.21],i*1.25)
   }
  }
  for(let i=0;i<3;i++){
   const k='oveja'+(i+1),done=s.ovejas.includes(k)
   body(k,done?[19-i*.8,1+i*.7]:places[k],i*2.35+Math.sin(t*.6+i)*.22)
  }
  for(let i=0;i<w.state.cola;i++){
   const id='fila'+i,pt=w.pos[id],siguiente=w.pos[i?'fila'+(i-1):'ines']
   body(id,pt,rumboFila(i,pt,siguiente||places.ines))
  }
  for(const [i,n] of w.vecinos.gente.entries())if(n)body('paso'+i,n.p,n.a,n.v)
  if(!w.state.abierto)this.labels.ines.textContent='Puesto de Inés'
  else this.labels.ines.textContent='Inés'
  for(const [k,o] of Object.entries(this.nodes))if(!seen.has(k)){o.visible=false;if(this.shadows[k])this.shadows[k].visible=false}
  this.caida(d,this.nodes.mula)
  for(const l of Object.values(this.labels))l.hidden=true
  this.marker.visible=opt.debug;this.marker.position.copy(world(p,.03))
  actualizarRamal(this,w,sueloVisual)
  const restaurar=prepararActores(this,w,this.actuacion)
  try{
  if(this.porte){
   this.porte.actualizar(this.pasoPorte)
   for(const k of seen){
    const o=this.nodes[k]
    detalleFiguras(o,Math.hypot(o.position.x-cam.position.x,o.position.z-cam.position.z)<6)
   }
  }
  const restaurarLente=encuadrar(this,menu)
  const restaurarVista=fundirCuerpo(this.nodes.elvira,this.porte?1:view.presencia)
  try{
    // Al dejar una conversación, los nombres se proyectan con la misma
    // lente que está volviendo al hombro. La cadena no cambia en el mapa.
    for(const [k,range,alto,medio] of rotulos){
      const punto=alto.clone().project(cam)
      if(punto.z<1&&punto.z>0&&Math.abs(punto.x)<.92&&Math.abs(punto.y)<.86)
       tagged.push([k,(punto.x+1)*innerWidth/2,(1-punto.y)*innerHeight/2,range,alto,medio])
    }
    this.ahorro(opt.eco)
    this.renderizar(this.scene,this.cam,opt.eco)
  }finally{this.ahorro(false);restaurarVista();restaurarLente()}
  }finally{restaurar()}
  // Reserva las zonas de brújula, topónimo y mensajes antes de componer los rótulos.
  const right=innerWidth*.967,top=innerHeight*(innerHeight<=550?.02:.04)
  const size=innerHeight<=550?88:clamp(innerWidth*.12,106,174)
  let used=[]
  for(const [k,ancla,y,range,alto,medio] of tagged.sort((a,b)=>a[3]-b[3])){
   // Mantener el rombo sobre el indicio, sin tapar los granos que caen
   // junto a él. La histéresis evita cambios de lado al girar despacio.
   let x=ancla
   const l=this.labels[k]
   if(k==='grano'){
    if(d.hilo){
     let lado=this.ladoTrigo??(x<innerWidth*.5?-1:1)
     if(x<innerWidth*.42)lado=-1
     if(x>innerWidth*.58)lado=1
     const ancho=clamp(innerWidth*.065,54,78)
     if(x+lado*ancho<39||x+lado*ancho>innerWidth-39)lado*=-1
     this.ladoTrigo=lado;x+=ancho*lado
    }
    l.style.setProperty('--ancla',(ancla-x)+'px')
    l.style.setProperty('--desde',Math.min(ancla-x,0)+'px')
    l.style.setProperty('--linea',Math.abs(ancla-x)+'px')
   }
   if(x>right-size-48&&y<top+size+32||x<Math.min(innerWidth*.56,447)&&y<top+93||y>innerHeight*.84||y<28)continue
   if(used.some(([u,v])=>Math.abs(x-u)<86&&Math.abs(y-v)<32)||used.length>=5||!w.active.includes(k))continue
   if(!this.filtro.linea(alto)||!this.filtro.linea(medio))continue
   used.push([x,y]);l.hidden=false;l.style.left=x+'px';l.style.top=y+'px'
   l.style.opacity=String(clamp((15-range)/4,.25,1));l.style.color=current[0]===k?'#ffda80':'#fff4dd'
  }
 }
}
