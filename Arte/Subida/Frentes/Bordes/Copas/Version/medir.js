([paso,dt,modo,formas])=>{
  const g=game,w=g.w,s=g.stage,r=s.renderer,gl=r.getContext()
  let ms=performance.now()
  while(pasos<paso){w.step(dt,{});w.camera(dt,g.opt.eye,false);pasos++}
  const ms_marcha=performance.now()-ms
  follaje.visible=modo!=='sin'
  follaje.traverse(o=>{if(o.isInstancedMesh)o.castShadow=modo==='plena'||(modo==='clara'&&o.userData.banda===0)})
  ms=performance.now()
  g.draw(0,true)
  gl.finish()
  const v=s.view,c=r.domElement,lienzo=c.toDataURL('image/png')
  const ms_dibujo_lectura=performance.now()-ms
  const pix=new Uint8Array(c.width*c.height*4)
  gl.readPixels(0,0,c.width,c.height,gl.RGBA,gl.UNSIGNED_BYTE,pix)
  const muestras=[]
  for(let i=0;i<formas.tramos.length;i++){
    const [a,b]=formas.posiciones.slice(i,i+2),[n,m]=formas.direcciones.slice(i,i+2)
    const xy=a.map((x,j)=>.5*(x+b[j]+.241*(n[j]+m[j])))
    const mira=xy.reduce((y,x,j)=>y+(v.position[j]-x)*.5*(n[j]+m[j]),0)
    if(mira<=0)continue
    for(const z of [.06,-.08,-.29,-.48]){
      const h=.5*(formas.alto[i]+formas.alto[i+1])+z
      const p=s.cam.position.clone().set(xy[0],h,-xy[1]).project(s.cam)
      if(Math.abs(p.x)>.98||Math.abs(p.y)>.98||p.z<0||p.z>1)continue
      const X=Math.round(c.width*.5*(p.x+1)),Y=Math.round(c.height*.5*(p.y+1))
      let suma=0,total=0
      for(let j=Y-1;j<=Y+1;j++)for(let k=X-1;k<=X+1;k++){
        const idx=(j*c.width+k)*4
        suma+=.2126*pix[idx]+.7152*pix[idx+1]+.0722*pix[idx+2]
        total++
      }
      muestras.push([i,z,X,c.height-1-Y,Math.round(100*suma/total)*.01])
    }
  }
  return {paso,ms_marcha,ms_dibujo_lectura,pose:[...v.position,v.z,v.yaw,-v.pitch],
    dibujos:r.info.render.calls,triangulos:r.info.render.triangles,muestras,lienzo}
}
