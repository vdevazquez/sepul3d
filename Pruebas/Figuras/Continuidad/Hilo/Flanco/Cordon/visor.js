({original,alternativa,invertir=false})=>{
 const g=game,s=g.stage,ref=s.renderizar.bind(s)
 const dt=1/60,v=()=>s.cam.position.clone(),error=(p,q)=>Math.max(...p.map((x,i)=>Math.abs(x-q[i])))
 Object.assign(g.opt,{eye:false,gentle:false,cars:false,trees:true,names:false,eco:false,light:true,scale:1,solar:540})
 s.resize()
 s.renderizar=()=>{}
 let j,nombre,r,w,entradas
 window.caso=(nombreCaso)=>{
  nombre=nombreCaso;r=original.series[nombre]
  g.resume(r.datos);g.applyLayers()
  w=g.w;s.pisadas.soltar()
  if(['s2','camino'].includes(nombre))w.startWalk(g.main,-1,1.65,21)
  j=0
  entradas=r.mandos.flatMap(([n,u])=>Array(n).fill(u))
  if(nombre!=='pared')s.draw(w,dt,false,false)
 }
 function avanzar(tic){
  while(j<tic){
   const q=r.acciones.find(x=>x[0]===j)
   if(q&&w.act('mula',q[1]).ok!==q[2])throw Error('Acción divergente')
   w.step(dt,entradas[j]);s.pisadas.avanzar(w);w.camera(dt,false,false)
   if(++j%2===0)s.draw(w,dt*2,false,true)
  }
 }
 function aplicar(pose){
  const {brazo,bajo}=s.gestoRamal
  brazo.quaternion.fromArray(pose.brazos[0])
  bajo.quaternion.fromArray(pose.brazos[1])
  for(const [i,o]of s.cord.entries()){
   const a=pose.tramos[i]
   o.visible=!!a[0];o.position.fromArray(a,1);o.quaternion.fromArray(a,4);o.scale.y=a[8]
  }
  s.nodes.elvira.updateMatrixWorld(true)
  for(const o of s.cord)o.updateMatrixWorld(true)
 }
 function medir(pose){
  s.nodes.elvira.updateMatrixWorld(true);s.nodes.mula.updateMatrixWorld(true)
  const {p,m,ma,a}=w.data,{mano,anilla,brazo,bajo}=s.gestoRamal
  const tramos=s.cord.map(o=>[+o.visible,...o.position.toArray(),...o.quaternion.toArray(),o.scale.y])
  return {
   mundo:error([...pose.p,...pose.m,pose.a,pose.ma],[...p,...m,a,ma]),
   ojo:error(pose.ojo,s.cam.position.toArray()),
   mano:error(pose.mano,mano.getWorldPosition(v()).toArray()),
   anilla:error(pose.anilla,anilla.getWorldPosition(v()).toArray()),
   tramos:error(pose.tramos.flat(),tramos.flat()),
   apoyos:error(pose.apoyos,['elvira','mula'].flatMap(id=>s.nodes[id].userData.apoyos.flatMap(o=>o.matrixWorld.elements)))
  }
 }
 const gl=s.renderer.getContext(),W=gl.drawingBufferWidth,H=gl.drawingBufferHeight
 const pix=()=>new Uint8Array(4*W*H),c1=pix(),c2=pix()
 const leer=datos=>{
  ref(s.scene,s.cam,false)
  gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,datos)
 }
 function toma(){
  leer(c1)
  const imagen=s.renderer.domElement.toDataURL('image/jpeg',.955).split(',')[1]
  const vis=s.cord.map(o=>o.visible)
  for(const o of s.cord)o.visible=false
  leer(c2)
  vis.forEach((x,i)=>s.cord[i].visible=x)
  let pixeles=0,x0=W,x1=0,y0=H,y1=0
  for(let i=0;i<c1.length;i+=4){
   const e=Math.max(...[0,1,2].map(j=>Math.abs(c1[i+j]-c2[i+j])))
   if(e<12)continue
   const x=(i/4)%W,y=H-1-Math.floor(i/4/W)
   x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);pixeles++
  }
  return {imagen,pixeles,caja:pixeles?[x0,y0,x1,y1]:null}
 }
 window.tomarRamal=(tic)=>{
  avanzar(tic)
  const a=r.tomas.find(x=>x.tic===tic),b=alternativa.series[nombre].tomas.find(x=>x.tic===tic)
  const ahora=invertir?b:a,despues=invertir?a:b
  const comprobacion=medir(ahora)
  if(Math.max(...Object.values(comprobacion))>1e-5)return {tic,comprobacion,diverge:true}
  const primera=toma()
  aplicar(despues)
  const prueba=medir(despues)
  if(Math.max(...Object.values(prueba))>1e-5)return {tic,comprobacion,prueba,diverge:true}
  const segunda=toma()
  aplicar(ahora)
  return {tic,nombre,W,H,comprobacion,prueba,A:invertir?segunda:primera,B:invertir?primera:segunda}
 }
}
