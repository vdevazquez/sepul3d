([id,sol,op])=>{
  const g=game,r=g.stage.renderer,gl=r.getContext(),w=g.w,u=op.direccion_ascendente,n=op.normal_positiva,o=op.extremo
  const pos=(s,e)=>o.map((q,k)=>q+(s-op.longitud_eje_m)*u[k]+e*n[k])
  const pk=p=>op.longitud_eje_m+p.reduce((q,y,k)=>q+u[k]*(y-o[k]),0)
  const rumbo=(a,b)=>Math.atan2(b[0]-a[0],b[1]-a[1])
  const techo=a=>tabicaPrueba.z(...a)
  g.opt.solar=sol*60;g.opt.eye=true
  const marcha=id==='Paseo'||id==='Vuelta'
  let artificial=null,cam=w.camera,contador=0
  if(marcha){
    const s=id==='Vuelta'?-1:1,d=s===1?77.72:84.64
    while(s*(pk(w.data.p)-d)<0&&contador++<6000&&w.follow){
      w.step(1/60,{});w.camera(1/60,true,false)
    }
    if(s*(pk(w.data.p)-d)<-.05)throw Error('La marcha no alcanza la toma '+pk(w.data.p))
  }else{
    w.stop()
    const bota=id==='Bota',bota2=id==='Bota2',centro=id==='Centro'
    const p=bota?pos(78.665,1.16):bota2?pos(82.49,1.08):centro?pos(77.88,1.30):pos(81.75,1.37)
    const objetivo=pos(pk(p)+1.8,1.25)
    w.data.p=p;w.data.yaw=w.data.a=rumbo(p,objetivo);w.data.entry=-1
    w.data.t=2.391;w.speed=0
    w.updateNPCs()
    if(bota||bota2){
      const s=bota?78.58:82.61
      const lens=pos(s-.67,-.02),foco=pos(s,1.14)
      const yaw=rumbo(lens,foco),z=techo(foco)+.42
      artificial={position:lens,z,yaw,pitch:.116,shoulder:false}
      g.opt.eye=false
    }else artificial={position:p,z:techo(p)+1.65,yaw:w.data.yaw,pitch:.235,shoulder:true}
    w.camera=()=>artificial
  }
  const t=performance.now()
  g.draw(0,true);gl.finish()
  const elapsed=performance.now()-t
  const shot=r.domElement.toDataURL('image/png')
  w.camera=cam
  const v=g.stage.view,sol3=g.stage.scene.children.find(t=>t.isDirectionalLight)
  return {png:shot,dibujo_ms:elapsed,dibujos:r.info.render.calls,triangulos:r.info.render.triangles,pasos:contador,
    camara:[...v.position,v.z,v.yaw,v.pitch],p:w.data.p,progresiva:pk(w.data.p),rumbo:w.data.a,sol:sol3.position.toArray(),fov:g.stage.cam.fov,
    escena:id,hora_solar:sol,modo:marcha?'Marcha guiada con la cámara del motor':'Cámara de inspección en la copia del motor'}
}
