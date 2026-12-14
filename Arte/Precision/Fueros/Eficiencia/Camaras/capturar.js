// Mismo encuadre, simulación a paso fijo y sin dibujar la interfaz de menús.
// El giro de inspección se aplica con el reloj detenido y se deshace después.
({paso,mirar,inclinacion})=>{
 const {stage,w,opt,draw,main,hill}=game,d=w.data
 if(paso!=null){
  const r=advance(paso,false)
  if(r.i!==paso)throw Error('Fin imprevisto del tramo '+JSON.stringify(r))
 }
 const anterior=[opt.eye,d.yaw,d.pitch]
 if(mirar){
  opt.eye=true
  const q=typeof mirar==='number'?hill.at(hill.near(d.p).m+mirar):mirar
  d.yaw=Math.atan2(q[0]-d.p[0],q[1]-d.p[1])
  d.pitch=inclinacion
 }
 draw(0,true)
 const gl=stage.renderer,canvas=gl.domElement
 const foto=canvas.toDataURL('image/jpeg',.942).split(',')[1]
 const png=canvas.toDataURL('image/png').split(',')[1]
 const r={foto,png,t:d.t,p:d.p,camara:stage.view,fov:stage.cam.fov,pk:main.near(d.p).m,subida:hill.near(d.p).m,triangulos:gl.info.render.triangles}
 ;[opt.eye,d.yaw,d.pitch]=anterior
 return r
}
