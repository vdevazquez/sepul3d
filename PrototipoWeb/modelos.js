import {decompress} from 'fzstd'
import {transponer} from './columnas.js'
import {orientar} from './sectores.js'
import {lotes} from './lotes.js'
import plaza821 from '../Arte/Referencias/Plaza821_ensayo.glb'
import este834 from '../Arte/Referencias/Plaza834_ensayo.glb'
import {superficie} from './materiales.js'
import carcel from '../Arte/Geometria/Carcel_ensayo.glb'
import trigo from '../Arte/Referencias/Trigo_ensayo.glb'
import norte from '../Arte/Geometria/Norte_ensayo.glb'
import sectores from '../Arte/Villa/Casco/Casco_2025.glb'
import cubiertas from '../Arte/Villa/Casco/partes.json' with {type:'json'}
// El ensayo de poniente incluye la nave y la torre. El levante se carga aparte.
import salvador from '../Arte/Subida/Poniente/Salvador_H06.glb'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import museo from '../Arte/Referencias/Museo_ensayo.glb'
import castillo from '../Arte/Geometria/Castillo_ensayo.glb'
import puerta from '../Arte/Geometria/Azogue_ensayo.glb'
// En todo momento el origen del modelo es el original EPSG:25830 trasladado en metros.
export const piezas={carcel,821:plaza821,este834,551:trigo,817:norte,819:true,591:puerta,540:castillo,586:museo,394:salvador,395:true,396:true}
export const sustitutos={819:817,395:394,396:394}
piezas[cubiertas[0]]=sectores
for(const k of cubiertas.slice(1)){piezas[k]=true;sustitutos[k]=cubiertas[0]}
for(const {id,glb,partes} of lotes){
 const owner=partes[0]??id
 piezas[owner]=glb
 for(const i of partes.slice(1)){piezas[i]=true;sustitutos[i]=owner}
}
export const totalModelos=Object.values(piezas).filter(k=>k!==true).length
// La llegada necesita que se hayan resuelto todos los lotes del escenario.
// Cada error deja en pie su volumen de referencia y se comunica a la interfaz.
export const edificiosListos=[]
export function cargar(scene){
 const result={},loader=new GLTFLoader()
 let estacion=scene.children.length
 const verificar=new URLSearchParams(location.search).has('verificar')
 if(verificar){window.sumasGLB={};window.acabadosVilla={canales:[],casco:[]}}
 for(const [id,url] of Object.entries(piezas)){
  if(url===true)continue
  edificiosListos.push((async()=>{
  await new Promise(resolve=>setTimeout(resolve,0))
  const zip=Uint8Array.fromBase64?Uint8Array.fromBase64(url):Uint8Array.from(atob(url),x=>x.charCodeAt(0))
  const bin=transponer(decompress(zip),true).buffer
  if(verificar){
   const sum=new Uint8Array(await crypto.subtle.digest('SHA-256',bin))
   window.sumasGLB[id]=Array.from(sum,x=>x.toString(16).padStart(2,'0')).join('')
  }
  const model=await loader.parseAsync(bin,'')
   let object=model.scene
   object.traverse(m=>{
     if(!m.isMesh)return
     m.castShadow=m.receiveShadow=true;m.userData.fija='pared'
     if(url===sectores)orientar(m)
     superficie(m)
     if(verificar){
       if(m.userData.orientacion)window.acabadosVilla.casco.push(m.userData.orientacion)
       if(m.userData.canales)window.acabadosVilla.canales.push(m.userData.canales)
     }
   })
   object.visible=false;object.name='Estudio_'+id;scene.add(object)
   // Se mantiene la arquitectura delante del reparto en el orden de dibujo de sombras.
   scene.children.splice(estacion++,0,scene.children.pop());result[id]=object;window.dispatchEvent(new Event('modeloPreparado'))
  return null
  })().catch(err=>{console.warn('Se conserva la maqueta de Parte_'+id,err);return id}))
 }
 return result
}
