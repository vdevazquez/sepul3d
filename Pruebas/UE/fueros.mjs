// Genera la plantilla de recuperación de los guardados de Los Fueros y Trigo.
// El juego de Unreal no requiere JavaScript. Se comprueban los contornos
// tanto en los registros empaquetados como en el perfil sin simplificar.
import {strict as assert} from 'node:assert'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {spawn,comienzo,World,C} from '../../PrototipoWeb/motor.js'
import {PLANO,adaptarPlano} from '../../PrototipoWeb/continuidad.js'
import {wall,dist,move,height,cuadricula,invadido,onStairs,clear,parts,closest,nearObstacle,fixedObstacles} from '../../PrototipoWeb/geo.js'
import {enPretil,cruzaPretil} from '../../PrototipoWeb/recuperarPretil.js'
const url=n=>new URL('../../'+n,import.meta.url)
const leer=n=>JSON.parse(readFileSync(url(n)))
const ficha='Arte/Precision/Fueros/Perfil.json'
const perfil=leer(ficha)
const muebles=leer('PrototipoWeb/contornos.json')
const anillos=muebles.filter(a=>a.id==='Fueros').map(a=>a.puntos)
const zonas=parts.flatMap(p=>p[1])
const anterior=muebles.filter(q=>q.id!=='Fueros').map(q=>q.puntos)
const locales=p=>p.some(([x,y])=>x>=-30&&x<=30&&y>=-65&&y<=-30)
const cerca=zonas.filter(locales),viejo=[...cerca,...anterior.filter(locales)]
const vuelo=fixedObstacles(true,true)
const radio=[C.radioElvira,C.radioMula]
const huella=n=>createHash('sha256').update(readFileSync(url(n))).digest('hex')
const salida=n=>[n[1]*100,n[0]*100]
const punto=a=>'P{'+salida(a).map(x=>x.toFixed(8)).join(',')+',0.}'
const filas=['// Generado por Pruebas/UE/fueros.mjs. Coordenadas locales en cm, norte y este.',
 '// Perfil de Los Fueros en EPSG:25830, origen 437250, 4572050, 900.',
 '// Huellas derivadas de Catastro 40227, sin carácter oficial.',
 '// Perfil.json SHA-256 '+huella(ficha)]
const cabecera=(tipo,nombre,datos)=>{
 filas.push('inline constexpr '+tipo+' '+nombre+'[]={')
 for(const valor of datos)filas.push('    '+valor+',')
 filas.push('};')
}
function toca(p,a,r){
 let dentro=false
 for(let i=0,j=a.length-1;i<a.length;j=i++){
   const u=a[j],v=a[i]
   if(dist(p,closest(p,u,v))<r)return true
   if((u[1]>p[1])!==(v[1]>p[1])&&p[0]<u[0]+(p[1]-u[1])*(v[0]-u[0])/(v[1]-u[1]))dentro=!dentro
 }
 return dentro
}
function aristas(pol){
 const lista=[]
 for(const a of pol)for(let i=0,j=a.length-1;i<a.length;j=i++){
  const u=a[j],v=a[i]
  if(Math.min(u[0],v[0])>25||Math.max(u[0],v[0])< -26||Math.max(u[1],v[1])< -60||Math.min(u[1],v[1])> -36)continue
  if(dist(u,v)>0)lista.push('Tramo{'+punto(u)+','+punto(v)+'}')
 }
 return lista
}
assert.equal(PLANO,10)
assert.equal(anillos.length,22)
assert.equal(perfil.calle.length,150)
assert.deepEqual(anillos,leer('Arte/Precision/mobiliario_fueros.json').map(q=>q.puntos))
filas.push('inline constexpr int Plano='+PLANO+';')
filas.push('inline constexpr int PrimerPretil=6;')
const envolvente=[...perfil.calle,...perfil.esquina,...perfil.exterior.slice().reverse()]
cabecera('P','Pretil',envolvente.map(punto))
cabecera('Tramo','Catastro',aristas(zonas))
cabecera('Tramo','Otros',aristas(anterior))
const grilla=[]
for(let i=0;i<=40;i++){
 const fila=Array.from({length:91},(_,j)=>+(100*cuadricula([-23+j*.5,-38-i*.5])).toFixed(6))
 grilla.push('{'+fila.join(',')+'},')
}
filas.push('inline constexpr double Antes[41][91]={',...grilla,'};')
// Se guardan los apoyos estáticos admisibles y sus cotas. La distancia a
// cada guardado y la elección conjunta de ambos lados se resuelven en C++.
for(let k=0;k<2;k++){
 const lista=[],r=radio[k]
 for(let j=0;j<perfil.eje.length;j++){
  const a=perfil.calle[j],b=perfil.exterior[j]
  const dir=a.map((v,i)=>(v-b[i])/dist(a,b))
  for(let signo of [1,-1])for(let holgura of [.10,.42,.82]){
   const posicion=d=>(signo===1?a:b).map((v,i)=>v+signo*(r+holgura+d)*dir[i])
   const q=posicion(0),fin=posicion(.42)
   if(onStairs(q)||wall(q,r+.04,true)||invadido(q,r+.04)||vuelo.some(e=>nearObstacle(q,e,r+.04)))continue
   if(cerca.some(e=>toca(q,e,r+.04)))continue
   if(dist(q,move(q,fin,r,true,vuelo,!!k))<.38||Math.abs(height(q)-height(fin))>.29)continue
   lista.push('Destino{{'+[...salida(q),height(q)*100].map(x=>x.toFixed(12)).join(',')+'},'+(signo>0)+'}')
  }
 }
 cabecera('Destino',k?'Bestia':'Arriera',lista)
 console.log(k?'Mula':'Elvira',lista.length,'candidatos de 900.')
}
function registrar(cadena,ruta){
 const texto=cadena.join('\n')+'\n'
 if(process.argv.includes('--comprobar'))assert.equal(readFileSync(url(ruta),'utf8'),texto)
 else writeFileSync(url(ruta),texto)
}
registrar(filas,'Source/Sepulveda/Nucleo/Fueros.inl')

