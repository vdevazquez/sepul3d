([paso,dt])=>{
  const g=game,w=g.w,s=g.stage,r=s.renderer,gl=r.getContext()
  let ms=performance.now()
  while(pasos<paso){w.step(dt,{});w.camera(dt,g.opt.eye,false);pasos++}
  const ms_marcha=performance.now()-ms
  ms=performance.now()
  g.draw(0,true)
  gl.finish()
  const ms_dibujo=performance.now()-ms
  const v=s.view,c=r.domElement,lienzo=c.toDataURL('image/png')
  return {paso,ms_marcha,ms_dibujo,pose:[...v.position,v.z,v.yaw,-v.pitch],
    dibujos:r.info.render.calls,triangulos:r.info.render.triangles,lienzo}
}
