import * as T from 'three'
import {landscape} from './paisaje.js'
import {flight} from './vuelo.js'
import {visibilidad} from './visibilidad.js'
import {edificiosListos,totalModelos} from './modelos.js'
import {imagenes} from './mirador.js'
import {comenzar} from './visita.js'
async function abrir(){
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(56,innerWidth/innerHeight,.052,740)
 const renderer=new T.WebGLRenderer({canvas:document.querySelector('#view'),antialias:!new URLSearchParams(location.search).has('sinMSAA'),alpha:false,powerPreference:'high-performance'})
 const filtro=visibilidad(renderer,scene,cam),light=landscape(scene,renderer),capas=flight(scene)
 const stage={scene,renderer,cam,light,filtro,flight:capas}
 let n=0
 const cargar=async tarea=>{
  const r=await tarea
  document.querySelector('#avance').value=++n/totalModelos
  document.querySelector('#paso').textContent='Edificios · '+n+' de '+totalModelos+' conjuntos'
  return r
 }
 const fallos=(await Promise.all(edificiosListos.map(cargar))).filter(x=>x!=null)
 await imagenes()
 document.querySelector('#paso').textContent='Preparando las texturas y la luz'
 const api=comenzar(stage)
 api.abrir()
 document.querySelector('#esperar').hidden=true
 if(fallos.length)api.avisar('Faltan '+fallos.length+' conjuntos. Se han conservado los volúmenes de referencia.')
}
requestAnimationFrame(()=>requestAnimationFrame(()=>abrir().catch(error=>{
 const s=document.querySelector('#paso')
 s.textContent='No se pudo iniciar la visita. Comprueba WebGL 2 y vuelve a abrir el archivo. '+error.message
 console.error(error)
})))
