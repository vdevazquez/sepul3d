// Mapas UV individuales sobre atributos glTF. El color de vértice ya incluye
// el coeficiente RGB lineal. La oclusión ambiental puede modularlo antes.
// Cada ficha define su nombre completo, repetición, dimensiones y relieve.
import {piezas,crearMapas,fichaLigera} from './fabrica.js'

export function prepararFachadas(fichas){
 const catalogo=new Map(),memoria=new WeakMap()
 for(const {ficha,crear,ligera} of fichas){
  const k=ficha.nombre
  if(!k||catalogo.has(k)||typeof crear!=='function')throw Error('Ficha de material sin nombre único o sin generador')
  catalogo.set(k,{ficha,crear,ligera})
 }
 return function aplicar(T,material,ligero=false){
  const registro=catalogo.get(material.name)
  if(!registro)return false
  const {crear}=registro
  const ficha=ligero&&registro.ligera?registro.ligera:registro.ficha
  let cache=memoria.get(T)
  if(!cache){cache=new Map();memoria.set(T,cache)}
  if(!cache.has(ficha)){
   const [w,h]=ficha.tamano_px
   const {color,altura}=crear(ficha)
   if(color.length!==3*w*h||altura.length!==w*h)throw Error('Tamaño de mapas incorrecto para '+ficha.nombre)
   // En WebGL, RGBA para color y solo el canal R para relieve. En ambos la
   // primera fila corresponde al borde superior de la imagen, glTF v = 0.
   const rgba=new Uint8Array(4*w*h)
   for(let j=0,k=0;j<rgba.length;j+=4){
    rgba[j]=color[k++];rgba[j+1]=color[k++];rgba[j+2]=color[k++];rgba[j+3]=255
   }
   function textura(bytes,formato,nombre){
    const t=new T.DataTexture(bytes,w,h,formato,T.UnsignedByteType)
    t.name=ficha.nombre+' · '+nombre
    t.flipY=false;t.colorSpace=T.NoColorSpace
    t.wrapS=t.wrapT=ficha.repetir?T.RepeatWrapping:T.ClampToEdgeWrapping
    t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter
    t.anisotropy=4;t.generateMipmaps=true;t.needsUpdate=true
    return t
   }
   cache.set(ficha,[textura(rgba,T.RGBAFormat,'Color'),textura(altura,T.RedFormat,'Altura')])
  }
  const [color,altura]=cache.get(ficha)
  material.map=color;material.bumpMap=altura
  material.bumpScale=ficha.relieve_m;material.roughness=.9
  material.needsUpdate=true
  return true
 }
}
export const sobreFachada=prepararFachadas(piezas.map(ficha=>({ficha,crear:crearMapas,ligera:fichaLigera(ficha)})))
