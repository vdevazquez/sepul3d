import {canaleta} from '../Arte/Subida/Frentes/Bordes/Pavimento/canaleta.js'
import lf from '../Arte/Precision/Fueros/LF01.json' with {type:'json'}
import lateral from '../Arte/Precision/Fueros/LF02.json' with {type:'json'}
import calzada from '../Arte/Calzada/BA01.json' with {type:'json'}
import franja from '../Arte/Calzada/BA02.json' with {type:'json'}
import {composicion,transicion} from './mezcla.js'
import {uvBanda} from '../Arte/Precision/Fueros/banda.js'
import {mojado,canto} from './humedad.js'
import {sueloJardin} from '../Arte/Precision/Paso591/jardin.js'
import extra from './firme-subida.json' with {type:'json'}
import * as T from 'three'
import {superficie} from './tramado.js'
import {superficieLosa} from './losas.js'
import {superficiePlaza} from './adoquin.js'
import plaza from '../Arte/Geometria/firmes.json' with {type:'json'}
const tramos=plaza.concat(extra,lf)
// Apariencia sintética según familia de piezas observada, sin atribuir medidas exactas a las juntas.
function paño(tipo){
 if(tipo==='empedrado_irregular')return canto()
 let seed=2041
 function azar(){seed=seed*16807%2147483647;return seed/2147483647}
 const canvas=document.createElement('canvas'),n=512,c=canvas.getContext('2d')
 canvas.width=canvas.height=n
 const losa=tipo==='losa_clara',rough=tipo==='adoquin_azogue',columns=losa?5:rough?13:10,rows=losa?8:rough?18:17
 c.fillStyle=losa?'#827566':'#3e4242';c.fillRect(0,0,n,n)
 const step=n/columns,h=n/rows
 for(let j=0;j<rows;j++){
   let l=-(j%2)*step/2
   for(let i=0;i<columns+1;i++){
    const width=step*(1+(azar()-.5)*(rough?.43:.13))
    const b=(losa?175:rough?112:102)+(azar()-.5)*(rough?37:23)
    for(const dx of [-n,0,n]){
     const x=l+dx+1.1,y=j*h+1
     c.fillStyle='rgb('+(b+(losa?14:3))+','+(b+(losa?7:2))+','+(b+(losa?-5:1))+')'
     c.beginPath();c.roundRect(x,y,width-1.6,h-1.7,rough?3:1.75);c.fill()
     c.strokeStyle='rgba(245,231,211,.4)';c.lineWidth=.85;c.beginPath();c.moveTo(x+2,y+h-4);c.lineTo(x+1,y+1.1);c.lineTo(x+width-4,y+1.1);c.stroke()
    }
    l+=width
   }
 }
 const data=c.getImageData(0,0,n,n)
 for(let i=0;i<data.data.length;i+=4){
  const u=(azar()+azar()-1)*35
  for(let j=0;j<3;j++)data.data[i+j]+=u
 }
 c.putImageData(data,0,0)
 const map=new T.CanvasTexture(canvas);map.wrapS=map.wrapT=T.RepeatWrapping;map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;return map
}
function pavimento(ao,{w,h,color,relieve,escala=.006},repetir=false){
 const mapa=(a,albedo=false)=>{
  const m=new T.DataTexture(a,w,h)
  if(repetir)m.wrapS=m.wrapT=T.RepeatWrapping
  m.flipY=true;m.anisotropy=4;m.generateMipmaps=true
  m.minFilter=T.LinearMipmapLinearFilter;m.magFilter=T.LinearFilter
  if(albedo)m.colorSpace=T.SRGBColorSpace
  m.needsUpdate=true
  return m
 }
 const detalle=mapa(relieve)
 return mojado(new T.MeshStandardMaterial({map:mapa(color,true),aoMap:ao,
  bumpMap:detalle,bumpScale:escala,roughnessMap:detalle,roughness:1,metalness:0,
  polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2}))
}
export function firmes(scene,ao){
 const group=new T.Group(),tiles={}
 for(const tramo of tramos){
   const {tipo,id}=tramo
   const geo=superficie(tramo)
   if(id==='LF01')uvBanda(geo,tramo.eje,tramo.periodo,tramo.origen_uv)
   const piedra=id==='P01'||id==='P05'
   const clave=id==='T01'||id==='ES01'?id:piedra?'P01+05':tipo
   if(id==='T01')tiles[clave]=pavimento(ao,superficieLosa())
   if(piedra&&!tiles[clave])tiles[clave]=pavimento(ao,superficiePlaza(),true)
   if(!tiles[clave]){
    const map=paño(tipo),material=new T.MeshStandardMaterial({map,aoMap:ao,roughness:.66,metalness:.015,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2})
    material.bumpMap=map;material.bumpScale=tipo==='losa_clara'?.004:tipo==='empedrado_irregular'?.020:.012
    tiles[clave]=mojado(material)
   }
   if(id==='ES01')canaleta(T,geo,tiles[clave])
   const tile=new T.Mesh(geo,tiles[clave]);tile.name='Firme_'+id;tile.receiveShadow=true;tile.userData.fija='firme';group.add(tile)
 }
 group.add(sueloJardin(T,superficie,ao))
 // El tono se extingue hacia el límite de lectura de la ortofoto. Se mantiene
 // el terreno bajo la banda y su sonido, sin atribuirle un adoquinado.
 const intermedio=pavimento(ao,composicion(),true)
 const asfalto=pavimento(ao,composicion('calzada'),true)
 for(const t of [lateral,calzada,franja]){
  const m=t.tipo==='calzada'?asfalto:intermedio,g=superficie(t)
  transicion(T,g,m,t)
  const margen=new T.Mesh(g,m)
  margen.receiveShadow=true;margen.name='Firme_'+t.id;margen.userData.fija='firme'
  group.add(margen)
 }
 scene.add(group)
 return v=>group.visible=v
}
export const sobreAdoquin=p=>tramos.some(({puntos:q})=>{
 let inside=false
 for(let i=0,j=q.length-1;i<q.length;j=i++){
   const [x,y]=q[i],[u,v]=q[j]
   if((y>p[1])!==(v>p[1])&&p[0]<(u-x)*(p[1]-y)/(v-y)+x)inside=!inside
 }
 return inside
})
