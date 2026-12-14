// Perfil optativo. Una pasada de luz difusa por vértice, con los mismos triángulos,
// colores, oclusión y mapas de albedo que las mallas opacas. La escena de inspección
// y las luces de las escenas de relato conservan los materiales completos.
import * as T from 'three'
export function materialesLigeros(renderer,scene,camera){
 const sol=scene.children.find(o=>o.isDirectionalLight),ambiental=scene.children.find(o=>o.isHemisphereLight)
 const cache=new WeakMap(),draw=renderer.renderBufferDirect
 const tinta=()=>({value:new T.Color()}),uniforms={luz:tinta(),cielo:tinta(),suelo:tinta(),velo:tinta(),eje:{value:new T.Vector3()}}
 let usar=false
 function preparar(original){
  const mapa=original.map,sombra=original.aoMap
  const partes={}
  if(mapa){partes.ALBEDO=1;mapa.updateMatrix()}
  if(sombra)partes.ENTORNO=1
  const m=new T.ShaderMaterial({
   defines:partes,
   uniforms:{...uniforms,base:{value:original.color},detalle:{value:mapa??null},ao:{value:sombra??null},matriz:{value:mapa?.matrix??null}},
   side:original.side,vertexColors:original.vertexColors,
   polygonOffset:original.polygonOffset,polygonOffsetFactor:original.polygonOffsetFactor,polygonOffsetUnits:original.polygonOffsetUnits,
   depthWrite:original.depthWrite,depthTest:original.depthTest,depthFunc:original.depthFunc,
   vertexShader:`
    uniform vec3 luz, cielo, suelo, eje, base;
    varying vec4 iluminacion;
    #ifdef ALBEDO
    uniform mat3 matriz; varying vec2 uvMapa;
    #endif
    #ifdef ENTORNO
    attribute vec2 uv2; varying vec2 uvSombra;
    #endif
    void main(){
      vec4 mv=modelViewMatrix*vec4(position,1.);
      gl_Position=projectionMatrix*mv;
      vec3 n=normalize(normalMatrix*normal)*mat3(viewMatrix);
      vec3 difusa=mix(suelo,cielo,.5+.5*n.y)+luz*max(0.,dot(n,eje));
      vec3 rgb=difusa*base;
      #ifdef USE_COLOR
      rgb*=color.rgb;
      #endif
      #ifdef ALBEDO
      uvMapa=(matriz*vec3(uv,1.)).xy;
      #endif
      #ifdef ENTORNO
      uvSombra=uv2;
      #endif
      float y=cameraPosition.y+.5*(mv.xyz*mat3(viewMatrix)).y;
      float niebla=mv.z*.00315*(.6+.89*(1.-smoothstep(27.,105.,y)));
      iluminacion=vec4(rgb,1.-exp(-niebla*niebla));
    }
   `,
   fragmentShader:`
    varying vec4 iluminacion; uniform vec3 velo;
    #ifdef ALBEDO
    varying vec2 uvMapa; uniform sampler2D detalle;
    #endif
    #ifdef ENTORNO
    varying vec2 uvSombra; uniform sampler2D ao;
    #endif
    void main(){
      vec3 rgb=iluminacion.rgb;
      #ifdef ALBEDO
      rgb*=texture2D(detalle,uvMapa).rgb;
      #endif
      #ifdef ENTORNO
      rgb*=mix(.12,1.,texture2D(ao,uvSombra).r);
      #endif
      gl_FragColor=vec4(mix(rgb,velo,iluminacion.a),1.);
      #include <colorspace_fragment>
    }
   `
  })
  m.name='Luz difusa · '+original.name
  cache.set(original,m)
  return m
 }
 renderer.renderBufferDirect=function(cam,s,g,material,o,grupo){
  const mat=usar&&cam===camera&&s===scene&&material.isMeshStandardMaterial&&
   !material.userData.pasoHombro&&!material.transparent&&!material.alphaTest&&!material.wireframe&&!o.isInstancedMesh&&!o.isSkinnedMesh&&g.attributes.normal&&!g.attributes.marca&&
   (!material.map||g.attributes.uv)&&(!material.aoMap||g.attributes.uv2)?
    cache.get(material)??preparar(material):material
  return draw.call(renderer,cam,s,g,mat,o,grupo)
 }
 return function activar(activo){
  usar=activo
  if(!activo)return
  uniforms.luz.value.copy(sol.color).multiplyScalar(sol.intensity/Math.PI)
  uniforms.cielo.value.copy(ambiental.color).multiplyScalar(ambiental.intensity/Math.PI)
  uniforms.suelo.value.copy(ambiental.groundColor).multiplyScalar(ambiental.intensity/Math.PI)
  uniforms.velo.value.copy(scene.fog.color)
  uniforms.eje.value.subVectors(sol.position,sol.target.position).normalize()
 }
}

// El antialias del canvas se decide al crear el contexto. Una superficie intermedia
// permite desactivar el muestreo múltiple durante la partida sin recargar ni cambiar
// el estado. La textura sRGB se escribe en color lineal al dibujar sobre ella.
export function paseUnico(renderer){
 const multi=renderer.getContext().getContextAttributes().antialias
 let target=null,scene=null,cam=null
 return function renderizar(escena,camara,ahorro){
   if(!ahorro||!multi)return renderer.render(escena,camara)
   const {width:w,height:h}=renderer.domElement
   if(!target){
    target=new T.WebGLRenderTarget(w,h,{colorSpace:T.SRGBColorSpace,magFilter:T.NearestFilter,minFilter:T.NearestFilter})
    scene=new T.Scene();cam=new T.OrthographicCamera(-1,1,1,-1,.1,3)
    const m=new T.Mesh(new T.PlaneGeometry(2,2),new T.MeshBasicMaterial({map:target.texture,depthWrite:false,depthTest:false}))
    m.position.z=-1;scene.add(m)
   }
   if(w!==target.width||h!==target.height)target.setSize(w,h)
   const reset=renderer.info.autoReset
   try{
    renderer.setRenderTarget(target);renderer.render(escena,camara)
    renderer.setRenderTarget(null);renderer.info.autoReset=false
    renderer.render(scene,cam)
   }finally{
    renderer.info.autoReset=reset;renderer.setRenderTarget(null)
   }
 }
}
