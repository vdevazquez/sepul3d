// Plano de conversación. Partimos de la cámara jugable, ya libre de muros.
// No desplazar la lente ni escribir en la partida. Se modifica la dirección
// del objetivo y la proyección para encuadrar la zona que deja libre el texto.
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x))
const curva=u=>u*u*(3-2*u)
const historial=new WeakMap()
function cuerpo(o,h=1.28){
 const v=o.getWorldPosition(o.position.clone())
 v.y+=h
 return v
}
function calcular(escena,id,estado,panel){
 const {cam,nodes,opt}=escena
 const otro=nodes[id],elvira=nodes.elvira
 if(!otro?.visible||!otro.getObjectByName('Cabeza y tocado'))return null
 const suave=opt.gentle
 const [ancho,alto]=[innerWidth,innerHeight]
 const abajo=panel.width>ancho*.73&&panel.top>alto*.24
 const w=abajo?ancho:panel.left,h=abajo?panel.top:alto
 if(w<180||h<125)return null
 const punto=cuerpo(otro,1.30),ojos=cuerpo(otro,1.59)
 const distancia=cam.position.distanceTo(punto)
 if(distancia<.42)return null
 const pareja=elvira?.visible&&cam.position.distanceTo(elvira.position)>1.65&&!opt.eye
 const foco=punto.clone()
 if(pareja)foco.lerp(cuerpo(elvira,1.30),.39)
 // Medir la extensión horizontal en perspectiva. En una calle muy estrecha
 // manda la persona a la que se pregunta, incluso si la arriera sale de plano.
 const aux=cam.clone()
 aux.lookAt(foco)
 aux.updateMatrixWorld()
 const cone=Math.tan(cam.fov*Math.PI/360)
 const cajon=Math.max(Math.abs(ojos.clone().project(aux).x),pareja?Math.abs(cuerpo(elvira).project(aux).x):0)
 const maximo=suave?1.18:opt.eye?1.24:2.33
 const tamano=2*Math.min(distancia,cam.position.distanceTo(foco))*cone*(h/alto)/2.19
 const zoom=clamp(Math.min(tamano,.65*(w/ancho)/Math.max(cajon,.02)),1,maximo)
 const giro=cam.quaternion.angleTo(aux.quaternion)
 const duracion=Math.max(suave?.73:.51,giro/(suave?1.4:2.9))
 return {id,foco,zoom,x:(ancho-w)*.5,y:(alto-h)*.5,duracion,ancho,alto}
}
const sinCambios=()=>{}
export function encuadrar(escena,menu){
 const estado=escena.actuacion
 if(!estado)return sinCambios
 const {cam}=escena
 const id=menu==='talk'?estado.dialogo:null
 let p=historial.get(estado)
 if(!p&&!id)return sinCambios
 const [ancho,alto]=[innerWidth,innerHeight]
 const antes=p?.actual
 if(id&&(!p||id!==p.meta?.id||p.meta.ancho!==ancho||p.meta.alto!==alto)){
  const panel=document.getElementById('sheet').getBoundingClientRect()
  const meta=calcular(escena,id,estado,panel)
  if(meta){
    p={inicio:estado.reloj-estado.segundos,meta,antes}
    historial.set(estado,p)
  }
 }
 if(!p)return sinCambios
 if(!id&&p.meta){
   if(menu&&menu!=='pick'||escena.porte){
     historial.delete(estado);return sinCambios
   }
   p={inicio:estado.reloj,meta:null,antes}
   historial.set(estado,p)
 }
 const duracion=p.meta?.duracion??(escena.opt.gentle?.45:.31)
 const u=curva(clamp((estado.reloj-p.inicio)/duracion,0,1))
 if(u>=1&&!p.meta){historial.delete(estado);return sinCambios}
 const origen=cam.quaternion.clone(),proyeccion=cam.zoom
 const inicial=p.antes??{x:0,y:0,zoom:1,q:origen}
 const meta=p.meta??{x:0,y:0,zoom:1}
 if(p.meta)cam.lookAt(meta.foco)
 const objetivo=cam.quaternion.clone()
 const lerp=k=>inicial[k]+(meta[k]-inicial[k])*u
 const actual=p.actual={x:lerp('x'),y:lerp('y'),zoom:lerp('zoom'),
    q:inicial.q.clone().slerp(objetivo,u)}
 cam.quaternion.copy(actual.q)
 cam.zoom=actual.zoom
 cam.setViewOffset(ancho,alto,actual.x,actual.y,ancho,alto)
 cam.updateMatrixWorld()
 return ()=>{
  cam.zoom=proyeccion
  cam.quaternion.copy(origen)
  cam.clearViewOffset()
  cam.updateMatrixWorld()
 }
}
