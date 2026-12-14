// Recorridos de entrada WASD, apuntado y rueda en la galería. Prueba aislada con el ciclo de render real.
import {registerHooks} from 'node:module'
import {readFileSync as leer,writeFileSync as guardar} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve,dirname,join} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {gzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const [codigo='Marcha']=process.argv.slice(2)
assert.ok(['Marcha','Cruce','Extremo','Denso'].includes(codigo))
const cruza=codigo!=='Marcha'
const D=dirname(fileURLToPath(import.meta.url))
const H=dirname(D)
const Web=resolve(H,'../../../PrototipoWeb')
const file=n=>pathToFileURL(join(Web,n+'.js')).href
const hash=p=>createHash('sha256').update(leer(p)).digest('hex')
const directorio=process.cwd()
const techo=join(H,'techo.js')
const origen=leer(join(Web,'motor.js'),'utf8')
const fuente=process.argv.includes('--previa')?(await import('./variante.mjs')).sinAmortiguacionInterior(origen):origen
const juego=leer(join(Web,'juego.js'),'utf8')
const tecladoTemporal=juego.includes('tecladoJuego.muestra(instante)')
const punteroTemporal=juego.includes('tecladoJuego.mirar(instante,w.data)')
const teclado=tecladoTemporal?(await import(file('teclas'))).teclado:null
const lector=juego.slice(juego.indexOf('function input(dt'),juego.indexOf('function hud(force=false){'))
assert.ok(lector.includes('const turn=2*')&&juego.includes('w.camera(1/60,opt.eye,opt.gentle)'))
const controles=(new Function('return '+juego.match(/const defaults=(\{[^}\n]+\})/)[1]))()
const cargar=new Function('opt','w','keys','held','clamp','dt','tecladoJuego','instante','let menu=false,delivering=false,padMode=false,padLast=[]; const navigator={getGamepads:()=>[]};\n'+lector+'\nreturn input(dt,keys,instante)')
// Solo lectura de valores de paso. El cálculo de cámara y los mandos se ejercitan sin reemplazar sus fórmulas.
const preparar=fuente
  .replace('if(galeria)fraction=Math.min','globalThis.__apoyo=fraction; if(galeria)fraction=Math.min')
  .replace('  this.arm=Math.min(fraction,this.arm+', '  globalThis.__datos=[dt,galeria,galeria?globalThis.__apoyo:fraction,fraction,eye,endY,length,pitch,this.side,this.pan,d.yaw,d.pitch,this.slope,d.p[0],d.p[1],target[0],target[1],this.arm,this.speed,lowMotion?1:0];\n  this.arm=Math.min(fraction,this.arm+')
