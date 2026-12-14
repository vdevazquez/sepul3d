/** La escena se actualiza con el guion real. El ráster de prueba solo
 * representa a las personas y a la mula. Se estudian cuerpos sólidos y
 * terreno fuera de ese ráster con las mismas cotas de la partida. */
import {readFileSync,writeFileSync,mkdirSync}from'node:fs'
import {createHash}from'node:crypto'
import assert from'node:assert/strict'
const fuente=new URL('../../../../',import.meta.url)
export const url=p=>new URL(p,fuente)
export const web=n=>url('PrototipoWeb/'+n+'.js')
export const prueba=n=>url('Pruebas/'+n)
export const f=n=>prueba('Figuras/Continuidad/'+n)
export const flanco=n=>f('Hilo/Flanco/'+n+'.mjs')
export const tmp=s=>new URL(s,import.meta.url)
export const leer=p=>readFileSync(p,'utf8')
export const sha=p=>createHash('sha256').update(readFileSync(p)).digest('hex')
export const guion=prueba('reproducir.js')
export const maniobra=process.env.MANIOBRA||tmp('ManiobraV2.js')
export const clasica=!!process.env.CLASICA
export const divisor=Number(process.env.DIVISOR||4),tics=process.env.TICS==='1'?1:2
export const modo=process.env.MODO||'tercera'
export const dest=tmp((process.env.SERIE||(clasica?'Clasica':'Actual'))+'/')
export const guardar=(nombre,dato)=>{
 mkdirSync(dest,{recursive:true})
 writeFileSync(new URL(nombre,dest),JSON.stringify(dato,(k,x)=>typeof x==='number'?+x.toFixed(8):x,2)+'\n')
}
const rutas={guion,maniobra,camara:process.env.MOTOR||web('motor'),escena:process.env.ESCENA||web('escena'),figuras:process.env.FIGURAS||web('figuras'),
 contactos:process.env.CONTACTOMULA||web('contactoMula'),ramal:process.env.RAMAL||web('ramal'),geo:web('geo'),medir:f('medir.js'),
 cruces:flanco('volumen'),cordon:flanco('cordon'),banco:prueba('Figuras/Apoyo/Ramal/banco.mjs')}
export const fuentes=Object.fromEntries(Object.entries(rutas).map(([id,r])=>[id,sha(r)]))
export function verificar(){
 for(const [k,r]of Object.entries(rutas))assert.equal(sha(r),fuentes[k],'Cambio en '+k)
}
const unaVez=(src,antes,despues)=>{
 const lista=src.split(antes)
 assert.equal(lista.length,2,'Ha cambiado '+antes)
 return lista.join(despues)
}
// Se rastrea el paso de cada vecino entre la cámara y los dos protagonistas.
// Las tres cifras de cada uno expresan el porcentaje de pantalla ocupada
// por la mula, el rostro de Elvira y el cuerpo completo que ese vecino oculta.
export function ampliar(){
 let s=leer(f('medir.js'))
 const texto=`const conVecinos=[0,0,0,0,0,0]
  if(s.nodes.paso0.visible||s.nodes.paso1.visible){
   for(let i=0;i<tag.length;i++)anterior[i]=tag[i]
   for(let k=0;k<2;k++){
    const o=s.nodes['paso'+k]
    if(o.visible)actor(o,6+k)
   }
   for(let i=0;i<tag.length;i++){
    const j=tag[i]
    if(j<6||!anterior[i])continue
    if(anterior[i]>=3)conVecinos[(j-6)*3]++
    else{
     if(anterior[i]===2)conVecinos[(j-6)*3+1]++
     conVecinos[(j-6)*3+2]++
    }
   }
  }
  return [redondear(total*unidad)`
 s=unaVez(s,' const acumulados',' const anterior=new Uint8Array(W*H)\n const acumulados')
 s=unaVez(s,'return [redondear(total*unidad)',texto)
 s=unaVez(s,'*divisor]:null]','*divisor]:null,...conVecinos.map(v=>redondear(v*unidad)),redondear(rostro*unidad),redondear(figura*unidad)]')
 s=unaVez(s,"'caja','hombro'","'caja','paso0Mula','paso0Cara','paso0Cuerpo','paso1Mula','paso1Cara','paso1Cuerpo','rostro','figura','hombro'")
 s=unaVez(s,'n<=88||n>=1365&&n<=1530||dist<1.6','true')
 s=unaVez(s,'advance(n*2','advance(n*'+tics)
 s=unaVez(s,'const oculta=!m.visible','window.contactos?.(n)\n   const oculta=!m.visible')
 return s
}
export const func=s=>new Function('return ('+s+'\n)')()
export const modulo=(url,desde,hasta,datos,variables)=>{
 const texto=leer(url)
 const i=texto.indexOf(desde),j=texto.indexOf(hasta,i+1)
 assert(i>=0&&j>i)
 const src=texto.slice(i,j)
 return (new Function(...Object.keys(datos),src+'\nreturn {'+variables+'}'))(...Object.values(datos))
}
