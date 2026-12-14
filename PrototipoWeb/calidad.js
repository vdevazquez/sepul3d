// Las texturas se eligen al arrancar. La resolución de pantalla sí se puede
// cambiar en directo. Sin localStorage se arranca con los mapas completos.
const q=new URLSearchParams(typeof location==='undefined'?'':location.search)
function previo(){
 try{return typeof localStorage!=='undefined'&&!!JSON.parse(localStorage.getItem('sepulveda.v2.options'))?.eco}
 catch{return false}
}
export const texturasLigeras=q.has('texturasLigeras')||q.has('qa')&&q.has('ahorro')||previo()
export const losaContinua=q.has('trigoUniforme')
export const calzadaContinua=q.has('asfalto')