const banco=[],resumen={}
const libre=comienzo()
libre.lab=true
const mundo=new World(libre)
for(let j=0;j<257;j++)mundo.step(1/60)
const ejemplo=leer('Pruebas/Mision/Partidas/05_Camino_del_Trigo.json')
function comprobar(etiqueta,original){
 const d=structuredClone(original),hilo=!!d.hilo
 const afectada=d.lab&&(enPretil(d.p,radio[0]-.0005)||enPretil(d.m,radio[1]-.0005)||d.s.ramal&&cruzaPretil(d.p,d.m))
 const cambio=adaptarPlano(d)
 assert.equal(cambio,!!afectada)
 assert.equal(d.plano,PLANO)
 assert.equal(adaptarPlano(d),false)
 assert.deepEqual(original.s,d.s)
 const s=resumen[etiqueta]??={n:0,ajustes:0}
 s.n++;s.ajustes+=+cambio
 const punto=a=>[...salida(a),height(a)*100]
 banco.push([etiqueta,+!!d.lab,+!!d.s.ramal,+hilo,+cambio,...punto(original.p),...punto(original.m),...punto(d.p),...punto(d.m)].join(' '))
}
function previa(p,k){
 const r=radio[k]
 return !wall(p,r,false)&&!onStairs(p)&&!vuelo.some(v=>nearObstacle(p,v,r))&&!viejo.some(v=>toca(p,v,r))
}
for(let i=0;i<perfil.eje.length;i++){
 const a=perfil.calle[i],b=perfil.exterior[i]
 const lateral=t=>perfil.eje[i].map((x,j)=>x+t/dist(a,b)*(a[j]-b[j]))
 for(let k=0;k<2;k++)for(const t of [-1.13,-.81,-.52,-.28,0,.28,.52,.81,1.13]){
  const p=lateral(t)
  if(!previa(p,k))continue
  const d={...spawn(),plano:5,lab:true,entry:-1}
  if(k)d.m=p
  else d.p=p
  comprobar(k?'m':'p',d)
  if(!k&&t===0){
   comprobar('catastro',{...d,lab:false})
   comprobar('llegada',{...mundo.data,p,plano:5})
  }
 }
 for(const [x,y] of [[0,1.96],[1.95,0],[-1.14,.96],[1.17,-1.14],[-.4,1.45],[.42,-1.29]]){
  const p=lateral(x),m=lateral(y)
  if(previa(p,0)&&previa(m,1)&&clear(p,m,.045,false))comprobar('ramal',{...ejemplo,plano:1+i%5,lab:true,p,m})
 }
}
registrar(banco,'Pruebas/UE/fueros.txt')
console.log('Ajuste de posición en Los Fueros',resumen)
