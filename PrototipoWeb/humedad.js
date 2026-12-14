import * as T from 'three'
// Agua en la capa narrativa. Las manchas se computan en metros del mundo, respetando la rasante.
// Un valor alto indica humedad en parches de pendiente pequeña, sin marcar una fuente de agua.
function campo(){
 let seed=341
 function r(){return (seed=seed*16807%2147483647)/2147483647}
 const n=256,noise=new Float32Array(n*n)
 for(let s=4;s<=128;s*=2){
  const grid=Float32Array.from({length:s*s},()=>r()-.5),f=(x,y)=>grid[(Math.floor(y)%s)*s+Math.floor(x)%s]
  for(let i=0;i<n;i++)for(let j=0;j<n;j++){
    const u=i*s/n,v=j*s/n,a=u%1,b=v%1,dx=a*a*(3-2*a),dy=b*b*(3-2*b)
    const p=(1-dx)*f(u,v)+dx*f(u+1,v),q=(1-dx)*f(u,v+1)+dx*f(u+1,v+1)
    noise[j*n+i]+=(p*(1-dy)+q*dy)*Math.pow(s/4,-.54)
  }
 }
 const clip=x=>Math.round(Math.max(0,Math.min(255,x)))
 const pix=new Uint8Array(4*n*n)
 for(let i=0;i<n*n;i++){
   pix[4*i]=clip(133+noise[i]*175)
   pix[4*i+1]=clip(120+noise[(i+3433)%(n*n)]*162)
   pix[4*i+2]=clip(104+noise[(i+128*n)%(n*n)]*160)
   pix[4*i+3]=255
 }
 const tx=new T.DataTexture(pix,n,n)
 tx.wrapS=tx.wrapT=T.RepeatWrapping
 tx.magFilter=T.LinearFilter;tx.minFilter=T.LinearMipmapLinearFilter;tx.generateMipmaps=true;tx.needsUpdate=true
 return tx
}
export const density={value:campo()},sky={value:new T.Color()}
export function matiz(horizon,k){
 sky.value.copy(horizon).multiplyScalar(.2+.8*k)
}
export function mojado(mat){
 mat.onBeforeCompile=shader=>{
  shader.uniforms.uPatina=density
  shader.uniforms.uCielo=sky
  shader.vertexShader='varying vec3 vTerreno;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n vTerreno=position;')
  shader.fragmentShader='varying vec3 vTerreno; uniform sampler2D uPatina;uniform vec3 uCielo;\n'+shader.fragmentShader
   .replace('#include <roughnessmap_fragment>',`
   #include <roughnessmap_fragment>
   vec2 xy=vTerreno.xz;
   vec3 grano=texture2D(uPatina,xy*.0681).rgb;
   float soaked=grano.r*.66+grano.g*.24+texture2D(uPatina,xy*.2806).b*.31;
   float downhill=clamp((98.-vTerreno.y)*.035,.1,1.);
   float wet=smoothstep(.453,.895,soaked+.088*downhill)*(.34+.66*downhill);
   diffuseColor.rgb*=1.005-.29*wet;
   roughnessFactor=mix(roughnessFactor,.24,wet);
   `)
   .replace('#include <opaque_fragment>',`
   vec3 nW=inverseTransformDirection(normal,viewMatrix);
   vec3 refW=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
   float graze=clamp(dot(normal,normalize(vViewPosition)),0.,1.);
   float skyVisible=smoothstep(.09,.86,refW.y+.10*grano.b)*smoothstep(.72,.99,nW.y);
   float fresnel=.14+.61*pow(1.-graze,3.);
   float nearWet=1.-smoothstep(10.,85.,length(vViewPosition));
   outgoingLight+=uCielo*skyVisible*wet*nearWet*fresnel*.63;
   #include <opaque_fragment>`)
 }
 return mat
}
// Campo repetible de cantos redondeados, sin dibujar tabicas que no se han medido.
export function canto(){
 let seed=195307
 const r=()=> (seed=seed*16807%2147483647)/2147483647,n=512,nx=19,ny=15
 const pts=Array.from({length:nx*ny},()=>[.12+r()*.76,.12+r()*.76,132+r()*69,5+r()*34])
 const raw=new Uint8ClampedArray(n*n*4)
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){
   const x=i*nx/n,y=j*ny/n,l=(j*n+i)*4
   let first=99,second=99,id
   for(let b=(y|0)-1;b<=(y|0)+1;b++)for(let a=(x|0)-1;a<=(x|0)+1;a++){
    const p=pts[((b+ny)%ny)*nx+((a+nx)%nx)],dx=x-a-p[0],dy=y-b-p[1]
    let q=dx*dx+dy*dy
    if(q<first){second=first;first=q;id=p}
    else if(q<second)second=q
   }
   const edge=Math.min(1,Math.max(0,(Math.sqrt(second)-Math.sqrt(first)-.033-first*.165)*6.75))
   const stone=edge*edge*(3-2*edge),tooth=(r()-.5)*36
   const c=79+(id[2]-79)*stone-23*first*stone+tooth
   raw[l]=c+id[3]*.47*stone;raw[l+1]=c-2;raw[l+2]=c-id[3]*.64*stone-6;raw[l+3]=255
 }
 const tx=new T.DataTexture(new Uint8Array(raw.buffer),n,n)
 tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.colorSpace=T.SRGBColorSpace
 tx.magFilter=T.LinearFilter;tx.minFilter=T.LinearMipmapLinearFilter;tx.generateMipmaps=true;tx.anisotropy=4;tx.needsUpdate=true
 return tx
}
