// Consulta externa al relato. El manuscrito no concede hechos ni consume tiempo.
import documento from '../Arte/Coloma/Manuscrito/Lector.html'
const numeros=[98,49,35,99]
export function consultaFuero(){
 const modal=document.createElement('dialog')
 modal.id='fuero';modal.setAttribute('aria-label','Consulta histórica del Fuero')
 const frame=document.createElement('iframe')
 frame.title='Pasajes del Fuero de Sepúlveda. Biblioteca Histórica de Santa Cruz.'
 frame.setAttribute('sandbox','allow-scripts allow-popups allow-popups-to-escape-sandbox allow-downloads')
 frame.setAttribute('referrerpolicy','no-referrer')
 frame.setAttribute('tabindex','0')
 document.body.appendChild(modal)
 let origen=null,indice=0,listo=false
 const enviar=()=>{
  if(listo&&modal.open)frame.contentWindow.postMessage({tipo:'folio',articulo:numeros[indice]},'*')
 }
 function abrir(n=98){
  if(modal.open)return
  origen=document.activeElement
  indice=Math.max(0,numeros.indexOf(n))
  modal.showModal()
  if(!frame.isConnected){
   frame.srcdoc=documento;modal.appendChild(frame)
  }
  frame.focus();enviar()
 }
 function salir(){
  if(!modal.open)return
  modal.close()
  if(origen?.isConnected)origen.focus({preventScroll:true})
 }
 function mando(k){
  if(k==='esc'||k==='book'||k==='settings')salir()
  else if(['left','right','up','down'].includes(k)){
    indice=(indice+(['left','up'].includes(k)?-1:1)+numeros.length)%numeros.length
    enviar()
  }
 }
 modal.addEventListener('cancel',e=>{e.preventDefault();salir()})
 window.addEventListener('message',e=>{
  if(!frame.isConnected||e.source!==frame.contentWindow)return
  if(e.data?.tipo==='folio-listo'){listo=true;enviar()}
  if(listo&&e.data?.tipo==='folio-elegido'&&numeros.includes(e.data.articulo))indice=numeros.indexOf(e.data.articulo)
  if(e.data?.tipo==='cerrar-folio')salir()
 })
 return {abrir,salir,mando,get activo(){return modal.open}}
}
