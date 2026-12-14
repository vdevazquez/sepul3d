import {localizacion,coordenadas} from './direccion.js'
import {fichas,grupos,visible,estados,cerca,buscar,exportar,registro_sha256,codigo} from './tramos.js'
import {planta} from './planoFrentes.js'
import tpl from './tramos.html'
import orto from '../Arte/Referencias/IGN/PNOA_2023_07_25cm.jpg'
import calles from './vistas.json' with {type:'json'}
import fotos from './vistasFoto.json' with {type:'json'}
const acciones=[...calles,...fotos],nom=n=>(Math.round(n*100)/100).toLocaleString('es-ES',{maximumFractionDigits:2})
const miles=x=>new Intl.NumberFormat('es-ES',{useGrouping:'always'}).format(x)
const linea=(a,v)=>{const p=document.createElement('p'),b=document.createElement('b');b.textContent=a+'  ';p.append(b,v);return p}
const valor=(i,t)=>i==null?'sin dato':nom(i)+' '+t
export function inventario({ver,sinJuego=false,expedita=null}={}){
 const modal=document.createElement('dialog')
 modal.id='frentes';modal.setAttribute('aria-label','Registro de fachadas de Sepúlveda')
 modal.innerHTML=tpl
 document.body.appendChild(modal)
 const $=n=>modal.querySelector('#fac'+n)
 const input=$('Buscar'),filtro=$('Filtro'),prev=$('Anterior'),next=$('Siguiente'),notas=new Map()
 const ortos={'PNOA · jul 2023':orto}
 if(expedita){
  ortos['PNOA · 2025']=expedita
  $('Credito').textContent=' El plano de 2025 procede de PNOA LiDAR, ortoimágenes expeditas, tercera cobertura 2025. CC BY 4.0 scne.es.'
 }
 const plano=planta($('Mapa'),ortos,(d,p)=>{
  if(d){elegir(d,false);return}
  aviso('Sin tramo de esta selección cerca del punto. '+coordenadas(p)+' · '+localizacion(p))
 })
 const conjunto=fichas(),porId=new Map(conjunto.map(d=>[d.id,d]))
 let actual=null,muestra=[],persona=null,origen,pendiente=false
 const frase=estados.map((x,i)=>miles(conjunto.filter(d=>d.estado===i).length)+' '+x+'s')
 $('Total').textContent=miles(conjunto.length)+' tramos · '+[frase[1],frase[0],frase[2]].join(' · ')
 if(sinJuego){$('Cerrar').hidden=true;$('Inicio').textContent='Trigo'}
 for(const [i,t] of grupos.entries())filtro.add(new Option(t,i))
 const aviso=m=>$('Aviso').textContent=m
 function fijar(){
  if(!actual)return
  const p=actual.p,q=actual.toma?.p||p
  const m=Math.max(42,actual.largo*2.4,3*Math.hypot(p[0]-q[0],p[1]-q[1]))
  plano.centrar(p,m)
 }
 function elegir(d,centrar=true){
  actual=d
  const total=muestra.length
  const i=muestra.indexOf(d)
  if(d&&i<0)throw Error('Tramo fuera del filtro')
  modal.dataset.frente=d?.id||''
  $('Cuenta').textContent=total===1?'1 tramo':(d?miles(i+1)+' de ':'')+miles(total)+' tramos'
  prev.disabled=next.disabled=total<=1
  $('Sin').hidden=!!d;$('Ficha').hidden=!d
  plano.mostrar(d,muestra,persona)
  $('Datos').scrollTop=0
  if(!d)return
  if(centrar)fijar()
  $('Id').textContent=d.id
  $('Estado').textContent=estados[d.estado];$('Estado').dataset.valor=d.estado
  $('Via').textContent=d.via
  const medidas=$('Medida')
  medidas.replaceChildren()
  for(const [t,n] of [['En planta',nom(d.largo)+' m'],['Orientación',nom(d.az)+'°'],['Plantas DGC',d.plantas]]){
    const div=document.createElement('div'),lab=document.createElement('small'),num=document.createElement('span')
    lab.textContent=t;num.textContent=n;div.append(lab,num);medidas.appendChild(div)
  }
  $('Desc').textContent=d.d?.[0]||'Faltan el alzado, los huecos por planta y los detalles exteriores.'
  $('Limite').textContent=d.d?.[8]||'Faltan levantamiento y contraste lateral.'
  const cam=$('Camaras');cam.replaceChildren()
  for(const k of d.cams){
   const v=acciones.find(x=>x.id===k)
   if(!v)continue
   const btn=document.createElement(ver?'button':'div')
   const cod=document.createElement('b');cod.textContent=k
   if(ver){
    btn.dataset.vista=k
    const mov=document.createElement('i');mov.textContent='→'
    btn.append(cod,v.nombre+(k[0]==='F'?' · foto':''),mov)
    btn.onclick=()=>{pendiente=true;modal.close();ver(k)}
   }else{btn.className='fMini';btn.append(cod,' · '+v.nombre)}
   cam.appendChild(btn)
  }
  if(!cam.children.length)cam.append('Sin vista de contraste asignada.')
  else if(!ver){
   const ayuda=document.createElement('span')
   ayuda.className='fMini';ayuda.textContent='Vistas disponibles en el juego desde M › Buscar una fachada.'
   cam.prepend(ayuda)
  }else{
   const n=document.createElement('span')
   n.className='fMini';n.textContent='Esc vuelve a esta ficha. El encuadre puede ser parcial.';cam.appendChild(n)
  }
  $('Posicion').replaceChildren(
   linea('Centro del tramo',localizacion(d.p)),
   linea('ETRS89 / UTM 30N',coordenadas(d.p)),
   linea('A',coordenadas(d.A)),linea('B',coordenadas(d.B)),
   linea('MDT05 · A y B',d.base.map(x=>valor(x,'m')).join(' y ')),
   linea('Ensayo 2025 · A y B',d.suelo.map(x=>valor(x,'m')).join(' y ')),
   'Las cotas se interpolan en la propia arista. Pueden incluir un muro, el interior del edificio o un salto. Para comprobar un umbral hace falta medirlo en la calle.')
  const origen=$('Fuentes')
  origen.replaceChildren(linea('Parte catastral',codigo(d.parte)))
  if(d.d)for(const [k,t]of ['Alero','Material','Color','Singulares','Consulta','Fecha','Uso'].entries()){
   const v=d.d[k+1];if(v&&v!=='pendiente')origen.append(linea(t,v))
  }
  else origen.append('Solo se dispone de la planta, las alturas aproximadas y la vía candidata. No se asignan huecos.')
  $('Lugar').hidden=!d.toma
  if(d.toma){
   const p=d.toma.p
   $('Toma').replaceChildren(linea('Punto sugerido',localizacion(p)),linea('UTM 30N',coordenadas(p)),
    linea('Mirar a',nom(d.toma.az)+'° desde el norte de la cuadrícula'),
    'Comprobar el acceso y elegir un sitio seguro en la vía pública. Frontal, dos oblicuas y ambas direcciones. Incluir el arranque, la coronación y los encuentros. Omitir rostros y matrículas.')
  }
  $('Apunte').value=notas.get(d.id)||''
  aviso(notas.size?miles(notas.size)+' apuntes en esta sesión. El archivo incluye la selección y todos los apuntes.':'')
 }
 function filtrar(conservar=false){
  muestra=buscar(input.value,conjunto).filter(d=>visible(d,+filtro.value,notas))
  if(conservar&&muestra.includes(actual)){elegir(actual,false);return}
  const d=muestra.find(d=>d.estado===1)||muestra[0]
  elegir(d)
 }
 function avanzar(delta){
  if(!muestra.length)return
  elegir(muestra[(muestra.indexOf(actual)+delta+muestra.length)%muestra.length])
 }
 function abrir(p,consultar=null){
  if(modal.open)return
  origen=document.activeElement
  persona=sinJuego?null:p
  modal.showModal()
  if(pendiente){pendiente=false;plano.pedir();return}
  input.value='';filtro.value='0';muestra=conjunto.slice()
  const lugar=consultar||p
  elegir(cerca(lugar,conjunto),false)
  plano.centrar(lugar,consultar?45:95);$('Mapa').focus()
 }
 function salir(){
  if(sinJuego){filtro.value='0';input.value='';filtrar(true);return}
  modal.close();if(origen?.isConnected)origen.focus({preventScroll:true})
 }
 function mando(k){
  if(k==='esc'||k==='map'||k==='settings')return salir()
  if(k==='left'||k==='right')return avanzar(k==='left'?-1:1)
  if(k==='eye')return $('Capa').click()
  if(k==='up'||k==='down'){
   const li=[...modal.querySelectorAll('button:not(:disabled),select,summary')].filter(o=>o.getClientRects().length)
   const indice=li.indexOf(document.activeElement)
   li[indice===-1?0:(indice+(k==='down'?1:-1)+li.length)%li.length]?.focus()
  }
  if(k==='use'){
   const e=document.activeElement
   if(e===filtro){filtro.selectedIndex=(filtro.selectedIndex+1)%grupos.length;filtrar(true)}
   else if(e?.matches('button,summary'))e.click()
   else $('Camaras').querySelector('button')?.click()
  }
 }
 modal.oncancel=e=>{e.preventDefault();salir()}
 modal.onkeydown=e=>{
  e.stopPropagation()
  if(e.code==='Escape'){e.preventDefault();salir();return}
  if(e.target===input&&e.code==='Enter'){e.preventDefault();avanzar(e.shiftKey?-1:1);return}
  if(!e.target.matches('textarea,input,select')){
   if(e.code==='PageUp'||e.code==='PageDown'){e.preventDefault();avanzar(e.code==='PageUp'?-1:1)}
   if(e.code==='Slash'){e.preventDefault();input.focus()}
  }
 }
 input.oninput=()=>filtrar();filtro.onchange=()=>filtrar(true)
 prev.onclick=()=>avanzar(-1);next.onclick=()=>avanzar(1)
 $('Mas').onclick=()=>plano.zoom(1.6);$('Menos').onclick=()=>plano.zoom(1/1.6)
 $('Fijar').onclick=fijar
 $('Cerrar').onclick=salir
 $('Capa').textContent=plano.capanombre;$('Capa').onclick=e=>{plano.comparar();e.currentTarget.textContent=plano.capanombre}
 $('Inicio').onclick=()=>{
  const p=persona||[19,-43]
  filtro.value='0';input.value='';muestra=conjunto.slice()
  elegir(cerca(p,conjunto),false);plano.centrar(p,70)
 }
 $('Apunte').oninput=e=>{
  if(!actual)return
  const s=e.target.value
  if(s.trim())notas.set(actual.id,s);else notas.delete(actual.id)
  aviso(notas.size?'Hay '+notas.size+(notas.size===1?' apunte':' apuntes')+' en memoria. Descarga el archivo para conservarlos.':'La ficha se puede guardar sin apunte.')
 }
 $('Descargar').onclick=()=>{
  if(!actual)return
  const json=JSON.stringify(exportar(conjunto,notas,actual),null,2)+'\n'
  const a=document.createElement('a'),u=URL.createObjectURL(new Blob([json],{type:'application/json'}))
  a.href=u;a.download='Sepulveda_'+actual.id+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),4000)
 }
 $('Leer').onclick=()=>$('Archivo').click()
 $('Archivo').onchange=async e=>{
  const file=e.target.files[0];e.target.value=''
  if(!file)return
  try{
   if(file.size>32*1024*1024)throw Error('Tamaño')
   const t=JSON.parse(await file.text())
   if(t.version!==1||!Array.isArray(t.tramos)||!t.tramos.length||t.tramos.length>conjunto.length)throw Error('Esquema')
   const ids=new Set()
   for(const v of t.tramos){
    if(!porId.has(v.id)||ids.has(v.id)||typeof v.apunte!=='string'||v.apunte.length>1600)throw Error('Tramos')
    ids.add(v.id)
   }
   let nuevos=0,distintos=0
   for(const v of t.tramos)if(v.apunte.trim()){
    if(!notas.has(v.id)){notas.set(v.id,v.apunte);nuevos++}
    else if(notas.get(v.id)!==v.apunte)distintos++
   }
   const d=porId.get(t.tramos.find(q=>q.apunte)?.id||t.tramos[0].id)
   filtro.value='0';input.value='';muestra=conjunto.slice()
   elegir(d);$('Notas').open=true
   aviso(nuevos+' incorporados. '+distintos+' diferencias conservan el apunte que ya estaba abierto.'+(t.registro_sha256!==registro_sha256?' El inventario de partida es de otra revisión. Comprueba los identificadores.':''))
   $('Aviso').scrollIntoView({block:'nearest'})
  }catch{aviso('Archivo de apuntes no válido. Se mantienen los anteriores.')}
 }
 return {get activa(){return modal.open},get pendiente(){return pendiente},get ficha(){return actual},get plano(){return plano.vista},abrir,salir,mando}
}
