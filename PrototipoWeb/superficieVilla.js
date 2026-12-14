import * as T from 'three'
import {enlucido,asfalto,peto,pretil,arido,escarpe,barro,revoco,silleria,loseta,empedrado,rodadura,pradera} from '../Arte/Villa/Texturas/muestras.mjs'
import {texturasLigeras} from './calidad.js'
const almacen=new Map()
export function tejido(tipo){
 if(almacen.has(tipo))return almacen.get(tipo)
 if(tipo==='Sillería fina'){
  const base=tejido('Sillería')
  const otro={...base,map:base.map.clone(),relieve:base.relieve.clone()}
  for(const t of [otro.map,otro.relieve])t.repeat.multiplyScalar(.311/.25)
  almacen.set(tipo,otro)
  return otro
 }
 const preparar=tipo==='Enlucido de nave'?enlucido:tipo==='Asfalto'?asfalto:tipo==='Peto de patio'?peto:tipo==='Cal de pretil'?pretil:tipo==='Árido lavado'?arido:tipo==='Escarpe'?escarpe:tipo==='Firme claro'?rodadura:tipo==='Parterre'?pradera:tipo==='Adoquín de Campo'?loseta:tipo==='Patio del ábside'?empedrado:tipo==='Sillería'?silleria:tipo==='Teja'?barro:revoco
 const m=preparar(texturasLigeras?384:768)
 function crear(c){
   const t=new T.DataTexture(new Uint8Array(c.buffer,c.byteOffset,c.byteLength),m.n,m.n)
   t.wrapS=t.wrapT=T.RepeatWrapping
   t.repeat.set(1/m.x,1/m.y)
   // glTF expresa 1 - V en el eje vertical. Compensar el metro ya restado
   // antes de aplicar el periodo real para no repetir la albardilla al pie.
   if(tipo==='Enlucido de nave'||tipo==='Cal de pretil'||tipo==='Peto de patio')t.offset.y=1-1/m.y
   t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=4
   t.generateMipmaps=true;t.needsUpdate=true
   return t
 }
 const salida={map:crear(m.color),relieve:crear(m.relieve),distancia:m.distancia,media:m.media}
 almacen.set(tipo,salida)
 return salida
}
export function superficieVilla(mat,tipo){
 if(!['Enlucido de nave','Asfalto','Peto de patio','Cal de pretil','Árido lavado','Revoco','Firme claro','Parterre','Teja','Sillería','Sillería fina','Adoquín de Campo','Patio del ábside'].includes(tipo))return false
 const t=tejido(tipo)
 if(tipo==='Asfalto'||tipo==='Árido lavado'||tipo==='Adoquín de Campo'||tipo==='Patio del ábside'||tipo==='Parterre'||tipo==='Firme claro'){
   mat.polygonOffset=true;mat.polygonOffsetFactor=-1;mat.polygonOffsetUnits=-2
 }
 mat.map=t.map;mat.bumpMap=t.relieve;mat.roughnessMap=t.relieve;mat.bumpScale=t.distancia*.79
 mat.color.multiplyScalar(1/t.media);mat.roughness=1
 return true
}
