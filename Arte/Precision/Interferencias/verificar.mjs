// Reproduce cotas y movimientos sin editar los archivos que alimentan el prototipo.
import {registerHooks} from 'node:module'
import referencia from './Control.json' with {type:'json'}
import antecedente from './Control_antecedente.json' with {type:'json'}
import integrado from './Control_integrado.json' with {type:'json'}
import parcelas from '../../Subida/contraste_0530.json' with {type:'json'}
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const leer = t=>readFileSync(new URL(t,import.meta.url))
const sha = t=>createHash('sha256').update(leer(t)).digest('hex')
const n4 = x=>+x.toFixed(4)
function csv(t){
 const [cab,...filas]=leer(t).toString('utf8').trim().split(/\r?\n/)
 const claves=cab.split(';')
 return filas.map(linea=>Object.fromEntries(linea.split(';').map((x,i)=>[claves[i],Number.isNaN(+x)?x:+x])))
}
assert(/^Pie0530[A-Za-z]?\.json$/.test(integrado.pie))
const relPie='../../Subida/'+integrado.pie
const relA='../../Subida/Pie0530.json'
const pie=JSON.parse(leer(relPie))
const pieA=JSON.parse(leer(relA))
assert.notEqual(relA,relPie)
const archivos=[
 'Apoyos_0530.csv','../../Subida/control_0530.json','../../Subida/control_0530b.json',
 relA,'Control_antecedente.json','Frentes_antecedente.csv','Contacto_0530_antecedente.csv',
 'examinar.py','verificar.mjs','Control.json','Control_integrado.json',
 'Contacto_0530.csv','Contacto_0530_integrado.csv','Frentes.csv','Frentes_integrado.csv',
 'Lagunas.csv','Trigo_sin_apoyo.csv','Subida_sin_apoyo.csv','../../Geometria/Tramos_DGC.csv',
 '../../../PrototipoWeb/mision.js','../../../PrototipoWeb/mision.json','../../../PrototipoWeb/cotasVuelo.json',
 '../../../BaseOriginal/Base_Sepulveda/MDT05.json','../../Geometria/volumenes.json',
 '../../Geometria/azogue_pies.json','../../Geometria/azogue_tri.json','../../Referencias/mobiliario_museo.json',
 '../Barbacana/roturas.json',
 '../../Nube/suelo2025.json','../../../BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json',
 '../../../BaseOriginal/Base_Sepulveda/Calles_OSM.json','../../Geometria/objetos_pnoa.json',
 '../../Referencias/mobiliario_trigo.json','Exclusion_carcel.json',relPie,'../../Subida/contraste_0530.json','../../Nube/Pie0584.json','../../Nube/Borde.json',
 '../../../PrototipoWeb/contornos.json','../../../PrototipoWeb/continuidad.js',
 '../../../PrototipoWeb/geo.js','../../../PrototipoWeb/motor.js','../../../PrototipoWeb/control.json',
 '../../../PrototipoWeb/lugares.json','../../../PrototipoWeb/borde.js'
]
const firma=Object.fromEntries(archivos.map(r=>[r.split('/').pop(),sha(r)]))
// Los módulos en la URL normal constituyen el juego integrado. La referencia
// carga los mismos módulos en un ámbito distinto. Únicamente deja vacío el
// archivo de datos Pie0530, sin cambiar ninguna línea del motor.
const raiz='../../../PrototipoWeb/'
const rutaPie=new URL(relPie,import.meta.url).href
const rutaA=new URL(relA,import.meta.url).href
const hueco='data:application/json,'+encodeURIComponent(JSON.stringify({celdas:[],vertices:[],triangulos:[]}))
async function cargar(variante){
 const integrado=variante==='B'
 const sufijo=integrado?'':'?control_0530_'+variante
 let sustituido=0
 const hooks=integrado?null:registerHooks({
   resolve(nombre,ctx,siguiente){
     const r=siguiente(nombre,ctx)
     if(!ctx.parentURL?.endsWith(sufijo))return r
     if(r.url===rutaPie){sustituido++;return {...r,url:variante==='A'?rutaA:hueco,format:'json'}}
     return r.url.endsWith('.js')?{...r,url:r.url+sufijo}:r
   }
 })
 try{
   const [geo,motor,borde]=await Promise.all(['geo.js','motor.js','borde.js'].map(x=>import(raiz+x+sufijo)))
   assert.equal(sustituido,integrado?0:1)
   return {geo,motor,borde}
 }finally{hooks?.deregister()}
}
function controlar(datos,mod,sufijo){
 const {parts,path,hill,trigo,wall,height,dist,nearObstacle,usarNube}=mod.geo
 const {World,spawn,bearing,C}=mod.motor
 const {bordeCells,bordeFaces,bordeVertices}=mod.borde
 assert(usarNube)
 const mascara=new Set((sufijo==='_integrado'?pie.celdas:sufijo==='_antecedente'?pieA.celdas:[]).map(([i,j])=>i*1000+j))
 for(const [i,j] of pie.celdas.concat(pieA.celdas))assert.equal(bordeCells.has(i*1000+j),mascara.has(i*1000+j))
 if(sufijo)assert.equal(firma[datos.pie],datos.sha256_pie0530)
 else assert.equal(datos.sha256_pie0530,null)
 assert.equal(firma['examinar.py'],datos.sha256_examen)
 assert.equal(firma['suelo2025.json'],datos.sha256_suelo)
 assert.equal(firma['Volumenes_Catastro.json'],datos.sha256_huellas)
 assert.equal(firma['Calles_OSM.json'],datos.sha256_ejes)
 assert.equal(firma['mobiliario_trigo.json'],datos.sha256_mobiliario)
 assert.equal(firma['Exclusion_carcel.json'],datos.sha256_carcel)
 const frentes=csv('Frentes'+sufijo+'.csv')
 const perfil=csv('Contacto_0530'+sufijo+'.csv')
 const aristas=new Map(csv('../../Geometria/Tramos_DGC.csv').map(f=>[f.id,f]))
 function linea(id){
  const [i,j,k]=id.slice(1).split('-').map(Number)
  const an=parts[i][1][j],a=an[k],b=an[(k+1)%an.length]
  const r=aristas.get(id)
  assert.deepEqual([...a,...b],[r.local_X0,r.local_Y0,r.local_X1,r.local_Y1])
  const l=dist(a,b),u=(b[0]-a[0])/l,v=(b[1]-a[1])/l
  const area=an.reduce((t,[x,y],i)=>{const [w,z]=an[(i+1)%an.length];return t+x*z-y*w},0)
  const signo=Math.sign(area)
  return {
    l,at:(s,m=0)=>[a[0]+s*u+m*v*signo,a[1]+s*v-m*u*signo],
    s:p=>(p[0]-a[0])*u+(p[1]-a[1])*v
  }
 }
 let delta=0,comparadas=0
 function cerca(x,y){
  const error=Math.abs(x-y)
  assert(error<=.000051, x+' frente a '+y)
  delta=Math.max(delta,error)
  comparadas++
 }
 for(const f of frentes){
  const g=linea(f.id)
  const z=[],dh=[],saltos=[]
  for(let i=0;i<f.n;i++){
    const s=f.d_desde_m+.01*i
    const cota=height(g.at(s))+900
    if(z.length)saltos.push(Math.abs(cota-z.at(-1)))
    z.push(cota)
    dh.push(height(g.at(s,.275))+900-cota)
  }
  cerca(f.d_hasta_m,f.d_desde_m+.01*(f.n-1))
  cerca(f.z_min_m,Math.min(...z))
  cerca(f.z_max_m,Math.max(...z))
  cerca(f.salto_max_por_cm_m,Math.max(...saltos))
  cerca(f.delta_exterior_fachada_m,dh.reduce((x,y)=>Math.abs(x)>Math.abs(y)?x:y))
 }
 for(const zona of ['Subida','Trigo']){
  const a=frentes.filter(f=>f.zona===zona)
  assert.equal(a.length,datos[zona].fragmentos)
  assert.equal(a.reduce((n,f)=>n+f.n,0),datos[zona].muestras_frente)
  assert.equal(csv(zona+'_sin_apoyo.csv').length,Math.round(datos[zona].area_d_mayor_150_m2*100))
 }
 const g=linea(datos.contacto_0530.tramo)
 let extremo=0
 for(let i=0;i<perfil.length;i++){
  const p=perfil[i],d=Math.min(i*.01,g.l)
  cerca(p.d_m,d)
  cerca(p.x,g.at(d)[0]);cerca(p.y,g.at(d)[1])
  for(const mm of [0,50,100,275,500])cerca(p['a_'+mm+'mm'],height(g.at(d,mm*.001))+900)
  const cambio=height(g.at(d,.5))-height(g.at(d))
  if(Math.abs(cambio)>Math.abs(extremo))extremo=cambio
 }
 cerca(extremo,datos.contacto_0530.diferencia_m)
 const result={
  superficie:datos.superficie,celdas:bordeCells.size,vertices:bordeVertices.length,caras:bordeFaces.length,
  node:process.version,sha256:firma,fragmentos:frentes.length,
  muestras_frentes:frentes.reduce((n,f)=>n+f.n,0),muestras_contacto_0530:perfil.length,
  cotas_contacto_0530:perfil.length*5,comparaciones_numericas:comparadas,
  diferencia_max_por_redondeo_m:+delta.toFixed(8),frecuencia_Hz:C.simulacionHz,
  radio_capsula_m:C.radioElvira,ejes:[],pruebas_laterales_0530:[]
 }
 const ecos=csv('Apoyos_0530.csv')
 for(const [f,h] of Object.entries(datos.fuentes_apoyo))assert.equal(firma[f],h)
 assert.equal(ecos.length,55)
 assert.equal(ecos.filter(e=>e.en_A).length,15)
 assert.equal(ecos.filter(e=>e.en_franja_exterior).length,datos.apoyos_de_B.en_franja_exterior)
 const errores=ecos.map(e=>Math.abs(height([e.x,e.y])-e.z_local-e['residuo'+sufijo+'_m']))
 const maximo=Math.max(...errores)
 assert(maximo<.0000001,maximo)
 result.contraste_apoyos={n:ecos.length,maxima_diferencia_motor_python_m:maximo}
 const dt=1/C.simulacionHz
 function iniciar(p,hasta,ramal=false){
  const a=spawn()
  a.lab=true;a.entry=-1;a.p=p;a.a=a.yaw=bearing(p,hasta)
  if(ramal)a.s.ramal=true
  const w=new World(a)
  assert(w.configure(true,true))
  w.updateNPCs()
  return w
 }
 const lagunas=csv('Lagunas.csv')
 for(const [zona,eje] of [['Subida',hill],['Trigo',path(trigo)]]){
  const focos=lagunas.filter(q=>q.zona===zona).map(({x,y})=>[x,y])
  for(const dir of [1,-1]){
    const ramal=zona==='Trigo'&&dir===1
    const p=dir<0?eje.at(eje.length-.3):ramal?eje.at(2.16):[21.21,1.8867]
    const w=iniciar(p,eje.at(dir===1?2:eje.length-2),ramal)
    w.startWalk(eje,dir)
    let n=0,dh=0,dv=0,d530=Infinity,dc=Infinity,ph=height(p),dl=Infinity
    while(w.follow&&n<7200){
      w.step(dt)
      n++
      const b=w.data.p,c=w.camera(dt),z=height(b)
      dh=Math.max(dh,Math.abs(z-ph));ph=z
      dv=Math.max(dv,eje.near(b).d)
      dc=Math.min(dc,c.z-height(c.position))
      if(zona==='Subida')d530=Math.min(d530,dist(b,referencia.contacto_0530.xy_local))
      for(const pt of focos)dl=Math.min(dl,dist(b,pt))
    }
    assert.equal(w.info,'Fin del recorrido.')
    assert(dc>0)
    result.ejes.push({
      zona,sentido:dir,ramal,pasos:n,segundos:n4(n*dt),fin:w.info,
      s_inicio_m:n4(eje.near(p).m),s_fin_m:n4(eje.near(w.data.p).m),
      max_delta_z_por_paso_m:n4(dh),max_desvio_eje_m:n4(dv),min_altura_camara_sobre_suelo_m:n4(dc),
      min_distancia_al_centro_de_una_laguna_m:n4(dl),
      ...(zona==='Subida'?{min_distancia_muesca_m:n4(d530)}:{})
    })
  }
 }
 // Distancias desde el centro de la cápsula al tramo DGC. Arranque desde reposo.
 // Se reproducen las entradas de teclado. La línea de cada ensayo es recta.
 function paralelos(g,min,max,distancias){
  const lista=[]
  for(const m of distancias)for(const run of [false,true])for(const dir of [1,-1]){
   const desde=dir===1?min:max,hasta=dir===1?max:min
   const w=iniciar(g.at(desde,m),g.at(hasta,m))
   assert(!wall(w.data.p,C.radioElvira,true))
   assert(!w.solid.some(o=>nearObstacle(w.data.p,o,C.radioElvira)))
   let n=0,inmovil=0,s=desde,z=height(w.data.p),dh=0
   while(n<800&&inmovil<15&&(hasta-s)*dir>0){
     w.step(dt,{y:1,run})
     n++
     const p=w.data.p
     const h=height(p)
     s=g.s(p)
     dh=Math.max(dh,Math.abs(h-z))
     z=h
     inmovil=w.speed<.0001?inmovil+1:0
   }
   const fin=(hasta-s)*dir<=0
   assert(fin||inmovil===15)
   let freno=null
   if(!fin){
     const b=[w.data.p[0]+w.vel[0]*dt,w.data.p[1]+w.vel[1]*dt]
     // Rechazo de paso por el umbral vertical de move. Ninguna colisión en planta.
     assert(!wall(b,C.radioElvira,true))
     assert(!w.solid.some(o=>nearObstacle(b,o,C.radioElvira)))
     const dz=Math.abs(height(b)-z)
     const limite=Math.max(.09,dist(w.data.p,b)*1.15)
     assert(dz>limite)
     freno={xy:w.data.p.map(n4),distancia_eje_subida_m:n4(hill.near(w.data.p).d),paso_horizontal_m:n4(dist(w.data.p,b)),delta_z_propuesto_m:n4(dz),umbral_m:n4(limite)}
   }
   lista.push({
     distancia_m:m,modo:run?'carrera':'marcha',sentido:dir,pasos:n,
     completado:fin,d_final_m:n4(s),max_delta_z_aceptado_por_paso_m:n4(dh),freno
   })
  }
  return lista
 }
 const distancias=[.2751,.3,.35,.4,.45,.5,.75]
 const laterales=paralelos(g,3,5.25,distancias)
 result.pruebas_laterales_0530=laterales
 const [,o,vecino,giro]=parcelas.parcelas.cadena_colindante
 function tramoLinde(a,b){
   const t=b.map((v,k)=>(v-a[k])/dist(b,a))
   const n=[-t[1],t[0]]
   return {
     at:(s,m)=>[a[0]+s*t[0]+m*n[0],a[1]+s*t[1]+m*n[1]],
     s:p=>(p[0]-a[0])*t[0]+(p[1]-a[1])*t[1]
   }
 }
 const cp=tramoLinde(o,vecino),cp2=tramoLinde(vecino,giro)
 function revisarLinde(linea,min,max){
   const lista=paralelos(linea,min,max,[...distancias,.9,1,1.1])
   const detenido=modo=>lista.filter(o=>!o.completado&&o.modo===modo).length
   return {desde:min,hasta:max,n:lista.length,bloqueos:{marcha:detenido('marcha'),carrera:detenido('carrera')},pruebas:lista}
 }
 result.control_linde=[1.1,2.2,7.13,9].map(max=>revisarLinde(cp,.45,max))
 // Ensayos del encuentro al norte. La linde cambia de rumbo a 7,138 m.
 // Una marcha recta más allá del giro y otra paralela al segundo segmento.
 result.diagnostico_giro={origen:o,giro:vecino,fin:giro,longitud_primer_segmento_m:dist(o,vecino),
   recta_hasta_950:revisarLinde(cp,.45,9.5),
   segundo_tramo:[2.2,3].map(max=>revisarLinde(cp2,.1,max))}
 result.bloqueos_0530={marcha:laterales.filter(t=>!t.completado&&t.modo==='marcha').length,
  carrera:laterales.filter(t=>!t.completado&&t.modo==='carrera').length}
 assert.equal(laterales.length,28)
 result.apoyo_470_m=[0,.05,.1,.275,.5].map(x=>n4(height(g.at(4.7,x))+900))
 assert.deepEqual(result.apoyo_470_m,Object.values(datos.contacto_0530.control_470.perfil_cota_m))
 return result
}
assert.equal(firma['Pie0530B.json'],integrado.sha256_pie0530)
const motorEnsayo=await cargar('B')
const motorRef=await cargar('regular')
const motorA=await cargar('A')
const anterior=controlar(referencia,motorRef,'')
const primer=controlar(antecedente,motorA,'_antecedente')
const actual=controlar(integrado,motorEnsayo,'_integrado')
assert.deepEqual(actual.ejes,primer.ejes)
assert.equal(primer.celdas-anterior.celdas,pieA.celdas.length)
assert.equal(primer.vertices-anterior.vertices,pieA.vertices.length)
assert.equal(primer.caras-anterior.caras,pieA.triangulos.length)
assert.deepEqual(primer.bloqueos_0530,{marcha:0,carrera:0})
assert.equal(actual.celdas-anterior.celdas,pie.celdas.length)
assert.equal(actual.vertices-anterior.vertices,pie.vertices.length)
assert.equal(actual.caras-anterior.caras,pie.triangulos.length)
assert.deepEqual(actual.ejes,anterior.ejes)
assert.deepEqual(anterior.bloqueos_0530,{marcha:0,carrera:7})
assert.deepEqual(actual.bloqueos_0530,{marcha:0,carrera:0})
// Muestreo de las celdas y del perímetro real a 1 cm. Se usa una
// retícula de enteros para que cada arista común cuente una sola vez.
function comprobarUnion(pie,motorEnsayo){
 let union=0,n=0,interior=0,perimetro=0
 const celdas=new Set(pie.celdas.map(([i,j])=>i*1000+j))
 const filas=pie.celdas.map(c=>c[0]),columnas=pie.celdas.map(c=>c[1])
 const topeI=50*(1+Math.max(...filas)),topeJ=50*(1+Math.max(...columnas))
 const inicioJ=50*Math.min(...columnas)
 for(let i=50*Math.min(...filas);i<=topeI;i++)for(let j=inicioJ;j<=topeJ;j++){
  const p=[(j-15250)/100,(15250-i)/100]
  const k=Math.floor(i/50)*1000+Math.floor(j/50)
  const propia=celdas.has(k)
  const superior=i%50===0?celdas.has(k-1000):propia
  const izquierda=j%50===0?celdas.has(k-1):propia
  const esquina=i%50===0&&j%50===0?celdas.has(k-1001):propia
  if(!propia&&!superior&&!izquierda&&!esquina)continue
  const a=motorRef.geo.height(p),b=motorEnsayo.geo.height(p)
  assert.equal(motorRef.borde.bordeZ(...p),undefined)
  if(propia){
    const z=motorEnsayo.borde.bordeZ(...p)
    assert(Number.isFinite(z),'Falta cota en '+p)
    assert.equal(z,b)
    interior++
  }
  if(!propia||!superior||!izquierda||!esquina){
     union=Math.max(union,Math.abs(a-b));perimetro++
  }
  n++
 }
 assert(union<.000005)
 assert.equal(interior,pie.celdas.length*2500)
 return {muestras:n,consultas_que_exigen_pie:interior,puntos_del_perimetro:perimetro,discrepancia_maxima_m:union}
}
primer.control_union=comprobarUnion(pieA,motorA)
actual.control_union=comprobarUnion(pie,motorEnsayo)
actual.cambios_linde=actual.control_linde.map((l,i)=>{
 const previo=anterior.control_linde[i].pruebas
 const cambios=l.pruebas.flatMap((e,j)=>{
   const p=previo[j]
   assert.equal(e.distancia_m,p.distancia_m)
   assert.equal(e.modo,p.modo)
   assert.equal(e.sentido,p.sentido)
   return e.completado===p.completado?[]:[{...e,estado:e.completado?'ahora pasa':'ahora se detiene'}]
 })
 return {desde:l.desde,hasta:l.hasta,cambios}
})
for(const [id,l] of actual.control_linde.entries()){
 assert.equal(l.n,40)
 assert.deepEqual(l.bloqueos,{marcha:0,carrera:0})
 console.log('Linde de',l.desde,'a',l.hasta,anterior.control_linde[id].bloqueos,primer.control_linde[id].bloqueos,l.bloqueos)
}
for(const a of [anterior,primer,actual]){
 const g=a.diagnostico_giro
 console.log(a.superficie,'continuación recta',g.recta_hasta_950.bloqueos,'segundo tramo',g.segundo_tramo.map(q=>q.bloqueos))
}
assert.deepEqual(actual.diagnostico_giro.segundo_tramo[0].bloqueos,{marcha:0,carrera:0})
actual.referencia=anterior
actual.antecedente=primer
for(const f of archivos)assert.equal(sha(f),firma[f.split('/').pop()])
writeFileSync(new URL('Prueba_web.json',import.meta.url),JSON.stringify(actual,null,2)+'\n')
console.log(actual.ejes,actual.control_union)
for(const a of [anterior,primer,actual])console.log(a.superficie,a.bloqueos_0530,a.comparaciones_numericas,a.diferencia_max_por_redondeo_m,a.apoyo_470_m)
