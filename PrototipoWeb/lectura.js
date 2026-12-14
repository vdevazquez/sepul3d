// Marcadores del diario. No tocan el reloj, el mapa ni el estado guardado.
const secciones=[['visto','Visto'],['dicho','Oído'],['falta','Falta'],['recua','Recua'],['fuentes','Fuero']]
export function indice(){
 return '<nav class="pestanas" aria-label="Secciones del cuaderno">'+secciones.map(([k,n],i)=>
  '<button type="button" aria-controls="diario_'+k+'" data-ap="'+i+'">'+n+'</button>').join('')+'</nav>'
}
export function lector(sheet){
 const marcas=[...sheet.querySelectorAll('[data-ap]')]
 const apartados=marcas.map(b=>document.getElementById(b.getAttribute('aria-controls')))
 const barra=sheet.querySelector('.pestanas')
 let actual=0,marca=null
 const max=()=>Math.max(0,sheet.scrollHeight-sheet.clientHeight)
 const foco=()=>sheet.focus({preventScroll:true})
 function posicion(i){return Math.max(0,apartados[i].offsetTop-barra.offsetHeight-15)}
 function pintar(){
  const m=max(),arriba=sheet.scrollTop
  const anterior=actual
  if(marca&&Math.abs(marca.y-arriba)>=1)marca=null
  if(marca)actual=marca.n
  else if(arriba<=1)actual=0
  else if(arriba>=m-1)actual=marcas.length-1
  else actual=Math.max(0,apartados.findLastIndex((_,i)=>posicion(i)<=arriba+3))
  if(!barra.dataset.iniciada||anterior!==actual){
   marcas.forEach((q,i)=>i===actual?q.setAttribute('aria-current','location'):q.removeAttribute('aria-current'))
   barra.dataset.iniciada='1'
  }
  barra.style.setProperty('--leido',(m?Math.max(0,Math.min(1,arriba/m))*100:100)+'%')
 }
 function ir(i){
  const n=Math.max(0,Math.min(i,apartados.length-1))
  sheet.scrollTop=n===0?0:n===apartados.length-1?max():posicion(n)
  // Al final de un cuaderno corto varios apartados caben a la vez.
  // Conservar el elegido permite regresar con la cruceta en ese caso.
  marca={n,y:sheet.scrollTop}
  pintar();foco()
 }
 function pagina(signo,entera=true){
  const ant=sheet.scrollTop
  sheet.scrollTop+=signo*(entera?Math.max(76,sheet.clientHeight-barra.offsetHeight-70):Math.max(45,sheet.clientHeight*.14))
  if(Math.abs(sheet.scrollTop-ant)<1)return false
  foco();pintar()
  return true
 }
 function tecla(code){
  if(code==='Home')ir(0)
  else if(code==='End')ir(marcas.length-1)
  else if(code==='PageUp'||code==='PageDown')pagina(code==='PageUp'?-1:1)
  else if(code==='ArrowLeft'||code==='ArrowRight')ir(actual+(code==='ArrowLeft'?-1:1))
  else if(code==='ArrowUp'||code==='ArrowDown'){
   if(!pagina(code==='ArrowUp'?-1:1,false)&&code==='ArrowDown')return false
  }else return false
  return true
 }
 function mando(k){
  if(k==='left'||k==='right'){ir(actual+(k==='left'?-1:1));return true}
  if(k==='up'||k==='down')return pagina(k==='up'?-1:1)
  if(k==='use'&&document.activeElement===sheet){
   const first=[...sheet.querySelectorAll('button[data-n]')].find(x=>{
    const t=x.offsetTop-sheet.scrollTop
    return t>barra.offsetHeight&&t+x.offsetHeight<sheet.clientHeight
   })
   if(first)first.focus()
   else pagina(1)
   return true
  }
  return false
 }
 marcas.forEach((el,i)=>{el.onclick=()=>ir(i)})
 sheet.onscroll=pintar
 sheet.tabIndex=-1
 foco();pintar()
 return {tecla,mando}
}
