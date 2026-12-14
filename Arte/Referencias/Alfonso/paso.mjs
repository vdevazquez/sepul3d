// La lectura geométrica se superpone a las posiciones del simulador de partida sin alterar sus colisiones.
import {World,spawn,bearing,C} from '../../../PrototipoWeb/motor.js'
import {main,hill,pasoLab as L,wall,dist,closest,places,height,nearObstacle,clear,invadido} from '../../../PrototipoWeb/geo.js'
import {cuello} from '../../../PrototipoWeb/contactoMula.js'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync,readdirSync} from 'node:fs'
import assert from 'node:assert/strict'
const base=new URL('./',import.meta.url)
const ruta=s=>new URL(s,base)
const pru='../../../Pruebas/', web='../../../PrototipoWeb/'
const data=s=>readFileSync(ruta(s),'utf8'),leer=s=>JSON.parse(data(s))
const geometria=leer('Ocupacion.json').ocupacion
const faces=geometria.reserva_observacional
const enJuego=spawn().plano===10
const pol=enJuego?leer('PrismasPeana.json')[0].puntos:faces.limite.puntos
const guion=k=>new Function('return ('+data(pru+k)+'\n)')()
const sha=k=>createHash('sha256').update(data(k)).digest('hex')
const fuentes=['Ocupacion.json',pru+'reproducir.js',pru+'maniobra.js',...['geo.js','motor.js','contactoMula.js','lugares.json','control.json','contornos.json','transeuntes.js'].map(s=>web+s)]
if(enJuego)fuentes.push('PrismasPeana.json','Prismas.json')
const huellas=Object.fromEntries(fuentes.map(k=>[k,sha(k)]))
const media=[10.95,76.27]
const bordes=pol.map((a,i)=>[a,pol[(i+1)%pol.length]])
const lado=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
const dpto=(p,a,b)=>dist(p,closest(p,a,b))
const superior=geometria.comprobacion_alta.puntos
const aristasAltas=superior.map((a,i)=>[a,superior[(i+1)%superior.length]])
function punto(p,segmentos=bordes){
 let r=Infinity,s=0,fuera=false
 for(const [a,b] of segmentos){
  const v=Math.sign(lado(a,b,p))
  if(s&&s*v<0)fuera=true
  if(v)s=v
  r=Math.min(r,dpto(p,a,b))
 }
 return fuera?r:-r
}
function tramo(a,b,segmentos=bordes){
 let m=Math.min(punto(a,segmentos),punto(b,segmentos))
 if(m<0)return m
 for(const [p,q]of segmentos){
   if(lado(a,b,p)*lado(a,b,q)<0&&lado(p,q,a)*lado(p,q,b)<0)return 0
   m=Math.min(m,dpto(p,a,b),dpto(q,a,b))
 }
 return m
}
function resumen(nombre){
 const x={nombre,n:0,menor:{},choques:{}}
 const control=(id,d,p,t)=>{
  if(!(id in x.menor)||d<x.menor[id].m)x.menor[id]={m:d,p:[...p],t}
  if(d<=0)x.choques[id]=(x.choques[id]||0)+1
 }
 x.tic=(w,v,t)=>{
  const d=w.data
  x.n++
  if(dist(d.p,media)<18){
   control('pie',punto(d.p)-C.radioElvira,d.p,t)
   control('camara',punto(v.position)-.12,[...v.position,v.z],t)
   control('brazo',tramo(d.p,v.position)-.12,[...v.position,v.z],t)
  }
  if(dist(d.m,media)<18){
   control('mula',punto(d.m)-C.radioMula,d.m,t)
   const a=cuello(d.m,d.ma)
   for(const [id,c]of [['cabeza',a],['grupa',a[3].grupa],['costado',a[3].flanco]])
    control(id,tramo(c[0],c[3].extremo)-c[1],d.m,t)
  }
  for(const id of w.state.activos){
   const p=w.pos[id]
   if(dist(p,media)<18)control(id,punto(p)-.257,p,t)
  }
  for(const [k,i]of w.vecinos.gente.entries())if(i?.p&&dist(i.p,media)<18)control('vecino'+(k+1),punto(i.p)-.257,i.p,t)
 }
 return x
}
globalThis.window=globalThis
function reproduccion(cruce){
 const w=new World(spawn()),d=w.data
 const control=guion('reproducir.js'),q=resumen(cruce?'Cruces':'Ruta')
 globalThis.game={w,main,hill,opt:{eye:false,gentle:false},stage:{resize(){}},
  applyLayers:()=>assert(w.configure(false,true)),tick:(dt,u)=>w.step(dt,u),draw:()=>{
    const v=w.camera(0,false,false)
    q.tic(w,v,i/60)
    if(i===5100){
      const p=leer(pru+'Web/Sondas/ruta_085.00.json')
      q.segundo85={p:[...d.p],camara:[...v.position,v.z],diferencia_pie_m:dist(d.p,p.punto),diferencia_camara_m:Math.hypot(dist(v.position,p.camara),v.z-p.camara[2])}
    }
   }}
 if(cruce)guion('maniobra.js')()
 control({kind:'ruta'})
 for(let k=1;k<=7000&&legs;k++)advance(k)
 q.llegada=record.at(-1);q.pulsos=record.length-1
 assert(q.llegada[1]>186&&record.slice(0,-1).every(x=>x[1]===true))
 return q
}
const dir=pru+'Mision/Partidas/', part=s=>dir+readdirSync(ruta(dir)).find(k=>k.startsWith(s))
const lista=readdirSync(ruta(dir)).filter(k=>k.endsWith('.json'))
function guardados(){
 const q=resumen('Partidas')
 for(const name of lista){
  const w=new World(leer(dir+name))
  q.tic(w,w.camera(0),name.slice(0,2))
 }
 return q
}
function marcha(dir,hz,sacos){
 const d=leer(part('05'))
 if(sacos===0)d.s.sacos.S2='corral'
 if(sacos===2)d.s.sacos.S1='mula'
 d.lab=true;d.entry=-1;d.t=0;d.s.ramal=true;delete d.paseo;delete d.rondaLope
 const a=dir>0?141:181.5,b=dir>0?182:141
 d.p=L.at(a);d.a=d.yaw=bearing(d.p,L.at(a+dir*2))
 d.m=L.at(a-dir*(dir>0?1.8:1.9));d.ma=d.yaw
 const w=new World(d),q=resumen((dir>0?'ida':'vuelta')+' '+hz+' Hz '+sacos)
 w.startWalk(L,dir,1.65,b)
 for(let k=1;k<=hz*65;k++){
  w.step(1/hz)
  q.tic(w,w.camera(1/hz),k/hz)
  if(!w.follow)break
 }
 q.fin=L.near(d.p).m;q.exito=Math.abs(q.fin-b)<.4
 return q
}
function accesos(){
 const w=new World(spawn())
 w.data.lab=true;w.configure(false,true);w.updateNPCs()
 const [base,r]=w.fixed.find(k=>k[0]===places.corral)
 const q={eje:base,radio_m:r,margen_m:punto(base)-r,muestreados:0,alcanzables:0,incompatibles:0,zonas:[],camaras:0,crucesCamara:0,corteBrazo:0,toqueBase:0,toquePrisma:0,toqueReservaAlta:0,menorAltura:Infinity,menorFranja:Infinity}
 const br=12
 const oeste=Array.from({length:br},()=>[0,0])
 for(let h=0;h<72;h++)for(let k=0;k<=14;k++){
  const d0=r+C.radioElvira+.005+(C.alcance-r-C.radioElvira-.015)*k/14
  const a=h*Math.PI/36
  const p=[base[0]+d0*Math.cos(a),base[1]+d0*Math.sin(a)]
  q.muestreados++
  if(wall(p,C.radioElvira,true)||invadido(p,C.radioElvira)||w.solid.some(o=>nearObstacle(p,o,C.radioElvira))||!clear(p,base,.08,true))continue
  const tramo=Math.floor(h/(72/br))
  q.alcanzables++;oeste[tramo][0]++
  if(punto(p)<=C.radioElvira){q.incompatibles++;oeste[tramo][1]++;continue}
  w.data.p=p;w.data.yaw=w.data.a=bearing(p,base);w.arm=1;w.side=0
  for(let i=0;i<90;i++)w.camera(1/60)
  const v=w.camera(0)
  q.camaras++
  if(punto(v.position)<=.12)q.crucesCamara++
  if(punto(p)>.12&&tramoDist(p,v.position)<=.12){
   q.corteBrazo++
   // Cota más baja del rayo central cuando discurre a menos de 12 cm del prisma en planta.
   const x=p[0],y=p[1],ox=v.position[0]-x,oy=v.position[1]-y,z=height(p)+C.ojo
   let lo=0,hi=1
   for(let i=0;i<36;i++){
    let a=lo+(hi-lo)/3,b=hi-(hi-lo)/3
    if(punto([x+a*ox,y+a*oy])<punto([x+b*ox,y+b*oy]))hi=b
    else lo=a
   }
   const min=(hi+lo)/2, adentro=t=>punto([x+t*ox,y+t*oy])<=.12
   assert(adentro(min))
   let ini=v.z>z?0:1,fin=min
   for(let j=0;j<38;j++){const k=(ini+fin)/2;if(adentro(k))fin=k;else ini=k}
   const altura=z+fin*(v.z-z)-.12
   if(altura<=geometria.base_z_max_por_C3)q.toqueBase++
   if(altura<=geometria.cota_maxima_C4){
    q.toquePrisma++
    if(tramoDist(p,v.position,aristasAltas)<=.12)q.toqueReservaAlta++
   }
   q.menorAltura=Math.min(q.menorAltura,altura)
   q.menorFranja=Math.min(q.menorFranja,altura-geometria.base_z_max_por_C3)
  }
 }
 q.zonas=oeste
 return q
}
const tramoDist=tramo
const informe={nota:enJuego?'Ensayo con las huellas de Curva y Peana en juego. Se mide la proximidad en planta, independientemente de la cota. Las cifras de cota C3 y C4 alargan en vertical el contorno para comprobar sensibilidad.':'Ensayo de superposición en planta con el polígono exterior de reserva, sin añadirlo a juego. Todas las distancias son después de restar el radio indicado.',fuentes:huellas,
    reproducciones:[reproduccion(false),reproduccion(true)],partidas:guardados(),marchas:[],corral:accesos()}
for(const d of [-1,1])for(const hz of [30,60,120])for(const s of [0,1,2])informe.marchas.push(marcha(d,hz,s))
if(enJuego){informe.plano=10;assert(informe.marchas.every(x=>x.exito));assert(informe.reproducciones.every(x=>Object.keys(x.choques).length===0));assert.equal(informe.corral.incompatibles,0)}
const cams=leer('../../Geometria/Opticas.json')
assert(cams.C95)
informe.camaras=Object.entries(cams).map(([id,{xyz}])=>({id,xyz,hueco_m:punto(xyz)-.12})).sort((a,b)=>a.hueco_m-b.hueco_m).slice(0,5)
for(const [k,h]of Object.entries(huellas))assert.equal(h,sha(k),k+' cambió durante la prueba')
const text=JSON.stringify(informe,(k,v)=>typeof v==='number'?+v.toFixed(6):v,1)
if(process.argv[2])writeFileSync(process.argv[2],text+'\n')
else console.log(text)
