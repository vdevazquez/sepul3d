// Método diferencial sin sustituir materiales. Se conserva el mapa de
// sombras de la toma, las personas, la cámara, los edificios y el ramal.
// El segundo dibujo del cuadro solo prescinde del grupo animado de la mula.
({tomas,dobles,eco=false})=>{
 const s=game.stage,r=s.renderer,o=s.nodes.mula
 const draw=r.render.bind(r),objetivo=new Set(tomas),pares=new Set(dobles)
 game.opt.eco=eco
 let real=false
 r.render=(...args)=>{
  if(real)return draw(...args)
  s.nodes.elvira.updateMatrixWorld(true);s.nodes.mula.updateMatrixWorld(true)
 }
 const img=r.domElement,W=img.width,H=img.height
 const buffer=document.createElement('canvas')
 buffer.width=W;buffer.height=H
 const ctx=buffer.getContext('2d',{willReadFrequently:true})
 const muestra=()=>{
  ctx.drawImage(img,0,0)
  return ctx.getImageData(0,0,W,H).data
 }
 function diferencia(){
  const antes=muestra(),visible=o.visible,auto=r.shadowMap.autoUpdate
  r.shadowMap.autoUpdate=false
  try{
   o.visible=false
   s.renderizar(s.scene,s.cam,game.opt.eco)
   const sin=muestra()
   let x0=W,y0=H,x1=-1,y1=-1,cambian=0,claros=0,energia=0
   for(let i=0;i<W*H;i++){
    const j=4*i
    const delta=Math.max(Math.abs(antes[j]-sin[j]),Math.abs(antes[j+1]-sin[j+1]),Math.abs(antes[j+2]-sin[j+2]))
    if(delta<2)continue
    cambian++
    if(delta<9)continue
    claros++
    const x=i%W,y=(i-x)/W
    x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)
    energia+=delta
   }
   return {W,H,cambian,claros,porcentaje:100*cambian/(W*H),porcentaje9:100*claros/(W*H),caja:claros?[x0,y0,x1+1,y1+1]:null,energia}
  }finally{o.visible=visible;r.shadowMap.autoUpdate=auto}
 }
 const v=()=>s.cam.position.clone()
 let n=0,fin=false
 window.avanceConFotos=()=>{
  const fotos=[],datos=[]
  for(let k=0;k<90&&!fin;k++){
   real=objetivo.has(n)
   const x=window.advance(n*2,real)
   fin=x.done
   if(fin)break
   if(real){
    const {p,m,s:estado}=game.w.data
    const anilla=o.userData.agarre.getWorldPosition(v()),mano=s.nodes.elvira.userData.agarre.getWorldPosition(v())
    const info={n,t:n/30,p,m,visible:o.visible,atada:estado.ramal,mano:mano.toArray(),anilla:anilla.toArray(),
     camara:s.cam.position.toArray(),frente:s.cam.getWorldDirection(v()).toArray(),tria:r.info.render.triangles,llamadas:r.info.render.calls}
    fotos.push({n,jpg:x.img,par:pares.has(n)?diferencia():null,info})
   }
   n++
   if(fotos.length>=3)break
  }
  return {fin,n,fotos,registro:window.record}
 }
}
