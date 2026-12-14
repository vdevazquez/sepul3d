// Personas que esperan en el Trigo. Se acuerdan de su pan, no del pleito.
// El historial solo contiene claves. Cada frase leída procede del texto local.
import voces from './voces.json' with {type:'json'}
const {personas,hornadas}=voces
export const deFila=id=>typeof id==='string'&&/^fila[0-6]$/.test(id)
export const turnoPan=s=>s.resolucion==='abierta'&&!s.pacto&&s.dia>1?'demora':
 s.reparacionTardia&&s.diaDevolucionTardia!=null&&s.dia>s.diaDevolucionTardia?'recuperacion':s.resolucion
export function replica(id,turno){
 if(!deFila(id)||typeof turno!=='string'||!Object.hasOwn(hornadas,turno))return
 const i=Number(id.at(-1)),linea=hornadas[turno][i]
 if(!linea)return
 const [saludo,pregunta,respuesta]=linea
 return {id,turno,...personas[i],saludo,pregunta,respuesta}
}
export function oyente(s,id,abierto){
 if(!abierto||s.escena!=='calle')return
 const r=replica(id,turnoPan(s))
 if(!r)return
 return {...r,anotada:s.historial.some(x=>x?.accion==='escuchar'&&x.id===id&&x.hornada===r.turno)}
}
export function recuerdosFila(s){
 const voces=[],hoy=turnoPan(s)
 let escuchado=false
 for(const r of s.historial){
  if(r?.accion!=='escuchar')continue
  const v=replica(r.id,r.hornada)
  if(!v)continue
  voces.push(v.nombre+' · «'+v.respuesta+'»')
  if(r.hornada===hoy)escuchado=true
 }
 return {voces,escuchado}
}
export function filaValida(s){
 const anotadas=new Set()
 for(const x of s.historial){
  if(x?.accion!=='escuchar'&&!deFila(x?.id))continue
  if(x?.accion!=='escuchar'||!replica(x.id,x.hornada)||!Number.isSafeInteger(x.dia)||
     x.dia<1||x.dia>s.dia||!Number.isFinite(x.minuto)||x.minuto<0||x.minuto>=1440)return false
  const clave=x.id+'/'+x.hornada
  if(anotadas.has(clave))return false
  anotadas.add(clave)
 }
 return true
}
