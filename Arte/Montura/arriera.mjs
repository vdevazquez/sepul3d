/**
 * Elvira a pie y a caballo. Un solo esqueleto visible en todas las fases.
 * La cabeza, el jubón, el cinto, las mangas, las cañas y los zapatos son
 * los del reparto original. El paño partido deja libre la silla de montar.
 */
import {persona} from '../../PrototipoWeb/figuras.js'
import {T,V,Q,X,Y,Z,bajo,tau,ang,rumbo,suave,mezclar,tope,diferencia,bisagra,
 Esqueleto,Taller,PAÑO,CUERO,pesos,superficie} from './taller.mjs'
import {suelo,marco,absoluto,relativo,ajuste} from './apoyo.mjs'
import {POSADERO,ESTRIBO,POMO,RIENDA,BORREN} from './caballo.mjs'
import {tender} from './marcha.mjs'
const {abs,sin,cos,PI,max,min,sqrt}=Math
const mano=V(0,-.287,-.008),antebrazo=mano.length(),brazo=.285,pierna=.401
export const BOLA=V(0,0,-.092),TOBILLO=V(0,.087,0)
const azul=0x275360,miel=0xeca349,profundo=0x173b46
const FIN=3.68
export const DURACION=4.18
export const clave=t=>enlace([[0,0],[.481,.248],[.951,.623],[1.693,1.295],
 [2.242,1.86],[2.942,2.526],[3.58,3.126],[DURACION,FIN]],t)[0]
