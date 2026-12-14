// Paños del centro identificados por la etiqueta del taller y sus propias
// normales. El índice sigue en el mismo orden, también en detalleVuelo.
import * as T from 'three'
import tabla from '../Arte/Villa/Canales/Canales.json' with {type:'json'}
export function canales(m){
 const ficha=tabla[m.material.name]
 if(!ficha)return null
 const [nv,nt,mapa,vertientes]=ficha
 const g=m.geometry,{position:p,color:c}=g.attributes
 const z=atob(mapa),asignado=new Int16Array(nv).fill(-1)
 if(nv!==p.count||!c||c.count!==nv||nt*3!==g.index.count||z.length!==nt)throw Error('Estudio de teja desactualizado en '+m.name)
 const origen=m.getWorldPosition(new T.Vector3())
 const paños=vertientes.map(([a,b,r,v,t,peso])=>{
   const l=Math.hypot(a,b),s=l/1e5
   const [ro,ve,az]=[r,v,t].map(x=>Math.max(.055,Math.min(.73,(x/255)**2.2)))
   return [a/l,b/l,s,Math.hypot(1,s),ro,ve,az,peso/1000]
 })
 let n=0,liso=0
 if(paños.length){
  const uv=new Float32Array(3*nv)
  for(let a=0;a<nt;a++){
   const codigo=z.charCodeAt(a),k=codigo&127,solo=codigo>=128
   if(k>paños.length)throw Error('Vertiente no registrada')
   if(solo)liso++
   else if(k)n++
   for(let j=3*a;j<3*a+3;j++){
     const i=g.index.getX(j)
     if(asignado[i]===codigo)continue
     if(asignado[i]!==-1)throw Error('Encuentro con doble textura en '+m.name)
     asignado[i]=codigo
     if(!k)continue
     const [u,v,s,l,ro,ve,az,q]=paños[k-1]
     const x=p.getX(i)+origen.x,y=-p.getZ(i)-origen.z,h=p.getY(i)+origen.y
     uv[3*i]=(x*v-y*u)/2.926
     uv[3*i+1]=((x*u+y*v)+s*h)/l/2.696
     uv[3*i+2]=solo?0:1
     c.setXYZ(i,c.getX(i)*(1-q)+ro*q,c.getY(i)*(1-q)+ve*q,c.getZ(i)*(1-q)+az*q)
   }
  }
  g.setAttribute('canalUV',new T.BufferAttribute(uv,3))
  c.needsUpdate=true
 }
 return m.userData.canales={paños:paños.length,orientados:n,solo_color:liso,triangulos:nt}
}

// El alero conserva su grano original y su sección en relieve. En el faldón
// se toma la derivada antes de elegir el mapa para que las juntas sean estables.
export function vestir(mat,t){
 mat.customProgramCacheKey=()=> 'Canales del casco 01'
 mat.onBeforeCompile=shader=>{
   shader.uniforms.tonosCanal={value:t.map}
   shader.uniforms.alturasCanal={value:t.relieve}
   shader.vertexShader='attribute vec3 canalUV;varying vec3 coordenadaCanal;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n coordenadaCanal=canalUV;')
   shader.fragmentShader='varying vec3 coordenadaCanal;uniform sampler2D tonosCanal,alturasCanal;\n'+shader.fragmentShader.replace('#include <map_fragment>',`
    vec3 antesDelMapa=diffuseColor.rgb;
    #include <map_fragment>
    vec2 px=coordenadaCanal.xy;
    vec2 ds=dFdx(px),dt=dFdy(px);
    vec2 alturaCanal=vec2(0.);
    if(coordenadaCanal.z>.5){
      diffuseColor.rgb=antesDelMapa*textureGrad(tonosCanal,px,ds,dt).rgb/.782;
      float h=textureGrad(alturasCanal,px,ds,dt).r;
      alturaCanal=vec2(textureGrad(alturasCanal,px+ds,ds,dt).r-h,textureGrad(alturasCanal,px+dt,ds,dt).r-h)*.064;
    }
   `).replace('#include <normal_fragment_maps>',`
    #ifdef USE_BUMPMAP
     vec2 cambio=mix(dHdxy_fwd(),alturaCanal,step(.5,coordenadaCanal.z));
     normal=perturbNormalArb(-vViewPosition,normal,cambio,faceDirection);
    #endif
   `)
 }
}
