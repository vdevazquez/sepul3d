import {pintar,relieve} from './acabadoVilla.js'
import * as T from 'three'
import {cuenca} from './cuenca.js'
import imagen from '../Arte/Referencias/IGN/Villa/Campo2500.jpg'
export const campo=new T.TextureLoader().load(imagen)
campo.colorSpace=T.SRGBColorSpace
// El segundo anillo es exclusivamente contexto visual. No aparece en la
// capa de inventario, en la ortofoto métrica ni en la colisión del paseo.
export function horizonte(){
 const mat=new T.MeshLambertMaterial({map:campo,vertexColors:true})
 // La misma proyección de escarpes atraviesa los cuatro bordes. El MDT
 // sigue en sus cotas originales y el color del campo procede del IGN.
 mat.onBeforeCompile=obj=>{
    pintar(obj)
    obj.vertexShader='varying vec3 enVilla,normalRoca;\n'+obj.vertexShader.replace('#include <project_vertex>',`
     normalRoca=normal;
     enVilla=transformed;
     #include <project_vertex>`)
    obj.fragmentShader='varying vec3 enVilla,normalRoca;uniform sampler2D carga,calle;\n'+obj.fragmentShader.replace('#include <color_fragment>',`
      vec2 en=vec2(enVilla.x,-enVilla.z);
      float orilla=max(abs(en.x),abs(en.y));
      vec3 aire=diffuseColor.rgb;
      ${relieve}
      diffuseColor.rgb*=vColor.rgb/vec3(.75,.78,.81);
    `)
 }
 return cuenca(mat)
}
