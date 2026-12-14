import * as T from 'three'
/*
 * La cámara del sol puede repetirse durante varios fotogramas. Guardamos los
 * valores de color y profundidad de las superficies inmóviles. Las personas,
 * los objetos móviles, la vegetación y el ramal vuelven a dibujarse siempre.
 * WebGL2 y Three r170. Sin un framebuffer compatible se usa el pase ordinario.
 */
export function memoriaSolar(renderer){
 const gl=renderer.getContext()
 let activa=!!gl.blitFramebuffer&&!new URLSearchParams(location.search).has('sinMemoriaSol')
 let copia=null,datos=[],listo=false,primer=true,pendiente=false,usar=false,identidad=null
 let movimientos=false,estaticos=false,estadistica=null
 const ultima=new T.Matrix4(),vista=new T.Matrix4()
 renderer.domElement.addEventListener('webglcontextrestored',()=>{
   copia?.dispose();copia=null;listo=false
 })
 function preparar(scene,fijos,stats){
   if(!activa)return
   primer=true;pendiente=usar=movimientos=estaticos=false;estadistica=stats
   const luz=scene.children.find(m=>m.isDirectionalLight&&m.castShadow)
   if(!luz)return
   const {x:w,y:h}=luz.shadow.mapSize
   if(!copia||copia.width!==w||copia.height!==h){
    copia?.dispose()
    copia=new T.WebGLRenderTarget(w,h,{magFilter:T.NearestFilter,minFilter:T.NearestFilter})
    renderer.initRenderTarget(copia);listo=false
   }
   identidad=fijos.filter(g=>g.cast)
 }
 function clonar(guardar){
   const target=renderer.getRenderTarget()
   if(!target||target.width!==copia.width||target.height!==copia.height||target.samples||target.depthTexture)return false
   const map=renderer.properties.get(target).__webglFramebuffer,tmp=renderer.properties.get(copia).__webglFramebuffer
   if(!map||!tmp||Array.isArray(map)||Array.isArray(tmp))return false
   const {width:w,height:h}=copia
   const bind=guardar?gl.DRAW_FRAMEBUFFER:gl.READ_FRAMEBUFFER
   try{
    gl.bindFramebuffer(bind,tmp)
    if(gl.checkFramebufferStatus(bind)!==gl.FRAMEBUFFER_COMPLETE){activa=false;return false}
    gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT,gl.NEAREST)
    return true
   }finally{
    gl.bindFramebuffer(bind,map)
   }
 }
 function omitir(cam,m){
   if(!activa||!copia)return false
   if(primer){
    primer=false
    vista.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
    usar=listo&&ultima.equals(vista)&&identidad.length===datos.length&&identidad.every((g,i)=>g===datos[i])&&clonar(false)
    estadistica.reutilizada=usar
    if(!usar){listo=false;pendiente=true}
   }
   if(m.userData.fija){
    // Ningún objeto móvil puede entrar en la copia. Ante un cambio en el
    // orden de montaje se invalida la copia completa, sin omitir ese objeto.
    if(movimientos){listo=activa=false;return false}
    estaticos=true
    return usar
   }
   movimientos=true
   if(pendiente&&estaticos){
    listo=clonar(true)
    if(listo){datos=identidad;ultima.copy(vista)}
    pendiente=false
   }
   return false
 }
 return {preparar,omitir}
}
