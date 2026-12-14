/**
 * Mide en WebGL los cambios de color causados por objetos del rastro.
 * Se presenta siempre el cuadro íntegro. Las dos pasadas de control ocultan
 * selectivamente la lluvia o los granos asentados, sin avanzar la simulación.
 */
({modo,caso})=>{
 const g=game,s=g.stage,w=g.w,d=w.data,dt=1/60,r=s.renderer,gl=r.getContext()
 const W=gl.drawingBufferWidth,H=gl.drawingBufferHeight
 const plano=()=>new Uint8Array(W*H*4),con=plano(),sin=plano()
 const leer=p=>gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,p)
 const lluvia=s.scene.getObjectByName('Trigo que cae del remiendo'),mula=s.nodes.mula
 const cuerpo=mula.getObjectByName('Lomo, cinchas, aparejo y esquila')
 const real=s.renderizar.bind(s),filtro=s.filtro.linea.bind(s.filtro)
 const limitar=(q,a,b)=>Math.min(b,Math.max(a,q))
 const etiquetas=()=>Object.fromEntries(Object.entries(s.labels).filter(([k,x])=>!x.hidden).map(([k,x])=>{
  const a=x.getBoundingClientRect()
  return [k,[a.x,a.y,a.right,a.bottom]]
 }))
 let i=0,dibujar=false
 s.renderizar=(...args)=>{if(dibujar)real(...args)}
 s.filtro.linea=(...args)=>dibujar&&filtro(...args)
 const proyectar=(v,cam)=>{v.project(cam);return[(v.x+1)*W*.5,(1-v.y)*H*.5,v.z]}
 function resto(etiquetas){
  const z={total:0,tenues:0,visibles:0,claros:0,maximo:0,rotulo:0,otras:0,suma:0,caja:[W,H,-1,-1]}
  const dentro=(x,y,[iz,ar,de,ab])=>x>=iz&&x<=de&&y>=ar&&y<=ab
  const list=Object.values(etiquetas)
  for(let j=0;j<con.length;j+=4){
   const valor=Math.max(Math.abs(con[j]-sin[j]),Math.abs(con[j+1]-sin[j+1]),Math.abs(con[j+2]-sin[j+2]))
   if(valor===0)continue
   z.total++;z.maximo=Math.max(valor,z.maximo)
   if(valor<4)continue
   z.tenues++
   if(valor<12)continue
   z.visibles++;z.suma+=valor
   if(valor>=32)z.claros++
   const x=(j>>2)%W,y=H-1-((j>>2)-x)/W
   z.caja[0]=Math.min(z.caja[0],x);z.caja[1]=Math.min(z.caja[1],y)
   z.caja[2]=Math.max(z.caja[2],x);z.caja[3]=Math.max(z.caja[3],y)
   if(etiquetas.grano&&dentro(x,y,etiquetas.grano))z.rotulo++
   if(list.some(a=>dentro(x,y,a)))z.otras++
  }
  if(!z.visibles)z.caja=null
  return z
 }
 function medir(cam,objetos,etiquetas){
  if(!objetos.length)return
  for(const o of objetos)o.visible=false
  real(s.scene,cam,false);leer(sin)
  for(const o of objetos)o.visible=true
  return resto(etiquetas)
 }
 const avanzar=tics=>{
  for(;i<tics;i++){
   if(caso==='ramal'&&(i===480||i===612)){
    const r=w.act('mula',i===480?'tomar':'soltar')
    if(!r.ok)throw Error(r.texto)
   }
   let turn=0
   const y=caso==='ramal'&&i>=510&&i<570?.7:((caso==='andar'||caso==='correr')&&i<132)?1:0
   if(caso==='mirar'&&i>=356&&d.trail.length){
    const p=d.trail[Math.min(10,d.trail.length-1)]
    const diferencia=Math.atan2(p[0]-d.p[0],p[1]-d.p[1])-d.yaw
    turn=limitar(Math.atan2(Math.sin(diferencia),Math.cos(diferencia))/dt,-2,2)
    d.pitch=Math.min(1.05,d.pitch+dt)
   }
   g.tick(dt,{y,run:caso==='correr',turn})
   w.camera(dt,g.opt.eye,g.opt.gentle)
   if(i%2===1&&i+1<tics)g.draw(2*dt,true)
  }
 }
 window.puntoHilo=(tics,control=false,nivel=false)=>{
  dibujar=false;avanzar(tics);dibujar=true
  g.draw(tics?2*dt:dt,tics>0)
  let cam=s.cam,l=etiquetas()
  const suelo=Object.entries(s.nodes).filter(([k,o])=>(k==='grano'||k.startsWith('rastro'))&&o.visible).map(([k,o])=>o)
  if(nivel){
   // Solo para inspección de la malla. No altera cámara, mundo ni controles.
   const rastro=k=>s.nodes[w.indicio===k?'grano':'rastro'+k]
   const target=rastro(nivel),anterior=rastro(nivel-1)
   if(!target?.visible||!anterior?.visible)throw Error('El grupo no está visible')
   cam=s.cam.clone()
   cam.position.copy(anterior.position).lerp(target.position,.23)
   cam.position.y+=.158
   const centro=target.position.clone();centro.y+=.016
   cam.lookAt(centro);cam.updateMatrixWorld(true)
   real(s.scene,cam,false);l={}
  }
  const foto=r.domElement.toDataURL('image/jpeg',.97).split(',')[1]
  const costura=cuerpo.localToWorld(cam.position.clone().set(.353,1.13,.255))
  const detalle={i,t:d.t,p:d.p,m:d.m,mula:mula.visible,grupos:d.trail.length,carga:w.state.carga,sacos:d.s.sacos,atada:d.s.ramal,
   h:d.hilo,modo,caso,nivel,vuelo:lluvia.visible,articulos:suelo.length,etiquetas:l,camara:cam.position.toArray(),pk:d.entry-d.hilo.resta,
   distancia:costura.distanceTo(cam.position),costura:proyectar(costura,cam),indice:w.indicio,
   mano:proyectar(s.nodes.elvira.userData.agarre.getWorldPosition(cam.position.clone()),cam),anilla:proyectar(mula.userData.agarre.getWorldPosition(cam.position.clone()),cam)}
  if(control){
   leer(con)
   detalle.aire=medir(cam,lluvia.visible?[lluvia]:[],l)
   detalle.suelo=medir(cam,suelo,l)
   if(!nivel)real(s.scene,cam,false)
  }
  dibujar=false
  return {detalle,foto}
 }
 window.finHilo=()=>{s.renderizar=real;s.filtro.linea=filtro}
 Object.assign(g.opt,{eye:modo.startsWith('primera'),gentle:modo.includes('suave'),names:true,cars:false,trees:true,scale:1,eco:false,light:true})
 s.resize()
 if(d.t!==0||!d.hilo)throw Error('Falta la partida inicial con hilo')
 g.draw(dt,false)
}
