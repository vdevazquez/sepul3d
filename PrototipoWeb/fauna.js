// Síntesis propia de proximidad. La sesión sonora no entra en el guardado.
// Los búferes mono se comparten por contexto y se generan al primer uso.
import {clear,dist,height} from './geo.js'

const memorias=new WeakMap(),bibliotecas=new WeakMap(),relojes=new WeakMap()
const {PI,sin,cos,min,max,exp,abs,hypot}=Math,tau=2*PI,sr=24000
const ovejas=['oveja1','oveja2','oveja3']
const suave=(i,f,x)=>{
 const u=min(1,max(0,(x-i)/(f-i)))
 return u*u*(3-2*u)
}
const azar=semilla=>()=>((semilla=semilla*16807%2147483647)/1073741824)-1
// Resonador de pico unitario. Coeficientes constantes mientras suena una voz.
function banda(hz,Q){
 const w=tau*hz/sr,a=sin(w)/(2*Q),g=a/(1+a),b=2*cos(w)/(1+a),d=(a-1)/(1+a)
 let z=0,y=0
 return x=>{const f=g*x+z;z=b*f+y;y=d*f-g*x;return f}
}
// Pulso glotal asimétrico, con área neta nula. La anchura de cierre
// controla el timbre entre una vocal nasal y un balido abierto.
const pulso=(x,a,b)=>x<a?sin(PI*x/a):x<a+b?-a/b*sin(PI*(x-a)/b):0

function* generar(tipo,variante){
 const oveja=tipo==='balido',ronco=tipo==='resoplido'
 const rnd=azar(722751+variante*231173+(oveja?1021:ronco?217:874))
 const largo=oveja?[.94,1.08,.825][variante]:ronco?1.013+.091*variante:.56+.084*variante
 const onda=new Float32Array(Math.round(largo*sr))
 const raiz=oveja?[239,314,194][variante]:ronco?86+7*variante:89-4*variante
 const nariz=banda(oveja?426:229,1.91),f1=banda(oveja?728+variante*77:441,3.45)
 const f2=banda(oveja?1820-variante*125:1090,3.9),f3=banda(oveja?2840:2180,3.2)
 const aire=banda(oveja?2280:1050,.82)
 let pico=0,glotis=0,presion=0,inestable=0,vibrato=0,ruido=0,ciclo=0,irregular=0
 for(let i=0;i<onda.length;i++){
   const t=i/sr,u=t/largo,r=rnd()
   inestable=.993*inestable+.007*r
   ruido=.76*ruido+.24*r
   const viento=aire(r)
   let valor
   if(oveja){
     const abre=suave(.047,.212,u)*(1-.59*suave(.73,.96,u))
     vibrato+=tau*(7.58+variante*.99+1.24*sin(9.3*u)+7.3*inestable)/sr
     const f=raiz*(.79+.31*suave(.05,.242,u)-.26*suave(.54,.99,u)
          +.064*sin(vibrato+.4)+.036*sin(tau*(1.46+variante*.25)*t)
          +.392*inestable+.043*irregular+.061*sin(2.07*vibrato))
     glotis+=f/sr
     if(glotis>=1){glotis--;irregular=rnd();ciclo=1-ciclo}
     const g=pulso(glotis,.374,.206-.102*abre+.024*irregular)
     const temblor=.76+.216*sin(vibrato)+.126*sin(vibrato*2.08)
     const ex=g*(temblor+.17*irregular-.13*ciclo)+.238*ruido
     const resonancia=nariz(ex)*(.976-.71*abre)+f1(ex)*(.16+.96*abre)+f2(ex)*(.26+.78*abre)+f3(ex)*.418
     const pausa=[.59,.42,.71][variante]
     const env=suave(0,.091,u)*(1-suave(.721,1,u))*(1-.58*exp(-((u-pausa)**2)/.0024))
     valor=env*(resonancia+.054*g+.149*viento)
   }else{
     // Soplo corto por los ollares. Una señal irregular modula el chorro
     // y añade un cierre más marcado al recuperar el aire tras la carga.
     vibrato+=tau*(25.4-12*u+2.8*variante+19*inestable)/sr
     const f=raiz*(.97+.39*suave(.126,.264,u)-.61*suave(.33,.814,u)
         +.098*sin(vibrato*.39)+.42*inestable+.082*irregular)
     glotis+=f/sr
     if(glotis>=1){glotis--;irregular=rnd();ciclo=1-ciclo}
     presion+=tau*(3.25+.7*variante+u)/sr
     const suelta=suave(.12,.263,u)*(1-suave(.34,.762,u))
     const flutter=.76+(ronco?.414:.104)*sin(vibrato)+.122*sin(2.05*vibrato)
     const g=pulso(glotis,.35,.175+.042*irregular)*(.88+.21*irregular-.23*ciclo)
     const ex=(.948*ruido+.23*r)*flutter+g*suelta*(ronco?.213:.036)*(1+.24*sin(presion))
     const resonancia=nariz(ex)*.892+f1(ex)*.523+f2(ex)*.351+f3(ex)*.192
     const ataque=ronco?.109+.04*variante:.21-.039*variante
     const soplo=suave(0,ataque,u)*(1-suave(.228,1,u))*(1-(ronco?.73:.096)*exp(-((u-.456)**2)/.0055))
     const env=soplo*(1+.127*sin(presion))
     valor=env*(resonancia+.096*viento*flutter)
   }
   onda[i]=valor;pico=max(pico,abs(valor))
   if((i+1)%1792===0)yield
 }
 for(let i=0;i<onda.length;i++)onda[i]/=pico
 return onda
}

