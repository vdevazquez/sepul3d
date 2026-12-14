// Fundido de la figura al perder espacio delante de una pared. Las partes de
// la misma figura usan una máscara de pantalla común para impedir que se vean
// dos capas de ropa superpuestas o el interior de las mangas al acercarse.
const temporal=new WeakMap()
const umbral={value:1}
function conTrama(original){
 if(!original?.isMeshStandardMaterial)return original
 if(temporal.has(original))return temporal.get(original)
 const m=original.clone()
 m.userData.pasoHombro=true
 m.customProgramCacheKey=()=>original.customProgramCacheKey()+' · vista cercana'
 m.onBeforeCompile=(shader,renderer)=>{
   original.onBeforeCompile(shader,renderer)
   shader.uniforms.pesoElvira=umbral
   shader.fragmentShader='uniform float pesoElvira;\n'+shader.fragmentShader.replace(
     '#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
       float patron=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
       if(patron>=pesoElvira)discard;`)
 }
 temporal.set(original,m)
 return m
}
const nada=()=>{}
export function fundirCuerpo(actor,peso){
 if(!actor?.visible||!(peso<1&&peso>0))return nada
 umbral.value=peso
 const previos=[]
 actor.traverseVisible(o=>{
  if(!o.isMesh)return
  const m=o.material
  previos.push([o,m])
  o.material=Array.isArray(m)?m.map(conTrama):conTrama(m)
 })
 return ()=>{for(const [o,m] of previos)o.material=m}
}
