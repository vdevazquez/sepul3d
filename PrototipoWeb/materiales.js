import {canales,vestir} from './canales.js'
import {superficieVilla,tejido} from './superficieVilla.js'
import alzados from '../Arte/Villa/Exterior/Alzados.json' with {type:'json'}
const nuevos=new Set(alzados.map(q=>q.lote))
// Grano de acabado del ensayo. La lectura de juntas, huecos y materiales procede de cada glTF.
// Las muestras de color son lineales, el tamaño del poro y la veta son aproximaciones.
import * as T from 'three'
import {sobreFachada} from '../Arte/Geometria/Castillo/Materiales/paramento.js'
import {texturasLigeras} from './calidad.js'
import {sobreMuro} from '../Arte/Geometria/Barbacana/Muro/paramento.js'
import {mampuesto,paramento} from './paramentos.js'
import {vidriera} from './vidrios.js'
import baked from '../Arte/Luz/Oclusion.json' with {type:'json'}
const made=new Map()
function detail(kind){
 if(made.has(kind))return made.get(kind)
 const wood=kind==='Madera',canvas=kind==='Lona'||kind==='Tela',stone=kind==='Piedra'
 const n=256,col=new Uint8Array(4*n*n),hg=new Uint8Array(4*n*n)
 let seed=3412
 function rand(){return (seed=seed*16807%2147483647)/2147483647}
 const layers=new Map()
 for(const size of [4,8,16,32,64,128]){
  const block=new Float32Array(size*size)
  for(let i=0;i<block.length;i++)block[i]=rand()-.5
  layers.set(size,block)
 }
 function noise(x,y,scale){
  const k=layers.get(scale),mask=scale-1
  let a=Math.floor(x*scale),b=Math.floor(y*scale),u=x*scale-a,v=y*scale-b
  u=u*u*(3-2*u);v=v*v*(3-2*v)
  let c=(a+1)&mask,d=(b+1)&mask
  a&=mask;b&=mask
  return ((1-u)*k[b*scale+a]+u*k[b*scale+c])*(1-v)+v*((1-u)*k[d*scale+a]+u*k[d*scale+c])
 }
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const i=(y*n+x)*4,u=x/n,v=y/n
  const large=noise(u,v,4)*.68+noise(u,v,8)*.49+noise(u,v,16)*.33
  const speck=noise(u,v,64)*.69+noise(u,v,128)*.52+rand()*.48-.24
  let b=large*.55+speck*.62
  if(wood)b=.42*large+.29*speck+.27*Math.sin(440*u+17*large+4*noise(u*2,v,4))+.18*Math.sin(816.814*u+18*large)
  if(stone)b+=noise(u,v,32)*.49-(rand()>.976?.66:0)
  if(canvas)b=.28*b+.23*Math.cos(Math.PI*.5*x)*Math.sin(Math.PI*.5*y)
  const l=Math.max(138,Math.min(255,235+b*(wood?82:64)))
  col[i]=l;col[i+1]=Math.min(255,l-large*7);col[i+2]=Math.min(255,l-large*14);col[i+3]=255
  hg[i]=hg[i+1]=hg[i+2]=Math.max(0,Math.min(255,130+112*b));hg[i+3]=255
 }
 function texture(bytes){
  const o=new T.DataTexture(bytes,n,n)
  o.wrapS=o.wrapT=T.RepeatWrapping;o.generateMipmaps=true
  o.magFilter=T.LinearFilter;o.minFilter=T.LinearMipmapLinearFilter
  o.repeat.setScalar(stone?.86:wood?1.26:1.55)
  o.needsUpdate=true
  return o
 }
 const result=[texture(col),texture(hg)]
 made.set(kind,result)
 return result
}
export function superficie(m){
 const mat=m.material,key=mat.name,kind=key.split(' · ')[0],attr=m.geometry.attributes
 if(!baked[key]||!attr.color)return
 const barro=kind==='Teja'?canales(m):null
 const factor=atob(baked[key]),rgb=attr.color
 if(factor.length!==rgb.count){console.warn('Oclusión antigua para '+key);return}
 for(let i=0;i<rgb.count;i++){
   const k=.29+.71*factor.charCodeAt(i)/255
   rgb.setXYZ(i,rgb.getX(i)*k,rgb.getY(i)*k,rgb.getZ(i)*k)
 }
 rgb.needsUpdate=true;m.userData.ao=factor.length
 const fuera=nuevos.has(key.split(' · ')[1])
 if(fuera&&['Asfalto','Árido lavado','Adoquín de Campo','Patio del ábside','Firme claro','Parterre','Bordillo claro','Borde de cruz','Cruz de la plaza'].includes(kind)){
   m.userData.fija='firme';m.castShadow=false
   if(kind==='Cruz de la plaza'||kind==='Borde de cruz'||kind==='Bordillo claro'){
      mat.polygonOffset=true;mat.polygonOffsetFactor=-1
      mat.polygonOffsetUnits=kind==='Borde de cruz'?-4:-6
      const [color,h]=detail('Piedra')
      mat.map=color;mat.bumpMap=h;mat.bumpScale=.011
      return
   }
 }
 if(kind==='Seto'){
   const [c,h]=detail('Piedra')
   mat.map=c;mat.bumpMap=h;mat.bumpScale=.064;mat.roughness=.91
   return
 }
 if(attr.uv&&sobreFachada(T,mat,texturasLigeras))return
 if(!(fuera&&attr.uv&&superficieVilla(mat,kind))&&attr.uv&&['Piedra','Teja','Madera','Tela','Lona','Residuo de altura'].includes(kind)){
  const [col,h]=detail(kind)
  mat.map=col;mat.bumpMap=h;mat.bumpScale=kind==='Piedra'?.016:.006
  if(barro?.paños)vestir(mat,tejido('Teja'))
  mat.roughness=kind==='Madera'?.71:.88
 }
 const roca=kind==='Mampostería'||kind==='Mampostería clara'
 if(roca&&attr.uv&&sobreMuro(T,mat))return
 if(roca&&attr.uv)mampuesto(mat,kind==='Mampostería clara')
 if(kind==='Piedra'||roca||kind==='Revoco'||kind.startsWith('Sillería'))paramento(mat,fuera)
 if(kind==='Cristal'&&!vidriera(m)){
  mat.roughness=.25
  // Reflexión difusa de cielo. Conserva el brillo diurno de la iluminación local.
  mat.onBeforeCompile=shader=>{
   shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
    float facing=clamp(dot(normal,normalize(vViewPosition)),0.,1.);
    vec3 mirrored=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
    vec3 skyColour=mix(vec3(.29,.24,.21),vec3(.39,.66,.85),smoothstep(.0,.39,mirrored.y));
    outgoingLight+=skyColour*min(1.,.04+.48*(reflectedLight.indirectDiffuse.r+reflectedLight.indirectDiffuse.g)*4.)*(.44+pow(1.-facing,3.))*.45;
    #include <opaque_fragment>`)
  }
 }
}
