([op,esc,modo])=>{
  const g=game,r=g.stage.renderer,gl=r.getContext()
  const pared=g.stage.scene.getObjectByName('Estudio_Margen'),antes=g.stage.scene.getObjectByName('Firme_ES01')
  if(!window.alternativoES){
    window.ampliarES(true)
    const alt=antes.clone()
    alt.name='Firme_ES01_ladera';antes.parent.add(alt)
    window.ampliarES(false)
    window.alternativoES=alt
  }
  const prueba=modo!=='Original',copa=modo==='Conjunto'
  antes.visible=!prueba;alternativoES.visible=prueba;arboladoLadera.visible=copa
  pared.traverse(m=>{if(m.isMesh)m.visible=prueba})
  const pk=p=>op.longitud_eje_m+p.reduce((q,y,k)=>q+op.direccion_ascendente[k]*(y-op.extremo[k]),0)
  const s=esc.dir
  if(window.signoAnterior!==s||!g.w.follow||(esc.m-pk(g.w.data.p))*s<-.03){
    g.trial(g.hill,s);g.w.updateNPCs();window.signoAnterior=s
  }
  g.opt.solar=esc.sol*60;g.opt.eye=esc.eye;g.opt.traces=false
  g.opt.gentle=!!esc.suave
  const w=g.w,original=w.camera
  w.data.pitch=esc.pitch
  w.data.zoom=esc.zoom??3.65
  let k=0
  while((esc.m-pk(w.data.p))*s>0&&k++<6900&&w.follow){
    w.step(1/60,{});w.camera(1/60,g.opt.eye,g.opt.gentle)
  }
  if((esc.m-pk(w.data.p))*s>.045)throw Error('No llega a la estación '+pk(w.data.p))
  if(esc.giro){
    const q=esc.giro
    w.stop();w.data.p=q.p;w.data.a=w.data.yaw=q.yaw;w.speed=0;w.updateNPCs()
    w.camera=()=>q.cam
  }
  r.shadowMap.needsUpdate=true
  const start=performance.now()
  g.draw(0,true);gl.finish()
  const draw_ms=performance.now()-start
  const png=r.domElement.toDataURL('image/png')
  const view=g.stage.view
  w.camera=original
  let paredDibujada=false
  pared.traverseVisible(m=>{if(m.isMesh)paredDibujada=true})
  return {png,draw_ms,modo,estacion:esc.codigo,p:w.data.p,m:pk(w.data.p),vueltas:k,
    sol:esc.sol,rumbo:w.data.a,camera:[...view.position,view.z,view.yaw,view.pitch],hombro:view.shoulder,
    pared:paredDibujada,banda:alternativoES.visible,copas:arboladoLadera.visible,
    es01:(prueba?alternativoES:antes).geometry.index.count/3,triangulos:r.info.render.triangles,draws:r.info.render.calls,
    memoria:[r.info.memory.geometries,r.info.memory.textures],erroresGL:gl.getError()
  }
}
