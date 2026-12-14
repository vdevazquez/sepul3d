// Cada sonda contiene luminancia de arquitectura y distancia, calculadas en Blender.
// El rayo de la cámara se consulta de nuevo tras corregir su origen dentro de la hoja.
import * as T from 'three'
import {decompress} from 'fzstd'
import escena from '../Arte/Luz/Vidrios.json' with {type:'json'}
import {sky} from './humedad.js'
const bytes=base=>Uint8Array.fromBase64?Uint8Array.fromBase64(base):Uint8Array.from(atob(base),c=>c.charCodeAt(0))
const {w,h,columnas,filas,indices,origenes}=escena
let cache
function sonda(){
 if(!cache){
  const n=decompress(bytes(escena.zstd))
  const tx=new T.DataTexture(n,columnas*w,filas*h,T.RGFormat)
  tx.minFilter=tx.magFilter=T.LinearFilter
  tx.needsUpdate=true
  cache={value:tx}
 }
 return cache
}
const ajustar=!new URLSearchParams(location.search).has('sinReflejos')
export function vidriera(m){
 const mat=m.material,key=mat.name,geom=m.geometry
 if(!ajustar||!indices[key])return false
 const ids=new Uint16Array(bytes(indices[key]).buffer)
 if(ids.length!==geom.attributes.position.count){
   console.warn('Sondas de cristal antiguas en '+key);return false
 }
 const a=new T.BufferAttribute(new Float32Array(ids.length*4),4)
 const b=new T.BufferAttribute(new Float32Array(ids.length*2),2)
 let n=0
 ids.forEach((v,i)=>{
  if(v===0)return
  const [x,y,z,dx,dz]=origenes[v-1]
  a.setXYZW(i,x,y,z,v);b.setXY(i,dx,dz);n++
 })
 geom.setAttribute('lugarEspejo',a);geom.setAttribute('ejeEspejo',b)
 m.userData.vidrio=n
 mat.roughness=.235
 mat.customProgramCacheKey=()=> 'vidrio-espejo-v1'
 mat.onBeforeCompile=shader=>{
  shader.uniforms.uVistas=sonda();shader.uniforms.uDia=sky
  shader.uniforms.uTam={value:new T.Vector4(columnas,filas,w,h)}
  const out='varying vec4 vOrigen; varying vec2 vEje;\n'
  shader.vertexShader=out+'attribute vec4 lugarEspejo; attribute vec2 ejeEspejo;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
   #include <begin_vertex>
   vOrigen=vec4((modelMatrix*vec4(transformed,1.)).xyz-lugarEspejo.xyz,lugarEspejo.w);
   vEje=ejeEspejo;`)
  shader.fragmentShader=out+`
   uniform sampler2D uVistas; uniform vec3 uDia; uniform vec4 uTam;
   vec2 reflejar(vec3 dirV, vec2 origen){
    float h=atan(dot(dirV.xz,vec2(vEje.y,-vEje.x)),max(.0001,dot(dirV.xz,vEje)));
    vec2 frente=clamp(vec2(h,asin(clamp(dirV.y,-1.,1.)))/vec2(3.1290,3.06)+.5,vec2(.0),vec2(1.));
    vec2 texel=origen*uTam.zw+.5+frente*(uTam.zw-1.);
    return texture2D(uVistas,texel/(uTam.xy*uTam.zw)).rg;
   }
   `+shader.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 hacia=normalize(vViewPosition);
    float frontal=clamp(abs(dot(normal,hacia)),0.,1.);
    vec3 espejo=inverseTransformDirection(reflect(-hacia,normal),viewMatrix);
    if(vOrigen.w>.5 && dot(espejo.xz,vEje)>.01){
      float i=floor(vOrigen.w+.5);
      vec2 inicio=vec2(mod(i,uTam.x),floor(i/uTam.x));
      vec2 muestra=reflejar(espejo,inicio);
      float alcance=muestra.g<.002?80.:max(1.65,exp((255.*muestra.g-2.)/52.)-1.);
      vec2 segunda=reflejar(normalize(espejo*alcance+vOrigen.xyz),inicio);
      float alpha=smoothstep(.002,.158,segunda.g);
      float ambiente=segunda.r*segunda.r;
      vec3 celeste=mix(vec3(.84,.95,1.),vec3(.14,.37,.75),smoothstep(.0,.68,espejo.y));
      vec3 luz=mix(celeste,ambiente*vec3(1.,.945,.84),alpha);
      float perfil=.185+.57*pow(1.-frontal,3.);
      outgoingLight=outgoingLight*(1.-perfil*.63)+luz*uDia*perfil;
    }else{
      outgoingLight+=uDia*mix(vec3(.25,.22,.21),vec3(.43,.58,.68),smoothstep(.0,.39,espejo.y))*.051;
    }
    #include <opaque_fragment>`)
 }
 return true
}
