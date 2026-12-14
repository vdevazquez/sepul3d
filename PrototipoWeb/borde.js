import bajo18 from '../Arte/Referencias/Sur18/Pie0762.json' with {type:'json'}
// La marcha y el dibujo comparten malla salvo los cinco cantos de la Subida.
import consistorio from '../Arte/Trigo/Firme/Pie0551.json' with {type:'json'}
import superior from '../Arte/Subida/Planeamiento/Perfil_2.json' with {type:'json'}
import relieve from '../Arte/Subida/Tabicas/Visible.json' with {type:'json'}
import {superficieTabicas} from '../Arte/Subida/Tabicas/tabicas.js'
import levante from '../Arte/Subida/Frentes/Bordes/Pavimento/AccesoEste/Rasante_estudio.json' with {type:'json'}
import encaje from '../Arte/Subida/Frentes/Bordes/Pavimento/AccesoEste/Encaje_estudio.json' with {type:'json'}
import pretilFernan from '../Arte/Referencias/Fernan/Pie0571.json' with {type:'json'}
import umbralCorral from '../Arte/Geometria/Portales/Corral/Pie0556.json' with {type:'json'}
import codo from '../Arte/Subida/Pie0530B.json' with {type:'json'}
import desembarco from '../Arte/Subida/Desembarco.json' with {type:'json'}
import pie from '../Arte/Nube/Pie0584.json' with {type:'json'}
import jamba from '../Arte/Precision/Paso591/Pie0591.json' with {type:'json'}
import fueros from '../Arte/Precision/Fueros/PieFueros.json' with {type:'json'}
import esquinaAzogue from '../Arte/Precision/PieAzogue/Pie0583.json' with {type:'json'}
import terraza from '../Arte/Precision/Terraza/Pie0817.json' with {type:'json'}
import pretil from '../Arte/Subida/PiePretil.json' with {type:'json'}
import raw from '../Arte/Nube/Borde.json' with {type:'json'}
import surAlfonso from '../Arte/Villa/Pares/Topografia.json' with {type:'json'}
import superficie from '../Arte/Villa/Ortigales/Topografia.json' with {type:'json'}
import {decompress} from 'fzstd'
export const usarNube=typeof location==='undefined'||!new URLSearchParams(location.search).has('mdt05')
export const usarTabicas=usarNube&&(typeof location==='undefined'||!new URLSearchParams(location.search).has('perfilContinuo'))
const piezas=[raw,pie,codo,desembarco,terraza,pretil,consistorio,superior,esquinaAzogue,jamba,fueros,levante,encaje,pretilFernan,umbralCorral,bajo18]
export const ortigales=usarNube&&(typeof location==='undefined'||!/(?:^|[?&])(?:entorno05|sinOrtigales)(?:[=&]|$)/.test(location.search))
if(ortigales)for(const {lienzo:s}of [superficie,surAlfonso]){
 const q=Uint8Array.fromBase64?Uint8Array.fromBase64(s):Uint8Array.from(atob(s),x=>x.charCodeAt(0))
 const datos=JSON.parse(new TextDecoder().decode(decompress(q)))
 if(datos.triangulos.length!==datos.franjas.length)throw Error('Falta una sección de Ortigales')
 piezas.push(datos)
}
export const bordeCells=new Set(usarNube?piezas.flatMap(p=>p.celdas.map(([i,j])=>i*1000+j)):[])
if(usarNube&&bordeCells.size!==piezas.reduce((n,z)=>n+z.celdas.length,0))throw Error('Se solapan dos superficies de suelo')
function agrupar(zonas){
 const caras=[],vertices=[]
 for(const zona of zonas){
  const first=vertices.length
  caras.push(...zona.triangulos.map(([a,b,c,t])=>[a+first,b+first,c+first,t]))
  vertices.push(...zona.vertices.map(p=>p.map(Math.fround)))
 }
 return [caras,vertices]
}
const codigo=({celdas})=>celdas.map(([i,j])=>i*1000+j).sort((a,b)=>a-b).join(' ')
if(codigo(relieve)!==codigo(superior))throw Error('Se ha desplazado el límite de las tabicas')
const marcha=agrupar(piezas)
export const [marchaFaces,marchaVertices]=marcha
export const [bordeFaces,bordeVertices]=usarTabicas?agrupar(piezas.map(z=>z===superior?relieve:z)):marcha
const enTabica=superficieTabicas(relieve,usarTabicas)
const xmin=Math.min(...marchaVertices.map(v=>v[0])),xmax=Math.max(...marchaVertices.map(v=>v[0]))
const ymin=Math.min(...marchaVertices.map(v=>v[1])),ymax=Math.max(...marchaVertices.map(v=>v[1]))
const buckets=new Map()
const address=(x,y)=>(Math.floor((152.5-y)*2)*1000+Math.floor((152.5+x)*2))
if(usarNube)for(const [i,j,k] of marchaFaces){
 const [a,b,c]=[marchaVertices[i],marchaVertices[j],marchaVertices[k]]
 const [x,y,z]=a,u=b[0]-x,v=b[1]-y,w=c[0]-x,r=c[1]-y,D=u*r-v*w
 const entry=[x,y,z,b[2]-z,c[2]-z,r/D,-w/D,-v/D,u/D]
 let lo=address(Math.min(x,b[0],c[0]),Math.max(y,b[1],c[1]))
 let hi=address(Math.max(x,b[0],c[0]),Math.min(y,b[1],c[1]))
 for(let m=Math.floor(lo/1000);m<=Math.floor(hi/1000);m++)for(let n=lo%1000;n<=hi%1000;n++){
   const h=m*1000+n
   if(!bordeCells.has(h))continue
   if(!buckets.has(h))buckets.set(h,[])
   buckets.get(h).push(entry)
 }
}
export function bordeZ(x,y){
 if(!usarNube||x<xmin||x>xmax||y<ymin||y>ymax)return
 const bin=buckets.get(address(x,y))
 if(!bin)return
 for(const [x0,y0,z0,bz,cz,ux,uy,vx,vy] of bin){
   const dx=x-x0,dy=y-y0,u=ux*dx+uy*dy,v=vx*dx+vy*dy
   if(u>=-1e-8&&v>=-1e-8&&u+v<=1.00000001)return z0+u*bz+v*cz
 }
}
// La raíz del cuerpo y la cámara conservan la rasante transitable.
// Para un apoyo en el canto compartido se usa la cara alta de la piedra.
export function bordeApoyo(x,y){
 return enTabica(x,y)??bordeZ(x,y)
}