// Cada paso previo a una reacción prepara una fracción de la muestra.
// Los 1.792 puntos cubren incluso el retardo breve del ajuste de cinchas.
function muestra(c,tipo,variante,completa=false){
 let coleccion=bibliotecas.get(c)
 if(!coleccion){coleccion=new Map();bibliotecas.set(c,coleccion)}
 const llave=tipo+variante
 let trabajo=coleccion.get(llave)
 if(!trabajo){trabajo=generar(tipo,variante);coleccion.set(llave,trabajo)}
 if(!trabajo.next)return trabajo
 do{
   const bloque=trabajo.next()
   if(bloque.done){
     const a=bloque.value,b=c.createBuffer(1,a.length,sr)
     b.getChannelData(0).set(a)
     coleccion.set(llave,b)
     return b
   }
 }while(completa)
}

function nivel(w,id,alcance){
 const {p,m,yaw,s,lab}=w.data,q=id==='mula'?m:w.pos[id]
 const x=q[0]-p[0],y=q[1]-p[1],horizontal=hypot(x,y)
 const distancia=hypot(horizontal,height(q)-height(p)+(id==='mula'?-.18:-.86))
 const pan=.81*(x*cos(yaw)-y*sin(yaw))/max(.9,horizontal)
 const visible=distancia<alcance&&clear(p,q,.14,lab)
 const noche=s.minuto<360||s.minuto>=1200
 const caida=(1-suave(.64*alcance,alcance,distancia))/(1+(distancia/4.6)**1.55)
 return {distancia,pan,visible,vol:caida*(noche?.57:1)*(visible?1:.24),hz:visible?6400/(1+distancia*.059):950}
}
function cortar(estado,t){
 const voz=estado?.voz
 if(!voz)return
 if(t<voz.fin){
   voz.g.gain.setTargetAtTime(0,t,.012)
   voz.origen.stop(t+.075)
 }
 estado.voz=null
}
function seguir(estado,w,t){
 const v=estado.voz
 if(!v)return
 if(t>=v.fin){estado.voz=null;return}
 if(w.data.s.ovejas.includes(v.id)){cortar(estado,t);return}
 if(t<v.actualizar)return
 const n=nivel(w,v.id,v.alcance)
 v.g.gain.setTargetAtTime(n.vol*v.factor,t,.04)
 v.lado.pan.setTargetAtTime(n.pan,t,.04)
 v.filtro.frequency.setTargetAtTime(n.hz,t,.06)
 v.actualizar=t+.109
}
function emitir(estado,sound,w,t,id,tipo,motivo,variante,factor,alcance){
 const c=sound.c,n=nivel(w,id,alcance)
 if(n.vol<.018)return
 const b=muestra(c,tipo,variante,true)
 // Una respiración no desplaza al resto de la mezcla. El mismo bus principal
 // lleva los controles de volumen, la compresión y el envío de eco del juego.
 const origen=c.createBufferSource(),g=c.createGain(),filtro=c.createBiquadFilter(),lado=c.createStereoPanner()
 const velocidad=1+estado.rnd()*.043-(id==='mula'?.013*w.state.carga:0)
 origen.buffer=b;origen.playbackRate.value=velocidad
 filtro.type='lowpass';filtro.frequency.value=n.hz;filtro.Q.value=-.8
 g.gain.value=n.vol*factor;lado.pan.value=n.pan
 origen.connect(filtro).connect(g).connect(lado).connect(sound.out)
 if(sound.echo)lado.connect(sound.echo)
 const inicio=t+.009+n.distancia/343,fin=inicio+b.duration/velocidad
 origen.start(inicio)
 estado.voz={id,origen,g,lado,filtro,factor,alcance,fin,actualizar:inicio+.112}
 estado.libre=estado.reloj+b.duration/velocidad+1.08
 return {id,tipo,motivo,variante,inicio,fin,ganancia:g.gain.value,pan:n.pan,distancia:n.distancia,visible:n.visible}
}

