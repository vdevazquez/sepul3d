import {dist,main,pasoLab,wall,clear,move,lerp,nearObstacle,clamp} from './geo.js'
import {azogueLibre} from './turno.js'
const giro=(a,b)=>Math.atan2(b[0]-a[0],b[1]-a[1])
const lado=(p,a,r)=>[p[0]+Math.sin(a)*r,p[1]+Math.cos(a)*r]
const angulo=a=>Math.atan2(Math.sin(a),Math.cos(a))
const radio=.257
const ancho=.83,recorrido=122,extremo=Math.PI*ancho
const tramo=recorrido+extremo
const longitud=2*tramo
// Mantener el lado bajo de Barbacana 2. La banda de conexión con la
// terraza se interrumpe al sur y aún no hay peldaños documentados.
function pieTerraza(p){
 if(p[0]<47||p[0]>54||p[1]<-6.75||p[1]>4.4)return p
 const f=clamp((p[1]+6.75)/4.3,0,1)
 const q=Math.min(p[0],50.22-.068*p[1])
 return [p[0]+(q-p[0])*f*f*(3-2*f),p[1]]
}

// La recta de cada peatón sigue los quiebros reales de la calle.
// La media vuelta ocupa un semicírculo en la plaza o antes del arco.
function paseo(m){
 m=(m%longitud+longitud)%longitud
 const hacia=m>=tramo,etapa=m%tramo,signo=hacia?1:-1
 const abscisa=hacia?22+Math.min(etapa,recorrido):144-Math.min(etapa,recorrido)
 const base=main.at(abscisa),ant=main.at(abscisa-signo*.9),sig=main.at(abscisa+signo*.9)
 const rumbo=giro(ant,sig),beta=Math.max(0,etapa-recorrido)/ancho
 return {q:pieTerraza(lado(base,rumbo-Math.PI/2+beta,ancho)),rumbo:rumbo+beta,base,abscisa}
}
// La alternativa de cruce se calcula por coordenada sobre la vía, no por fotograma.
function acercar(w,anterior,dest,rumbo,centro,dt,extras,vel,fin=false){
 const {lab,p,m}=w.data
 const barreras=[...w.solid,[p,.275,1.67],[m,.57,1.64],...extras]
 const punto=anterior?.p??dest
 let objetivo=dest
 const base=centro||dest
 const libre=q=>!wall(q,radio+.015,lab)&&!barreras.some(o=>nearObstacle(q,o,radio+.015))
 if(!fin&&(!libre(dest)||dist(dest,p)<1.17||dist(dest,m)<1.50||dist(punto,p)<1.12||dist(punto,m)<1.35)){
  let mejor=-Infinity
  const futuro=[p[0]+w.vel[0]*.24,p[1]+w.vel[1]*.24]
  for(const s of [0,-.29,.29,-.58,.58,-.87,.87,-1.16,1.16,-1.45,1.45,-1.73,1.73]){
   const q=pieTerraza(lado(dest,rumbo+Math.PI/2,s))
   if(dist(base,q)>1.8||!libre(q)||!clear(base,q,.15,lab))continue
   const preferencia=-Math.abs(s)*.5-.7*dist(q,punto)-Math.max(0,1.14-dist(q,futuro))*3.8-Math.max(0,1.39-dist(q,m))*4.2
   if(preferencia>mejor){mejor=preferencia;objetivo=q}
  }
  if(mejor===-Infinity&&anterior)objetivo=punto
 }
 if(!anterior||!dt){
   const q=anterior?.p??objetivo
   return {p:q,a:anterior?.a??rumbo,v:0}
 }
 const delta=dist(punto,objetivo)
 const paso=Math.min(vel*dt,delta),hacia=delta>.0001?lerp(punto,objetivo,paso/delta):punto
 const next=move(punto,hacia,radio,lab,barreras)
 const avance=dist(next,punto),a=avance>.001?giro(punto,next):rumbo
 const dir=anterior.a+clamp(angulo(a-anterior.a),-4.9*dt,4.9*dt)
 return {p:next,a:dir,v:avance/dt}
}

export class Vecinos {
 constructor(){this.gente=[];this.lope=null;this.t=null}
 colocar(w){
  const {t,s,p}=w.data
  const dt=this.t===null||this.t>t||t-this.t>.25?0:t-this.t
  if(t===this.t&&this.dia===s.dia&&this.minuto===s.minuto)return
  this.t=t;this.dia=s.dia;this.minuto=s.minuto
  const antes=this.gente
  if(s.minuto<370||s.minuto>=1200){this.gente=[];return}
  const out=[]
  for(let i=0;i<2;i++){
   const l=t*1.13+i*19,actual=paseo(l)
   if(dist(actual.q,p)>47){out.push(null);continue}
   const otros=[]
   const j=1-i,otro=i===0?antes[j]:out[j]
   if(otro)otros.push([otro.p,radio,1.67])
   if(w.state.activos.includes('lope'))otros.push([w.pos.lope,radio,1.67])
   const previo=dt?antes[i]:null,proximo=previo?paseo(l+.17):actual
   const empuje=previo?clamp(1.13+.7*(dist(previo.p,proximo.q)-.17),.82,1.68):1.13
   out.push(acercar(w,previo,proximo.q,proximo.rumbo,proximo.base,dt,otros,empuje))
  }
  this.gente=out
 }
 ronda(w,dest,dir,fin=false){
  const {t}=w.data
  if(!w.state.activos.includes('lope')){this.lope=null;return dest}
  const dt=this.lope&&t>=this.lope.t&&t-this.lope.t<=.25?t-this.lope.t:0
  if(dt===0&&this.lope?.t===t)return this.lope.p
  const anterior=dt?this.lope:null
  // Al despejarse el arco Lope sigue los quiebros que le quedan, incluso
  // si el horario teórico ya lo situaría varios metros más allá.
  if(anterior&&dist(anterior.p,dest)>1.05&&!(fin&&dist(anterior.p,dest)<3.15)){
    const actual=pasoLab.near(anterior.p).m,finRuta=pasoLab.near(dest).m
    if(Math.abs(actual-finRuta)>1.01){
     const signo=Math.sign(finRuta-actual),hasta=Math.max(161,actual+signo*.83)
     dest=pasoLab.at(hasta)
     dir=giro(pasoLab.at(hasta-signo*.19),pasoLab.at(hasta+signo*.19))
    }
  }
  if(anterior&&w.ms<.01&&dist(anterior.p,w.data.m)<5.4){
   if(!this.mula||dist(this.mula,w.data.m)>.01){
    this.mula=w.data.m.slice()
    this.hueco=azogueLibre(this.mula)
   }
   const camino=this.hueco?.(anterior.p,dest)
   if(camino){dest=camino;fin=true}
   if(this.hueco===null){
    // Dentro del vano la sección disponible no admite el cruce.
    // Guardar una distancia prudente y esperar en la boca de llegada.
    const m=pasoLab.near(this.mula).m
    const lado=Math.sign(pasoLab.near(anterior.p).m-m)||1
    if((pasoLab.near(dest).m-m)*lado<1.17){
     dest=pasoLab.at(m+lado*1.17);fin=true
    }
   }
  }
  const nuevo=acercar(w,anterior,dest,dir,dest,dt,[],2.95,fin)
  this.lope={...nuevo,t}
  return nuevo.p
 }
}
