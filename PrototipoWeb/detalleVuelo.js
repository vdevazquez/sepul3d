// El modelo, la selección y la cámara parada conservan las caras originales.
// En vuelo se aligeran componentes completos del glTF y teselas regulares
// sin recortes. Se guarda el perímetro fino para coser con las vecinas.
import * as T from 'three'
import {decompress} from 'fzstd'
import lote from '../Arte/Villa/Exterior/Detalle.json' with {type:'json'}
const reducidas=new WeakMap()
function reticula(g,nivel){
 const [x0,y0,w,h]=g.userData.baldosa
 const indice=(x,y)=>(y0+y)*611+x0+x
 const celda=nivel===1?2:nivel===2?4:6
 const indices=[]
 // El ancho remanente en estas teselas es par. Se evita un abanico sin área.
 if(w%2||h%2)return g.index
 for(let y=0;y<h;y+=celda)for(let x=0;x<w;x+=celda){
   const u=Math.min(w,x+celda),v=Math.min(h,y+celda)
   if(x&&y&&u<w&&v<h){
     indices.push(indice(x,y),indice(x,v),indice(u,y),indice(x,v),indice(u,v),indice(u,y));continue
   }
   const centro=indice((x+u)>>1,(y+v)>>1),b=[]
   for(let j=y;j<v;j+=x?v-y:1)b.push(indice(x,j))
   for(let i=x;i<u;i+=v===h?1:u-x)b.push(indice(i,v))
   for(let j=v;j>y;j-=u===w?1:v-y)b.push(indice(u,j))
   for(let i=u;i>x;i-=y?u-x:1)b.push(indice(i,y))
   for(let j=0;j<b.length;j++)indices.push(centro,b[j],b[(j+1)%b.length])
 }
 return new T.Uint32BufferAttribute(indices,1)
}
function simplificar(m,nivel,cache){
 const g=m.geometry
 if(g.userData.baldosa)return reticula(g,nivel)
 const meta=lote[m.material.name]
 if(!meta||!g.index||g.index.count!==3*meta[0])return g.index
 const s=meta[1]
 const bits=cache.bits??=decompress(Uint8Array.fromBase64?Uint8Array.fromBase64(s):Uint8Array.from(atob(s),c=>c.charCodeAt(0)))
 const original=g.index.array,idx=new original.constructor(original.length)
 let k=0
 for(let j=0;j<meta[0];j++){
  if(((bits[j>>2]>>((j&3)*2))&3)<nivel)continue
  idx[k++]=original[j*3];idx[k++]=original[j*3+1];idx[k++]=original[j*3+2]
 }
 if(k===original.length)return g.index
 return new T.BufferAttribute(idx.slice(0,k),1)
}
export function aDistancia(m,nivel){
 const g=m.geometry
 if(!g||!nivel||(!g.userData.baldosa&&!lote[m.material?.name]))return null
 let cache=reducidas.get(g)
 if(!cache){cache={};reducidas.set(g,cache)}
 let indice=cache[nivel]??=simplificar(m,nivel,cache)
 if(!indice||indice===g.index)return null
 const original=g.index
 g.setIndex(indice)
 return original
}
// Las teselas regulares del casco comparten las mismas posiciones, normales y UV.
// En movimiento se agrupan los índices visibles, nunca las teselas de un recorte.
// No se usa esta malla en las cotas, la selección, las sombras ni las colisiones.
const caja=new T.Box3()
export function nivelMovil(m,camara,anchoPlano){
 const g=m.geometry
 if(!g||(!g.userData.baldosa&&!lote[m.material?.name]))return 0
 if(!g.boundingBox)g.computeBoundingBox()
 if(m.userData.fija==='pared'&&camara.far<800&&!anchoPlano&&caja.copy(g.boundingBox).applyMatrix4(m.matrixWorld).distanceToPoint(camara.position)<90)return 0
 const d=anchoPlano||caja.copy(g.boundingBox).applyMatrix4(m.matrixWorld).distanceToPoint(camara.position)
 return d>211?3:d>105?2:d>55?1:0
}

export function reunirSuelo(){
 let loteCentro,escritura,material
 const visibles=[],anterior=[]
 function comenzar(){visibles.length=0;material=null}
 function añadir(m,frustum){
    if(!m.geometry.userData.baldosa||!m.matrixWorld.equals(identidad))return false
    const g=m.geometry
    if(!frustum.intersectsBox(g.boundingBox))return true
    if(!loteCentro){
        const combinado=new T.BufferGeometry()
        for(const [k,v]of Object.entries(g.attributes))combinado.setAttribute(k,v)
        escritura=new T.BufferAttribute(new Uint32Array(610*610*6),1).setUsage(T.DynamicDrawUsage)
        combinado.setIndex(escritura)
        loteCentro=new T.Mesh(combinado,m.material)
        loteCentro.name='Terreno_Centro_En_Marcha'
        loteCentro.frustumCulled=false
        loteCentro.receiveShadow=m.receiveShadow
        loteCentro.matrixAutoUpdate=false
        loteCentro.renderOrder=1
    }
    const a=loteCentro.geometry.attributes
    if(g.attributes.position!==a.position||g.attributes.normal!==a.normal||g.attributes.uv!==a.uv)return false
    if(material&&m.material!==material)return false
    material=m.material
    visibles.push(g.index)
    return true
 }
 const identidad=new T.Matrix4()
 function adjuntar(scene){
    if(!visibles.length)return
    if(visibles.length!==anterior.length||visibles.some((v,i)=>v!==anterior[i])){
      let n=0
      for(const index of visibles){
         escritura.array.set(index.array,n)
         n+=index.array.length
      }
      anterior.length=0
      anterior.push(...visibles)
      escritura.clearUpdateRanges()
      escritura.addUpdateRange(0,n)
      escritura.needsUpdate=true
      loteCentro.geometry.setDrawRange(0,n)
    }
    loteCentro.material=material
    scene.add(loteCentro)
 }
 function quitar(){
    if(loteCentro?.parent)loteCentro.removeFromParent()
 }
 return {comenzar,añadir,adjuntar,quitar}
}