assert.ok(preparar.includes('globalThis.__apoyo=')&&preparar.includes('globalThis.__datos=['))
registerHooks({load(url,c,siguiente){
 if(url===file('motor'))return {format:'module',shortCircuit:true,source:preparar}
 return siguiente(url,c)
}})
const {World,spawn,C,bearing}=await import(file('motor'))
const {height,wall,dist,clamp,invadido,cameraRay}=await import(file('geo'))
const e=JSON.parse(leer(join(H,'Escaparate.json')))
const punto=(u,v)=>e.origen.map((a,i)=>a+e.eje[i]*u+e.exterior[i]*v)
const U=bearing(e.origen,punto(1,0)),V=bearing(e.origen,punto(0,1))
const base=[
 ['Pilares',4.8,1.24,U,[[1.72,'W!'],[.47,'']]],
 ['Medianera',8.37,4.27,V+Math.PI,[[1.28,'W!'],[.48,'']]],
 ['Lateral',4.8,1.24,V,[[1.54,'A!'],[.45,'D'],[.87,'D!'],[.38,'']]],
 ['Puente',8.37,4.27,U,[[1.19,'A!'],[.57,'S'],[.64,'D!'],[.5,'']]],
 ['Atras',5.04,.89,U+Math.PI,[[1.68,'S!'],[.36,''],[.85,'W!']]],
 ['Zeta',5.31,.86,U,[[.68,'W!'],[.28,'WD!'],[.62,'W!'],[.38,'WA!'],[.47,'S'],[.26,'']]],
 ['Hacia plaza',7.05,.86,V,[[2.6,'W!'],[.38,''],[.57,'S']]],
 ['Hacia vigas',7.05,8.85,V+Math.PI,[[2.39,'W!'],[.44,'S']]],
 ['Flechas',6.78,1.02,U,[[.5,'W'],[.97,'W>'],[.7,'WA>'],[.93,'D<'],[.31,'']]],
 ['Esquina 17',7.2,4.21,V,[[.69,'A'],[.28,'SD'],[.81,'D!'],[.44,'W>'],[.52,'S<']]],
 ['Acera',9.18,3.8,U+Math.PI,[[1.08,'W!'],[.25,'WD!'],[.41,'D!'],[.37,'A!'],[.5,'']]],
 ['Rueda',7.02,1.84,V,[[.25,'W',0,0,-580],[.57,'W!',0,0,-360],[.69,'WD',0,0,1240],[.45,'W',0,0,150],[.68,'A']]],
 ['Arrastre',7.02,1.22,V,[[.31,'W'],[.76,'W!',490],[.63,'AS!',-630],[.35,'S!'],[.69,'D',420]]],
 ['Trote y giro',8.34,3.96,V+Math.PI,[[.87,'W!'],[.34,'WD!',-260],[.51,'S!',360],[.6,'A!',430],[.44,'']]],
 ['Altura',5.3,1.14,U,[[.6,'W+'],[.73,'W!+'],[.51,'!->'],[.69,'A!-'],[.48,'-']]],
 ['Bajo',8.06,1.75,U+Math.PI,[[.54,'W-'],[.42,'WD-'],[.44,'W!'],[.6,'W!-'],[.4,'+']]],
 ['Contraste',7.1,3.95,V+Math.PI,[[.25,''],[1.19,'',-660],[.88,'',770],[.58,'',410],[.5,'']]],
 ['Dos vueltas',8.22,1.17,U,[[2,'',1571],[2,'',-1571]]],
 ['Pilar cerca',8.27,1.23,V,[[.95,'',1520],[.54,'',-785],[.67,'',805]]],
 ['Centro',4.7,1.08,U,[[1,'',-1571],[1,'',1571]]]
]
const planes=[]
if(!cruza){
for(const hz of [30,60,120])for(const t of base)planes.push({hz,t,pitch:.225,zoom:3.65,clase:'WASD'})
for(const [pitch,zoom]of [[.85,5.25],[-.29,4.7],[.225,5.9]])for(const t of base.slice(2))planes.push({hz:60,t,pitch,zoom,clase:'Extremo'})
for(const pitch of [.225,.86])for(const t of base.filter((v,i)=>[0,1,7,10,12,14,16,17].includes(i)))planes.push({hz:60,t,pitch,zoom:4.7,suave:true,clase:'Suave'})
}else{
const puertas=JSON.parse(leer('Pasos.json'))
const opciones=[['W',0,1],['A',-1,0],['S',0,-1],['D',1,0],['WA',-1,1],['WD',1,1],['SA',-1,-1],['SD',1,-1]]
for(const {tramo,code,datos}of puertas){
 const segmentos=datos.filter(p=>Math.min(...p.despeje)>=.95&&(tramo!=="hacia20"||p.m<6.99))
 if(!segmentos.length)continue
 const zona=codigo==='Denso'?segmentos.filter((x,i)=>i%8===0||i+1===segmentos.length):[...new Set([segmentos[0],segmentos[segmentos.length>>1],segmentos.at(-1)])]
 for(const [j,g]of zona.entries())for(const ida of [true,false]){
  const dir=g.rumbo+(ida?0:Math.PI)
  const cambios=codigo==='Extremo'?[[30,.85,5.25],[30,-.29,4.7],[30,.225,5.9]]:[[60,.225,3.65]]
  for(const [hz,pitch,zoom]of cambios)for(const [orden,x,y]of opciones){
    const mirada=dir-Math.atan2(x,y)
    const lateral=ida?-1:1
    const du=tramo==='esquina17'?-1:tramo==='hacia20'?1:0,dv=tramo==='plaza'?1:tramo==='pared'?-1:0
    const u=g.uv[0]+lateral*du*.93,v=g.uv[1]+lateral*dv*.93
    const nombre=[tramo,code,j,ida?'salida':'entrada',orden].join('_')
    const t=[nombre,u,v,mirada,[[.83,orden+'!']]]
    planes.push({hz,t,pitch,zoom,clase:'WASD',inicio:g.uv,dir,ida})
  }
 }
}
}
const all=[],trayectoria=[],registros=[],puntos=[],salida=[]
const datos={metodo:'Entrada con la función input de juego.js, sin mando conectado. Paso y cámara a 60 Hz en acumulador y una lectura de cámara con dt cero para cada fotograma. La captura de métricas se limita a lectura de estado.',techo:hash(techo),huellas:Object.fromEntries(['motor','juego','viraje','distancia','geo','borde'].map(k=>[k,hash(join(Web,k+'.js'))])),registros}
datos.huellas.motor=createHash('sha256').update(fuente).digest('hex')
const n=v=>Math.round(v*1e7)/1e7
const {observatorio}=await import('./optica.mjs')
const estudio=cruza?null:await observatorio(Web,C)
const acciones={W:'up',A:'left',S:'down',D:'right','!':'run'}
const flechas={'<':'ArrowLeft','>':'ArrowRight','+':'ArrowDown','-':'ArrowUp'}
let choques=0,rayos=0,cuerpo=0,menor=Infinity,mayor=0
for(const plan of planes){
 const {hz,t,pitch,zoom,suave=false,clase}=plan
 const [nombre,u,v,yaw,tramos]=t
 const d=spawn();d.lab=true;d.entry=-1;d.p=punto(u,v);d.a=plan.dir??yaw;d.yaw=yaw
 d.zoom=zoom;d.pitch=pitch;d.trail=[]
 assert.ok(!wall(d.p,C.radioElvira,true)&&!invadido(d.p,C.radioElvira),nombre+' inicio ocupado '+JSON.stringify(d.p))
 const w=new World(d),s=1/60,dt=1/hz
 estudio?.nuevo(w)
 const reg=registros.length,a=trayectoria.length,teclas=Object.create(null),entrada=teclado?.()
 let acum=0,instante=0,vuelta=0
 function registrar(f,muestra){
  const z=height(d.p),p=f.position
  const radio=dist(d.p,p),l=Math.hypot(radio,f.z-(z+1.38))
  const estado=globalThis.__datos
  all.push([reg,muestra?trayectoria.length:-1,...estado,...p,f.z,f.yaw,f.pitch,f.presencia].map(n))
  if(!muestra)return
  estudio?.mirar(f,w)
  trayectoria.push([reg,...d.p,z,...p,f.z,1.38,f.yaw,f.pitch,d.a,d.ma,instante].map(n))
  menor=Math.min(menor,f.z-height(p))
  if(trayectoria.length>a+1)mayor=Math.max(mayor,Math.abs(z-trayectoria.at(-2)[3]))
  salida.push([f.presencia,w.speed,d.yaw,d.pitch,w.arm,estado[1],estado[2],estado[3],l,radio,vuelta].map(n))
  if(wall(d.p,C.radioElvira-.0005,true)||invadido(d.p,C.radioElvira-.0005))cuerpo++
  const golpe=wall(p,.19,true,f.z)
  if(golpe||f.z<height(p)+.126){
    choques++
    puntos.push({reg,j:trayectoria.length-1,obstaculo:golpe?.id??'suelo',distancia:golpe?.d??(f.z-height(p)),lente:[...p,f.z],pie:d.p.slice(),fraccion:w.arm,presencia:f.presencia})
  }
  if(cameraRay(d.p,z+1.38,p,f.z,true,w.fixed,true)<.999999)rayos++
 }
 // Asentar el encuadre a 93 cm del cruce antes de mover el personaje.
 if(cruza)for(let k=0;k<8;k++)w.camera(s,false,suave)
 for(const [duracion,orden,dx=0,dy=0,rueda=0]of tramos){
   vuelta++
   for(const k in teclas)delete teclas[k]
   for(const k of orden)teclas[flechas[k]||controles[acciones[k]]]=true
   if(entrada){
     const fecha=instante*1000+.01
     if(punteroTemporal){
       entrada.puntero(fecha,dx||dy?'inicio':'fin')
       if(rueda)entrada.puntero(fecha,'rueda',0,rueda)
     }
     for(const codigo of Object.keys(entrada.ahora))if(!teclas[codigo])entrada.registrar(codigo,false,fecha)
     for(const codigo of Object.keys(teclas))entrada.registrar(codigo,true,fecha)
   }
   const pasos=Math.round(duracion*hz)
   for(let j=1;j<=pasos;j++){
    const mueve=h=>Math.round(h*j/pasos)-Math.round(h*(j-1)/pasos)
    if(punteroTemporal){
      // La señal de puntero se muestrea a 120 Hz, con independencia de la lectura de la cámara.
      const m=120/hz
      if(dx||dy)for(let k=1;k<=m;k++){
        const f=(j-1)*m+k,g=d=>Math.round(d*f/(pasos*m))-Math.round(d*(f-1)/(pasos*m))
        entrada.puntero((instante+k/120)*1000,'giro',g(dx),g(dy))
      }
    }else{
      d.yaw+=mueve(dx)*.004;d.pitch=clamp(d.pitch+mueve(dy)*.003,-.42,1.05)
      if(j===1&&rueda)d.zoom=clamp(d.zoom+rueda*.004,1.15,5.9)
    }
    const control=entrada?null:cargar({keys:controles},w,teclas,!!(dx||dy),clamp,dt)
    instante+=dt;acum+=dt
    while(acum+1.e-10>=s){
      const tiempo=instante*1000-(acum-s)*1000
      const u=entrada?cargar({keys:controles},w,entrada.muestra(tiempo),!!(dx||dy),clamp,s,entrada,tiempo):control
      w.step(s,u);estudio?.paso(w)
      registrar(w.camera(s,false,suave),false)
      acum-=s
    }
    registrar(w.camera(0,false,suave),true)
   }
 }
 registros.push({vuelta:false,nombre,hz,clase,pitch,zoom,suave,inicio:a,fin:trayectoria.length,plan})
}
Object.assign(datos,{min_ojo_m:n(menor),max_incremento_m:n(mayor),tecladoTemporal,punteroTemporal,teclas_sha256:tecladoTemporal?hash(join(Web,"teclas.js")):null,puntos,lecturas:trayectoria.length,pasadas:registros.length,choques,rayos,cuerpo,errores:choques+cuerpo+rayos})
const pies=createHash('sha256')
for(const q of trayectoria)pies.update(JSON.stringify([...q.slice(0,4),...q.slice(-3)]))
datos.pies_rumbos_tiempo_sha256=pies.digest('hex')
const destino=join(directorio,codigo)
estudio?.finalizar(destino)
guardar(destino+'.json',JSON.stringify(datos,null,1))
for(const [n,q]of [['',trayectoria],['_pasos',all],['_lectura',salida]])guardar(destino+n+'.gz',gzipSync(JSON.stringify(q),{level:2}))
console.log(codigo,datos.pasadas,datos.lecturas,all.length,choques,rayos,cuerpo)
assert.equal(datos.errores,0)