export const HITO={
 tomar:.61,izquierdo:1.26,despegar:1.388,soltar:1.84,
 cruzar:2.55,recoger:2.918,silla:3.202,derecho:3.49
}
const puntoCarga=V(-.812,0,.068),anguloCarga=1.425
export function costado(base,piso=suelo){
 const o=absoluto(base,puntoCarga)
 return marco(o.x,o.z,base.a+anguloCarga,piso)
}
function saya(b,cadera,caderas){
 const y0=cadera.o.y
 b.grupo('Saya de camino · asiento y talle',PAÑO)
 // El borde inferior acompaña la curva del asiento. Sus 100,6 mm se
 // miden desde el pivote de la pelvis hasta la trama exterior de la saya.
 b.filas([
  [0,y0-.1006,.012,.057,.044],[0,y0-.093,.012,.108,.086],
  [0,y0-.055,.01,.163,.124],[0,y0-.009,.003,.195,.133],
  [0,y0+.042,0,.176,.129],[0,y0+.067,0,.153,.114]
 ],24,azul,cadera,{editar(d){d.l=.73+.21*d.k+.043*(d.j%2)}})
 for(const [i,{s,muslo,pantorrilla}] of caderas.entries()){
  b.grupo('Saya de camino · vuelo '+(s<0?'izquierdo':'derecho'),PAÑO)
  const cotas=[.526,.521,.513,.502,.49,.468,.431,.393,.352,.301,.214,.12,.064,.017,-.022,-.048]
  b.filas(cotas.map(d=>{
   const t=tope(d/.526),c=d===.513||d===.502?miel:d===.526?profundo:azul
   const fx=s*(.096+.007*t)
   const p=d>.26?pesos(muslo,pantorrilla,suave(d,.318,.476)):pesos(cadera,muslo,suave(d,-.029,.149))
   return [fx,y0-d,.006,.097+.029*t,.123+.023*t,p,c]
  }),24,azul,muslo,{editar(d){
   const t=1-d.k,pliegue=(d.j%2?1:-1)*(.012+.048*t)
   d.v.z*=1+pliegue
   d.v.x+=(d.u*.123)*pliegue
   if((d.v.x-.096*s)*s<0)d.v.x=mezclar(d.v.x,.096*s,.19*t)
   d.l=(.89-.24*t)*(d.j%2?1:.79)+.088*d.s
  }})
 }
}
export function crearArriera(){
 const modelo=persona('elvira'),origen=modelo.children[0]
 const rig=new Esqueleto('Elvira'),b=new Taller()
 const talle=.889
 const cadera=rig.crear('Cadera',rig.raiz,[0,talle,0])
 const torso=rig.crear('Jubon',cadera,cadera.o)
 const cabeza=rig.crear('Cabeza_Elvira',torso,[0,talle+.655,-.024])
 const cuerpo=origen.getObjectByName('Jubón, manto y cinto')
 const piezas=[]
 function copiar(origen,nudo,tipo){
  if(!origen)throw Error('Falta el segmento de Elvira '+nudo.nombre)
  piezas.push({origen,nudo})
  if(origen.geometry)b.grupo(nudo.nombre,tipo).injerto(origen,nudo,tipo)
 }
 copiar(cuerpo,torso,PAÑO)
 copiar(cuerpo.getObjectByName('Cabeza y tocado'),cabeza,0)
 const brazos=[],piernas=[]
 for(const [i,s] of [-1,1].entries()){
  const lado=s<0?'I':'D',f=origen.children.filter(c=>c.name==='Muslo cubierto')[i]
  const manga=cuerpo.children.filter(c=>c.name==='Manga')[i]
  const hombro=rig.crear('Hombro_'+lado,torso,[s*.184,talle+.369,0])
  const codo=rig.crear('Codo_'+lado,hombro,[s*.184,talle+.369-brazo,0])
  copiar(manga,hombro,PAÑO)
  copiar(manga.getObjectByName('Antebrazo y mano'),codo,PAÑO)
  // Nudillos recogidos sobre la correa. El centro de la palma sigue siendo
  // el mismo que usa el agarre de los sacos en la prueba de a pie.
  b.grupo('Nudillos_'+lado,0)
  for(let k=0;k<4;k++){
   const h=codo.local(.012*s,-.308+.007*Math.abs(k-1.5),-.037+.019*k)
   b.bola(h,[.022,.031,.011],k===3?0xb6704f:0xc7835b,codo,ang(-.07,0,s*.14),8,5)
  }
  brazos.push({s,hombro,codo})
  const muslo=rig.crear('Muslo_'+lado,cadera,[s*.096,talle,0])
  const pantorrilla=rig.crear('Rodilla_'+lado,muslo,[s*.096,talle-pierna,0])
  const pie=rig.crear('Zapato_'+lado,pantorrilla,[s*.096,0,0])
  copiar(f,muslo,PAÑO)
  copiar(origen.children.filter(c=>c.name==='Pierna y caña')[i],pantorrilla,CUERO)
  copiar(origen.children.filter(c=>c.name==='Zapato')[i],pie,CUERO)
  const g=modelo.userData.apoyos[i].geometry.attributes.position
  const contorno=Array.from({length:g.count},(_,k)=>V().fromBufferAttribute(g,k)).filter(p=>Math.abs(p.y)<.00001)
  piernas.push({s,muslo,pantorrilla,pie,contorno})
 }
 saya(b,cadera,piernas)
 const objeto=rig.montar(b.cerrar(),superficie('Elvira · paño, piel y cuero'))
 const a={rig,objeto,modelo,piezas,cadera,torso,cabeza,brazos,piernas}
 a.palmas=()=>a.brazos.map(b=>b.codo.local(...mano.toArray()))
 return a
}
// La referencia invisible utiliza el plantado y la marcha ya probados en la
// partida. Se traslada la pose, no se reubica la raíz al cambiar de estado.
export function andar(a,base,persona,piso=suelo,t=0,v=0){
 const {modelo}=a
 modelo.position.copy(persona.p);modelo.rotation.y=-persona.a
 const si=sin(persona.a),co=cos(persona.a)
 modelo.userData.animate(t,v,0,false,(x,z)=>piso(persona.p.x+x*co-z*si,persona.p.z+x*si+z*co)-persona.p.y)
 modelo.updateMatrixWorld(true)
 const inv=base.q.clone().invert()
 for(const {origen,nudo} of a.piezas){
  const p=origen.getWorldPosition(V()).sub(base.p).applyQuaternion(inv)
  nudo.mover(p,origen.getWorldQuaternion(Q()).premultiply(inv))
 }
 a.cadera.mover(a.piernas[0].muslo.p.clone().lerp(a.piernas[1].muslo.p,.5),inv.clone().multiply(persona.q))
 a.rig.actualizar()
 return a
}
// Hermite monótona. No se piden frenos en todos los puntos de paso, solo
// en los extremos y al cambiar el signo de la velocidad de cada componente.
export function enlace(tabla,t){
 if(t<=tabla[0][0])return tabla[0].slice(1)
 if(t>=tabla.at(-1)[0])return tabla.at(-1).slice(1)
 let i=1
 while(tabla[i][0]<t)i++
 const a=tabla[i-1],b=tabla[i],dt=b[0]-a[0],u=(t-a[0])/dt
 function derivada(k,j){
  if(k<=0||k>=tabla.length-1)return 0
  const p=tabla[k-1],q=tabla[k],r=tabla[k+1]
  const g=(q[j]-p[j])/(q[0]-p[0]),h=(r[j]-q[j])/(r[0]-q[0])
  return g*h<=0?0:2*g*h/(g+h)
 }
 return a.slice(1).map((v,k)=>{
  const j=k+1
  return mezclar(v,b[j],suave(u))+dt*u*(1-u)*((1-u)*derivada(i-1,j)-u*derivada(i,j))
 })
}
const guardar=n=>({p:n.p.clone(),q:n.q.clone()})
const situar=(n,f)=>n.mover(f.p,f.q)
const transformar=(n,p,q)=>({p:n.punto(...p),q:n.q.clone().multiply(q)})
const colocar=(n,s,p)=>n.punto(s*p[0],p[1],p[2])
const pesar=(a,b,k)=>a.clone().lerp(b,k)
const angulos=(a,b,k)=>a.clone().slerp(b,k)
const seguir=(a,b,k)=>({p:pesar(a.p,b.p,k),q:angulos(a.q,b.q,k)})
const local=(n,p)=>p.clone().applyQuaternion(n.q).add(n.p)
const mitad=(a,b)=>a.clone().lerp(b,.5)
function sentado(c,m){
 const {cabeceo,balanceo,vaiven,pulso,vivo}=m.pose
 const {giro:w,trote,mov,horas}=m
 const alzarse=trote*mov*.041*(.5+.5*sin(m.fase*tau-.21))
 const sitio=c.cuerpo.punto(...POSADERO).add(V(0,alzarse,-.018*trote*mov))
 const balance=giroPequeno(w)
 const pelvis={p:sitio,q:c.cuerpo.q.clone().multiply(ang(0,-.046*balance,0))}
 const angulo=-.085-.051*mov-.063*trote-.025*vaiven+.011*vivo
 const torso={p:sitio,q:c.cuerpo.q.clone().multiply(ang(angulo-.71*cabeceo,-.177*balance,-.82*balanceo-.072*balance))}
 const cabeza=torso.q.clone().multiply(ang(-.85*angulo,-.284*balance+.033*sin(.86*horas),.053*balanceo))
 const palmas=[-1,1].map(s=>c.cuerpo.punto(.142*s,1.713+.013*vaiven+.008*s*balance,-.277+.044*s*balance-.016*mov))
 return {pelvis,torso,cabeza,palmas,alzarse}
}
const giroPequeno=w=>tope(w,-1,1)
function pieDentro(c,m,i){
 const {estribo,s}=c.estribos[i]
 const q=c.cuerpo.q.clone().multiply(ang(.071+.029*m.trote+.014*m.pose.vaiven,-.08*s,0))
 const p=estribo.p.clone().sub(BOLA.clone().applyQuaternion(q))
 return {p,q}
}
function cambiarSilla(a,c,m,t,arranque,sentada){
 const {cadera,torso,cabeza}=a
 const {pelvis}=sentada
 const ascenso=suave(t,1.32,2.139)
 // Posición de la pelvis, rumbo, inclinación del pecho y torsión desde
 // el suelo hasta el asiento. El último tramo se amortigua en la silla.
 const [x,y,z,rumboLocal,lean,torsion,mirar]=enlace([
  [0,-.812,.872,.068,1.425,-.057,0,.05],
  [.55,-.753,.843,.062,1.425,-.318,-.038,-.023],
  [.805,-.745,.861,.073,1.405,-.35,-.054,-.031],
  [1.124,-.746,.829,.111,1.359,-.356,-.105,-.121],
  [1.358,-.710,.779,.105,1.375,-.39,-.147,-.082],
  [1.535,-.64,.934,.092,1.274,-.412,-.19,.086],
  [1.86,-.515,1.349,.081,.926,-.498,-.212,.188],
  [2.088,-.411,1.586,.053,.62,-.665,-.237,.317],
  [2.267,-.317,1.658,.035,.416,-.844,-.139,.378],
  [2.504,-.184,1.667,.033,.301,-.861,-.202,.447],
  [2.731,-.078,1.618,.048,.137,-.562,-.116,.317],
  [2.944,-.014,1.559,.052,-.026,-.289,.077,-.09],
  [3.202,0,1.533,.046,0,-.168,.041,-.027],
  [3.68,0,1.533,.046,0,-.085,0,.073]
 ],t)
 const inicial=arranque.cadera
 const apoyo=V(x,y+inicial.p.y-.872,z)
 const p=apoyo.lerp(c.cuerpo.punto(x,y,z),ascenso)
 // En peralte, adelantar el centro de gravedad antes de empujar con la
 // pierna exterior. Así el alcance del brazo no depende de estirar la manga.
 const desnivel=max(0,colocar(c.cuerpo,-1,RIENDA).y-RIENDA[1]-inicial.p.y+.872)
 p.x+=(.021+min(.084,.59*desnivel))*suave(t,.091,.59)*(1-suave(t,1.305,1.767))
 const base=Q().slerp(c.cuerpo.q,ascenso)
 const q=base.clone().multiply(rumbo(rumboLocal))
 const qt=base.clone().multiply(ang(lean,-rumboLocal-torsion,-.048*sin(PI*suave(t,.54,2.39))))
 const h=qt.clone().multiply(ang(mirar,.125*sin(PI*suave(t,.24,2.85)),.028))
 const sentar=suave(t,2.995,HITO.silla)
 const postura=suave(t,3.126,FIN)
 const entrar=suave(t,0,.263)
 situar(cadera,seguir(inicial,seguir({p,q},pelvis,sentar),entrar))
 situar(torso,seguir(arranque.torso,seguir({p:cadera.p,q:qt},sentada.torso,postura),entrar))
 cabeza.heredar();cabeza.q.copy(angulos(arranque.cabeza.q,angulos(h,sentada.cabeza,postura),entrar))
}
function botaCercana(c,desde,dentro,t){
 if(t<=.524)return desde
 if(t>=HITO.izquierdo)return dentro
 const [x,y,z,pitch,yaw]=enlace([
  [.524,-.858,0,-.024,0,1.35],[.708,-.731,.261,-.034,.045,1.14],
  [.913,-.566,.668,.082,.054,.736],[1.065,-.483,.866,.148,.048,.206],
  [1.133,-.416,.864,.087,.063,-.016],[HITO.izquierdo,-.409,.839,-.019,.071,-.08]
 ],t)
 const meta=transformar(c.cuerpo,[x,y,z],ang(pitch,-yaw,0))
 return seguir(seguir(desde,meta,suave(t,.524,.696)),dentro,suave(t,1.134,HITO.izquierdo))
}
function botaLejana(c,desde,dentro,t){
 if(t<=HITO.despegar)return desde
 if(t>=HITO.derecho)return dentro
 const [x,y,z,pitch,yaw,roll]=enlace([
  [HITO.despegar,-.774,0,.171,0,1.51,0],
  [1.542,-.822,.157,.253,-.221,1.518,-.078],
  [1.746,-.853,.521,.408,-.687,1.399,-.186],
  [1.936,-.787,.887,.571,-.967,1.273,-.312],
  [2.16,-.695,1.304,.709,-1.011,1.142,-.326],
  [2.342,-.537,1.544,.814,-1.005,1.369,-.205],
  [2.503,-.204,1.624,.879,-.959,1.379,.023],
  [2.661,.161,1.621,.862,-.801,1.036,.143],
  [2.812,.453,1.47,.687,-.634,.762,.106],
  [2.981,.553,1.158,.339,-.382,.469,.056],
  [3.153,.492,.928,.177,-.081,.271,.039],
  [3.245,.439,.863,.118,.043,.114,.006],
  [3.324,.409,.858,.08,.066,.076,0],
  [HITO.derecho,.409,.839,-.019,.071,.08,0]
 ],t)
 const meta=transformar(c.cuerpo,[x,y,z],ang(pitch,-yaw,roll))
 const suelo=desde.p.y-c.cuerpo.punto(-.774,0,.171).y
 meta.p.y+=suelo*(1-suave(t,HITO.despegar,1.937))
 return seguir(seguir(desde,meta,suave(t,HITO.despegar,1.549)),dentro,suave(t,3.324,HITO.derecho))
}
function poloRodilla(c,modelo,t,i){
 const {muslo,pantorrilla,pie}=modelo
 const poloInicial=pantorrilla.p.clone().sub(mitad(muslo.p,local(pie,TOBILLO))).normalize()
 const [x,y,z]=i===0?enlace([
  [0,.81,.04,-.48],[.544,.43,.045,-.84],[.917,.281,.11,-1],
  [1.295,-.151,.06,-1],[1.734,-.592,.09,-.94],[2.127,-.966,-.19,-.87],
  [2.848,-.932,-.09,-1],[FIN,-.954,-.162,-1]
 ],t):enlace([
  [0,1,.07,-.12],[1.33,.78,-.035,-.66],[1.636,.701,-.036,-.74],
  [1.941,.271,.41,-.94],[2.185,-.862,.16,-.28],[2.382,-.86,.51,-.137],
  [2.51,.02,1,-.152],[2.659,.93,.29,-.146],[2.829,1,.12,-.663],
  [3.018,1,-.05,-.97],[FIN,.954,-.162,-1]
 ],t)
 return poloInicial.lerp(V(x,y,z).applyQuaternion(c.cuerpo.q),suave(t,0,.514))
}
function apoyos(a,c,m,t,arranque,medidas,base,piso){
 const empieza=[HITO.izquierdo,HITO.derecho]
 const abajo=[.524,HITO.despegar]
 const cuadro=a.piernas.map((p,i)=>{
  const {s}=p
  const {pie}=arranque.piernas[i],final=pieDentro(c,m,i)
  const f=(i?botaLejana:botaCercana)(c,pie,final,t)
  const calzada=t>=empieza[i],plantada=t<=abajo[i]
  if(!calzada&&!plantada&&f.p.y<.29){
   const q=base.q.clone().multiply(f.q),o=absoluto(base,f.p)
   f.p.y+=max(0,ajuste(p.contorno,o,q,piso))
  }
  const punta=c.estribos[i].estribo
  punta.q.slerp(final.q,suave(t,empieza[i]-.24,empieza[i]))
  const tobillo=local(f,TOBILLO),inicio=a.cadera.local(.096*s,0,0)
  return {p,s,i,f,calzada,plantada,punta,tobillo,inicio}
 })
 let corregir=0
 for(const {calzada,plantada,inicio,tobillo} of cuadro){
  if(!(calzada||plantada))continue
  const d2=(inicio.x-tobillo.x)**2+(inicio.z-tobillo.z)**2
  corregir=max(corregir,inicio.y-tobillo.y-sqrt(max(.002,(2*pierna-.0009)**2-d2)))
 }
 if(corregir>0){
  a.cadera.p.y-=corregir;a.torso.p.y-=corregir;a.cabeza.p.y-=corregir
 }
 medidas.ajustePelvis=corregir
 for(const {p:{muslo,pantorrilla,pie},s,i,f,calzada,plantada,punta,tobillo,inicio} of cuadro){
  inicio.y-=corregir
  const polo=poloRodilla(c,arranque.piernas[i],t,i)
  const libre=!calzada&&!plantada
  const meta=tobillo.clone().sub(inicio),r=meta.length()
  if(libre&&r>.778)meta.multiplyScalar((.778+.016*Math.tanh((r-.778)/.016))/r)
  const {c:rodilla,extremo}=bisagra(inicio,meta.add(inicio),pierna,pierna,polo)
  const error=extremo.distanceTo(tobillo)
  const q=angulos(arranque.cadera.q,a.cadera.q,suave(t,0,.4))
  muslo.orientar(inicio,rodilla,bajo,q)
  pantorrilla.orientar(rodilla,extremo,bajo,q)
  // Una bota en vuelo puede variar la trayectoria, una en suelo o en
  // estribo tiene que conservar su punto de apoyo al milímetro.
  pie.mover(libre?f.p.clone().add(extremo).sub(tobillo):f.p,f.q)
  const e=local(pie,BOLA)
  medidas.botas.push({
   enHierro:calzada,enSuelo:plantada,ajuste:libre?abs(error):0,
   apoyo:calzada?e.distanceTo(punta.p):null,
   suelo:plantada?pie.p.distanceTo(arranque.piernas[i].pie.p):null,
   tobillo:extremo.distanceTo(local(pie,TOBILLO))
  })
 }
}
function objetivosManos(c,arranque,sentada,t){
 if(t<HITO.tomar){
  const gesto=[
   [[0,-.869,.686,-.19],[.138,-.711,.842,-.249],[.247,-.538,1.055,-.318],
    [.372,-.421,1.303,-.332],[.497,-.302,1.458,-.277],[HITO.tomar,-.209,1.463,-.235]],
   [[0,-.793,.683,.329],[.131,-.66,.801,.387],[.258,-.523,1.078,.448],
    [.391,-.419,1.356,.391],[.499,-.281,1.486,.348],[HITO.tomar,-.161,1.475,.301]]
  ]
  return gesto.map((tabla,i)=>{
   const p=c.cuerpo.punto(...enlace(tabla,t))
   const origen=c.cuerpo.punto(...tabla[0].slice(1))
   return p.addScaledVector(arranque.palmas[i].clone().sub(origen),1-suave(t,.097,.438))
  })
 }
 const toma=colocar(c.cuerpo,-1,RIENDA)
 const pomo=colocar(c.cuerpo,-1,POMO)
 const borren=colocar(c.cuerpo,-1,BORREN)
 const lejana=colocar(c.cuerpo,1,RIENDA)
 const izq=toma.clone()
 izq.lerp(pomo,suave(t,1.389,1.728))
 if(t>1.728){
  // La izquierda soporta parte del peso junto al arzón delantero y recoge
  // la rienda cuando la cadera cae dentro de la silla.
  const [x,y,z]=enlace([
   [1.728,-.16,1.499,-.222],[1.916,-.201,1.505,-.264],
   [2.128,-.207,1.527,-.287],[2.325,-.223,1.541,-.333],
   [2.53,-.223,1.563,-.342],[2.753,-.205,1.63,-.315],
   [3.032,-.167,1.706,-.287],[3.313,-.142,1.713,-.277]
  ],t)
  izq.copy(c.cuerpo.punto(x,y,z))
  izq.lerp(sentada.palmas[0],suave(t,2.943,3.319))
 }
 const der=borren.clone()
 if(t>HITO.soltar){
  const [x,y,z]=enlace([
   [HITO.soltar,-.161,1.475,.301],[2.034,-.107,1.647,.242],
   [2.209,-.01,1.759,.089],[2.386,.079,1.778,-.051],
   [2.634,.215,1.661,-.179],[HITO.recoger,.209,1.463,-.235]
  ],t)
  der.copy(c.cuerpo.punto(x,y,z))
  der.lerp(lejana,suave(t,2.719,HITO.recoger))
  der.lerp(sentada.palmas[1],suave(t,2.977,3.396))
 }
 return [izq,der]
}
function coger(a,c,t,arranque,sentada,medidas){
 const metas=objetivosManos(c,arranque,sentada,t)
 const f=suave(t,0,.212)
 for(const [i,{s,hombro,codo}] of a.brazos.entries()){
  const meta=metas[i],inicial=arranque.brazos[i]
  hombro.heredar()
  // La clavícula adelanta el hombro cuando se estira la mano. Se reservan
  // unos grados de flexión para que el codo no cambie de lado en la subida.
  const deseo=meta.clone().sub(hombro.p),exceso=deseo.length()-.502
  const origen=hombro.p.clone()
  if(exceso>0){
   const ceder=exceso*suave(exceso,0,.071)
   const limite=ceder<.034?ceder:.034+.017*Math.tanh((ceder-.034)/.017)
   hombro.p.addScaledVector(deseo.normalize(),mezclar(ceder,limite,suave(t,.16,.532)))
  }
  const empuje=suave(t,1.924,2.669)
  const direccion=V(mezclar(.972,.74,empuje)*s,-.734,mezclar(.22,.84,empuje)).applyQuaternion(a.torso.q)
  if(i===1)direccion.copy(V(-.89,-.64,1).lerp(direccion,empuje))
  const {c:articulacion,extremo,error}=bisagra(hombro.p,meta,brazo,antebrazo,direccion)
  hombro.orientar(hombro.p,articulacion,bajo,a.torso.q)
  codo.orientar(articulacion,extremo,mano,angulos(a.torso.q,hombro.q,.69))
  if(f<1){
   hombro.p.copy(pesar(origen,hombro.p,f))
   hombro.p.sub(origen).clampLength(0,.051).add(origen)
   hombro.q.copy(angulos(inicial.hombro.q,hombro.q,f))
   codo.q.copy(angulos(inicial.codo.q,codo.q,f**.84))
   codo.p.copy(hombro.local(0,-brazo,0))
  }
 }
 const palmas=a.palmas()
 const sujeto=[t>=HITO.tomar,t>=HITO.recoger]
 tender(c,palmas.map((p,i)=>sujeto[i]?p:null))
 medidas.manos=palmas.map((p,i)=>({
  recoge:sujeto[i],meta:p.distanceTo(metas[i]),
  rienda:sujeto[i]?p.distanceTo(c.riendas[i].anillas.at(-1).p):null
 }))
}
function reposo(a){
 return {cadera:guardar(a.cadera),torso:guardar(a.torso),cabeza:guardar(a.cabeza),
   palmas:a.palmas(),
   brazos:a.brazos.map(({hombro,codo})=>({hombro:guardar(hombro),codo:guardar(codo)})),
   piernas:a.piernas.map(({muslo,pantorrilla,pie})=>({muslo:guardar(muslo),pantorrilla:guardar(pantorrilla),pie:guardar(pie)}))}
}
// El tiempo de transferencia recorre el mismo camino al revés al desmontar.
// El jinete y el caballo comparten la misma referencia local en todo momento.
export function montar(a,c,m,base,piso=suelo,fase=DURACION){
 const t=clave(fase)
 const medidas={fase,clave:t,botas:[],manos:[],asiento:null}
 if(t<1.552||!a.neutral){
  andar(a,base,costado(base,piso),piso,m.horas,0)
  a.neutral=reposo(a)
 }
 const arranque=a.neutral,sentada=sentado(c,m)
 cambiarSilla(a,c,m,t,arranque,sentada)
 apoyos(a,c,m,t,arranque,medidas,base,piso)
 coger(a,c,t,arranque,sentada,medidas)
 if(t>=HITO.silla)medidas.asiento=a.cadera.p.distanceTo(sentada.pelvis.p)
 medidas.elevacion=sentada.alzarse
 a.rig.actualizar()
 return medidas
}
