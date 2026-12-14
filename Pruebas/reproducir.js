({kind,debug=false,scale=1,sombras=true})=>{
const {w,main,hill,draw}=game,d=w.data,line=kind==='ruta'?main:hill
game.opt.traces=false;game.opt.debug=debug;game.opt.scale=scale;game.opt.light=sombras;game.stage.resize();game.opt.solar=540
d.lab=true
if(kind==='subida'){d.entry=-1;d.p=game.arranqueSubida.slice();d.a=d.yaw=-1.145}
if(kind==='ruta'){d.entry=8.24;d.m=main.at(d.entry);d.ma=1.28}
game.applyLayers();w.updateNPCs();w.startWalk(line)
window.i=0;window.record=[];window.metrics=[];window.legs=1
window.advance=(until,capture=false)=>{
 const start=i
 while(i<until&&legs>0){
 const alternativa=kind==='ruta'&&window.instruccionEnRuta?.(w,i)
 const accion=alternativa?alternativa.accion:kind==='ruta'&&[55,2820].includes(i)?i===55?'tomar':'soltar':null
 if(accion){
   const r=w.act('mula',accion)
   record.push([i/60,r.ok,r.texto])
   if(alternativa&&!r.ok)throw Error(accion+' · '+i+' · '+r.texto)
 }
 const input=alternativa?alternativa.input:kind==='ruta'&&i>=2880&&i<3000?{turn:i<2940?.73:-.73,look:true}:{}
 if(window.tiempoAudio!==undefined)window.tiempoAudio=i/60
 game.tick(1/60,input)
 const v=w.camera(1/60,game.opt.eye,game.opt.gentle),r=line.near(d.p)
 i++
 if(alternativa)window.medirCruce(w,i)
 if(i%30===0)metrics.push([i/60,r.m,r.d,...d.p,v.arm,v.z,w.speed,d.s.ramal,d.yaw])
 if(!w.follow){
   record.push([i/60,r.m,w.info])
   if(kind==='subida'&&legs===1){w.startWalk(line,-1);legs=2}
   else legs=0
 }
 }
 draw((i-start)/60,true)
 const result={done:legs===0,i}
 if(capture)result.img=game.stage.renderer.domElement.toDataURL('image/jpeg',.915).split(',')[1]
 return result
}
}
