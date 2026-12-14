import partes from '../BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json' with {type:'json'}
import registro from './registro.json' with {type:'json'}
import {geografica} from './direccion.js'
export const {estados,registro_sha256,filas,vias}=registro
export const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim()
export const codigo=(n,k=4)=>String(n).padStart(k,'0')
export const limitar=(t,min,max)=>Math.max(min,Math.min(max,t))
const etiquetas={
 'F0540-00-010':'Castillo regidor reloj',
 'F0551-00-001':'Ayuntamiento Casa consistorial',
 'F0591-00-004':'Puerta del Azogue Ecce Homo arco',
 'F0591-00-001':'Puerta del Azogue Ecce Homo arco'
}
const etiquetasParte={534:'Teatro Bretón',535:'Teatro Bretón',537:'Teatro Bretón',
  539:'Castillo cárcel',542:'Cárcel',590:'Fuente',586:'Museo de los Fueros',
  394:'Iglesia El Salvador',395:'Iglesia El Salvador',396:'Iglesia El Salvador'}
export const grupos=['Todos los tramos','Aproximados','Pendientes','Con vista','Por fotografiar','Con apunte']
export function visible(f,g,notas){
 return !g||g===1&&f.estado===1||g===2&&!f.estado||g===3&&f.cams.length>0||g===4&&f.toma||g===5&&notas.has(f.id)
}
export function fichas(){
 return filas.map(([parte,j,h,calle,estado,az,ma,mb,la,lb,cams=[],toma=null,d=null],idx)=>{
   const [plantas,anillos]=partes[parte],ar=anillos[j]
   const A=ar[h],B=ar[(h+1)%ar.length],p=A.map((v,k)=>(v+B[k])/2)
   const id='F'+codigo(parte)+'-'+codigo(j,2)+'-'+codigo(h,3)
   const via=vias[calle],largo=Math.hypot(B[0]-A[0],B[1]-A[1])
   const claves=norm([via,etiquetas[id]||'',etiquetasParte[parte]||'',id,'parte '+codigo(parte),d?.[4]||''].join(' '))
   const cota=v=>v==null?null:(v+90000)/100
   return {id,parte,idx,plantas,estado,via,A,B,p,largo,az,claves,cams,d,base:[cota(ma),cota(mb)],suelo:[cota(la),cota(lb)],
     toma:toma&&{p:[toma[0]/100,toma[1]/100],az:toma[2]}}
 })
}
export function buscar(q,lista){
 const s=norm(q).replace(/parte[_ ]*/,'').replace(/^(?:nº|#)\s*/,'')
 if(/^\d{1,4}$/.test(s))return lista.filter(d=>d.parte===+s)
 if(!s)return lista
 const bits=s.split(/\s+/)
 return lista.filter(d=>bits.every(x=>d.claves.includes(x)))
}
export function cerca(p,lista,lim=1e9){
 let best,mejor=lim**2
 for(const d of lista){
  const [x,y]=d.A,a=d.B[0]-x,b=d.B[1]-y
  const t=limitar(((p[0]-x)*a+(p[1]-y)*b)/(a*a+b*b),0,1)
  const l=(x+t*a-p[0])**2+(y+t*b-p[1])**2
  if(l<mejor){mejor=l;best=d}
 }
 return best
}
export function situar(p){
 const [latitud,longitud]=geografica(p)
 return {E:+(437250+p[0]).toFixed(2),N:+(4572050+p[1]).toFixed(2),latitud:+latitud.toFixed(7),longitud:+longitud.toFixed(7)}
}
export function exportar(lista,notas,actual){
 const q=lista.filter(d=>notas.has(d.id)||d===actual)
 return {
  titulo:'Sepúlveda de hoy · Fichas de calle',
  version:1,registro_sha256,coordenadas:'ETRS89 / UTM 30N EPSG:25830 en metros. Latitud y longitud geográficas ETRS89 EPSG:4258 en grados decimales.',
  advertencia:'Las calles son candidatas y los puntos de toma son orientativos. Verificar los lugares accesibles desde vía pública. Las anotaciones no validan por sí solas el modelo.',
  fuentes:'Dirección General del Catastro 40227, derivado sin carácter oficial. © OpenStreetMap contributors ODbL 1.0. MDT05 y LiDAR-PNOA-cob3 2022-2025 CC-BY 4.0 scne.es IGN · © Junta de Castilla y León / ITACyL · Cartografía disponible gratuitamente en www.jcyl.es',
  tramos:q.map(d=>({
   id:d.id,via_candidata:d.via,estado_inventario:estados[d.estado],ancho_en_planta_m:+d.largo.toFixed(3),
   azimut_exterior_grados:d.az,inicio:situar(d.A),fin:situar(d.B),media_arista:situar(d.p),
   cota_MDT05_m:d.base,cota_ensayo2025_m:d.suelo,
   punto_sugerido:d.toma&&{...situar(d.toma.p),azimut_hacia_frente:d.toma.az},
   vistas:d.cams,pendiente:d.d?.[8]||'Levantamiento y contraste lateral',apunte: notas.get(d.id)||''
  }))
 }
}
export {partes}
