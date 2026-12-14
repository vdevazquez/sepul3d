/** Ensayo sin navegador de la presión del cordón. Inserta exclusivamente
 * observadores dentro del contraste geométrico de cordon.mjs. */
import {readFileSync,mkdirSync}from'node:fs'
import {fileURLToPath}from'node:url'
import {registerHooks}from'node:module'
import assert from'node:assert/strict'
const base=new URL('../../',import.meta.url)
const caso=s=>new URL(s,base)
const local=s=>fileURLToPath(new URL(s,import.meta.url))
const web=s=>fileURLToPath(caso('../../../PrototipoWeb/'+s))
const salida=local((process.env.SERIE||'Actual')+'/')
mkdirSync(salida,{recursive:true})
const esc=process.env.ESCENA||web('escena.js')
const hz=process.env.DIBUJO||'30'
const juego=!!process.env.NORMAL
Object.assign(process.env,{ACTIVO:'1',AMPLIAR:'1',DIBUJO:hz,LADOS:'1',SALTOS:'1',MANOS:'1',EXTREMOS:'1',
 MOTOR:process.env.MOTOR||web('motor.js'),GEO:process.env.GEO||web('geo.js'),RAMAL:process.env.RAMAL||web('ramal.js'),
 CONTACTO:process.env.CONTACTO||web('contactoMula.js'),FIGURAS:process.env.FIGURAS||web('figuras.js'),
 PARTIDA:fileURLToPath(caso('Hilo/Flanco/Peldaños/05.json')),SALIDA:salida+(juego?'Juego':'Cordon')+hz+'.json'})
const cord=caso('Hilo/Flanco/cordon.mjs'),stage=caso('../../../PrototipoWeb/escena.js')
await import(caso('Maniobra/inicio.mjs'))
let s=readFileSync(cord,'utf8')
function ampliar(a,b){
 assert.equal(s.split(a).length,2,a)
 s=s.replace(a,b)
}
ampliar('const curva=[]',`const curva=[],niveles={}
  function punto(q){return [q.x,-q.z,q.y]}
  const ref=(pt,k=0)=>punto(k?st.nodes.mula.worldToLocal(pt.clone()):st.nodes.elvira.worldToLocal(pt.clone()))
  const impacto=(nombre,pt,tramo,medida,animal=false)=>{
   const u=niveles[nombre]??={n:0,l:0,desde:tramo,hasta:tramo}
   u.n++;u.hasta=tramo
   if(medida>u.l){u.l=medida;u.tramo=tramo;u.pt=punto(pt);u.ref=ref(pt,animal)}
  }`)
ampliar('if(d0<-.00001)bajo=true',`if(d0<-.00001){bajo=true;impacto("Suelo",h,i,-d0)}`)
ampliar('paredes.add(id)',`paredes.add(id)
    impacto("Pared/"+id,a,i,a.distanceTo(b))`)
ampliar('const alcance=persona?distMano:distBoca',`const alcance=persona?distMano:distBoca
    impacto(id,pt,i,alcance,!persona)`)
ampliar('if(bajo)r.terreno++',`if(bajo||cuerpo||torso||paredes.size){
   const gesto=st.gestoRamal
   const q={i:j+1,atada:d.s.ramal,ramal:longitud,choque:niveles,vel:w.speed,ms:w.ms,p:d.p,m:d.m,ma:d.ma,a:d.a,mano:ref(mano),anilla:ref(anilla),arm:gesto.recogida,punto:curva.map(p=>ref(p))}
   if(gesto.muro)q.muro=gesto.muro
   if(gesto.pared)q.pared=gesto.pared
   ;(r.picos??=[]).push(q)
  }
  if(bajo)r.terreno++`)
ampliar('  fs.writeFileSync(archivo(process.env.SALIDA', '  if(casos.length===1||casos.length%8===0)fs.writeFileSync(archivo(process.env.SALIDA')
s+='\nfs.writeFileSync(process.env.SALIDA,JSON.stringify(casos,(k,v)=>typeof v==="number"?+v.toFixed(7):v)+"\\n")\n'
registerHooks({load(url,ctx,next){
 if(url===cord.href)return{format:'module',source:s,shortCircuit:true}
 if(url===caso('../../../PrototipoWeb/figuras.js').href)return{format:'module',source:readFileSync(process.env.FIGURAS,'utf8'),shortCircuit:true}
 if(url===stage.href)return{format:'module',source:readFileSync(esc,'utf8'),shortCircuit:true}
 return next(url,ctx)
}})
await import(cord)