// Llamar desde el mismo paso que Sound.tick. El resultado se reserva para
// las pruebas y solo existe cuando se ha iniciado una nueva emisión.
export function oirAnimales(sound,w,dt){
 const c=sound?.c
 if(!c||!sound.out||!w?.data||!Number.isFinite(dt)||dt<=0)return
 const offline=c.state==='suspended'&&typeof c.startRendering==='function'
 let e=memorias.get(sound)
 const instante=offline?(relojes.get(c)??c.currentTime):c.currentTime
 if(offline)relojes.set(c,instante+dt)
 const {s,p,m,t}=w.data
 if(!sound.enabled||(!offline&&c.state!=='running')||s.escena!=='calle'){
   if(e){cortar(e,instante);memorias.delete(sound)}
   return
 }
 const carga=w.state.carga
 if(!e||e.c!==c||e.w!==w||t<e.t||s.dia!==e.dia){
   if(e)cortar(e,instante)
   e={c,w,t,dia:s.dia,reloj:0,libre:0,rnd:azar(47071+139*s.dia),voz:null,
     ramal:s.ramal,carga,paso:0,serie:0,siguiente:carga?6.7:9.6,mula:Infinity,balido:Infinity,
     dentro:false,cuenta:s.ovejas.length,anterior:'',busca:s.buscaOvejas,pendiente:null}
   memorias.set(sound,e)
 }
 e.t=t;e.reloj+=dt
 const ahora=e.reloj
 seguir(e,w,instante)
 const cerca=dist(p,m)<11
 if(cerca&&!e.dentro)e.mula=ahora+3.4+e.rnd()*.72
 if(cerca){
   if(carga!==e.carga)e.pendiente={cuando:ahora+.31,motivo:carga>e.carga?'cargar':'descargar'}
   else if(s.ramal&&!e.ramal)e.pendiente={cuando:ahora+.38,motivo:'ramal'}
   e.paso+=max(0,w.ms||0)*dt
 }else{e.paso=0;e.pendiente=null}
 e.carga=carga;e.ramal=s.ramal;e.dentro=cerca
 let elegida=null,radio=20
 for(const id of ovejas){
   if(s.ovejas.includes(id))continue
   const d=dist(p,w.pos[id])
   if(d<radio){radio=d;elegida=id}
 }
 if(!elegida)e.balido=Infinity
 else if(s.ovejas.length>e.cuenta||(!e.busca&&s.buscaOvejas))e.balido=ahora+1.23
 else if(e.balido===Infinity)e.balido=ahora+(s.buscaOvejas?.75:2.86)+.34*e.rnd()
 e.busca=s.buscaOvejas;e.cuenta=s.ovejas.length
 // Alternar ovejas solo cuando ambas están próximas, respetando la búsqueda.
 if(elegida&&elegida===e.anterior){
   for(const id of ovejas){
     if(id!==elegida&&!s.ovejas.includes(id)&&dist(p,w.pos[id])<min(12,radio+5)){elegida=id;break}
   }
 }
 if(cerca)muestra(c,e.pendiente?.motivo==='cargar'?'resoplido':'resuello',e.serie%3)
 if(elegida)muestra(c,'balido',ovejas.indexOf(elegida))
 if(ahora<e.libre||e.voz)return
 if(cerca&&e.pendiente&&ahora>=e.pendiente.cuando){
   const {motivo}=e.pendiente;e.pendiente=null
   e.paso=0;e.mula=ahora+17+e.rnd()*4
   e.siguiente=carga?6.2:10.1
   const tipo=motivo==='cargar'?'resoplido':'resuello'
   return emitir(e,sound,w,instante,'mula',tipo,motivo,e.serie++%3,.019,11)
 }
 if(elegida&&ahora>=e.balido){
   e.anterior=elegida;e.balido=ahora+(s.buscaOvejas?10.3:19.4)+e.rnd()*2.6
   return emitir(e,sound,w,instante,elegida,'balido',s.buscaOvejas?'buscar':'cercania',ovejas.indexOf(elegida),.021,20)
 }
 if(cerca&&(e.paso>=e.siguiente||(ahora>=e.mula&&w.ms<.16))){
   const marcha=e.paso>=e.siguiente
   e.paso=0;e.siguiente=(carga?7.4:10.9)+1.55*e.rnd()
   e.mula=ahora+20.4+e.rnd()*5.6
   return emitir(e,sound,w,instante,'mula','resuello',marcha?'marcha':'reposo',e.serie++%3,
      marcha?.012+.0019*carga:.015,11)
 }
}
