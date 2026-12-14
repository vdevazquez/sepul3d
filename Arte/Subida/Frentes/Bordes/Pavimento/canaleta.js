// Canto sintético existente y diferencia de acabado según el vaciado transversal.
// Las anchuras de las losas y juntas solo guían la lectura del material.
import bandas from './Bandas_estudio.json' with {type:'json'}
const lineas=bandas.datos
const fin=lineas.at(-1)[5]
export function sobreCanal(x,y){
 let menor=1e30,idx=-1,t=0
 for(let i=0;i<lineas.length-1;i++){
   const a=lineas[i],b=lineas[i+1]
   const u=b[1]-a[1],v=b[2]-a[2],l=(u*u+v*v)
   let h=((x-a[1])*u+(y-a[2])*v)/l
   h=Math.max(0,Math.min(h,1))
   const dx=x-a[1]-h*u,dy=y-a[2]-h*v
   const e=dx*dx+dy*dy
   if(e<menor){idx=i;t=h;menor=e}
 }
 const a=lineas[idx],b=lineas[idx+1]
 const lerp=j=>a[j]+t*(b[j]-a[j])
 const nx=lerp(6),ny=lerp(7),dx=x-lerp(1),dy=y-lerp(2)
 const e=(nx*dx+ny*dy)/Math.sqrt(nx*nx+ny*ny)
 const s=lerp(5)+dx*ny-dy*nx
 return [s,e,lerp(3)-e,e-lerp(4)]
}
export function canaleta(T,geo,material){
 const xyz=geo.getAttribute('position')
 const a=new Float32Array(xyz.count*4)
 for(let i=0;i<xyz.count;i++)a.set(sobreCanal(xyz.getX(i),-xyz.getZ(i)),4*i)
 geo.setAttribute('canalES',new T.BufferAttribute(a,4))
 const antiguo=material.onBeforeCompile,oldKey=material.customProgramCacheKey()
 material.customProgramCacheKey=()=>oldKey+'-guia-es01-v1'
 material.onBeforeCompile=(shader,renderer)=>{
   antiguo.call(material,shader,renderer)
   shader.vertexShader='attribute vec4 canalES; varying vec4 vCanalES;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vCanalES=canalES;')
   shader.fragmentShader='varying vec4 vCanalES;\n'+shader.fragmentShader
    .replace('#include <map_fragment>',`
     #include <map_fragment>
     // Coordenadas de un único recorte continuo. No se generan frentes transversales.
     float esU = vCanalES.x;
     float esV = vCanalES.y;
     float esDist = max(vCanalES.z,vCanalES.w);
     float esA = max(0.005,min(.085,fwidth(esV)*.65));
     // Se pierde definición antes del último apoyo. No extender la guía al descansillo.
     float esMoteado = texture2D(uPatina, vec2(esV*.41, esU*.31)).b;
     float esFin = ${fin.toFixed(5)}-esU-.36*esMoteado-.13*abs(esV);
     float esFade = smoothstep(.0,.80,esU)*smoothstep(.0,1.70,esFin);
     float esCan = 1.-smoothstep(-esA,esA,abs(esV)-${(.5*bandas.ancho_canal).toFixed(4)});
     float esBar = smoothstep(-esA,esA,esDist+${(.5*bandas.ancho_bordillo).toFixed(4)});
     float esRampa = smoothstep(-esA,esA,esDist-${(.5*bandas.ancho_bordillo).toFixed(4)});
     float esPieza = max(esBar,esCan)*esFade;
     float esLargo = mix(.68,.79,esBar);
     float esFase = esU/esLargo + .23*esBar+.43*step(0.,esV)*esBar;
     float esAA = max(.006,min(.19,fwidth(esU/esLargo)*.75));
     float esRuido = texture2D(uPatina, vec2(esV*.87,esU*1.69)).r;
     float esSombra = texture2D(uPatina, vec2(esV*.49,esU*.52)).g;
     float esJunta = 1.-smoothstep(.0,.011+esAA,abs(fract(esFase+.5)-.5));
     float esFilete = min(abs(abs(esV)-${(.5*bandas.ancho_canal).toFixed(4)}),abs(abs(esDist)-${(.5*bandas.ancho_bordillo).toFixed(4)}));
     float esLado = 1.-smoothstep(.0,.012+esA,esFilete);
     float esAlAzar = fract(52.982*fract(.231*floor(esFase)+.07));
     vec3 esPiedra = mix(vec3(.480,.429,.356),vec3(.288,.270,.236),esRampa);
     esPiedra *= .85 + .165*esRuido + .151*esSombra;
     esPiedra *= 1.+(esAlAzar-.5)*.16*(1.-esRampa);
     esPiedra *= 1.-.44*max(esLado,esJunta*(1.-esRampa));
     diffuseColor.rgb = mix(diffuseColor.rgb,esPiedra, esPieza);
    `)
    .replace('#include <normal_fragment_maps>',T.ShaderChunk.normal_fragment_maps.replace('dHdxy_fwd()', 'dHdxy_fwd()*(1.-.94*esPieza)'))
 }
 return geo
}
