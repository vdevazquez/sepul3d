/**
 * Ensayo reproducible. Usa las entradas de teclado del HTML y la misma
 * arquitectura. No cambia la posición de los actores durante una secuencia.
 * Repetir desde la raíz con node Pruebas/Montura/recorrido.mjs.
 */
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {V,Q,T} from '../../Arte/Montura/taller.mjs'
import {Mirada} from '../../Arte/Montura/camara.mjs'
import {Ensayo,DT,ESCENAS} from '../../Arte/Montura/control.mjs'
import {BOLA,TOBILLO,HITO} from '../../Arte/Montura/arriera.mjs'
import {suelo,ajuste,absoluto} from '../../Arte/Montura/apoyo.mjs'
import {mapa,pasoLab as eje,Calles,distancia,PERFIL,galiboPuerta} from '../../Arte/Montura/calles.mjs'
import {edificios,catalogo} from './frentes.mjs'
import {Envolvente,aPie,margen} from './envolvente.mjs'
const {abs,max,min,round,cos,sin}=Math
const n=x=>Math.round(x*1e8)*1e-8
const sello=ruta=>createHash('sha256').update(fs.readFileSync(ruta)).digest('hex')
const rutas=catalogo()
const frentes=edificios(),calles=new Calles(frentes),e=new Ensayo(calles)
const hc=new Envolvente(e.c),ha=new Envolvente(e.a)
const vista=new Mirada(e),principal=new T.PerspectiveCamera(42.56,16/9,.052,740)
const proyectado=V(),mano=V(0,-.287,-.008)
const estado=r=>({este:437250+r.p.x,norte:4572050-r.p.z,z:900+r.p.y,rumbo:r.a,pk:eje.near(mapa(r)).m})
const ubicacion=()=>({t:e.t,modo:e.modo,...estado(e.protagonista),marcha:e.marchaActual,distancia:distancia(e.base,e.peon)})
const rasante=r=>{
 const dx=sin(r.a)*.53,dz=-cos(r.a)*.53
 return (suelo(r.p.x+dx,r.p.z+dz)-suelo(r.p.x-dx,r.p.z-dz))/1.06
}
const metas=Object.values(PERFIL).map(({nombre,x0,x1,z0,z1,h})=>({nombre,x0,x1,z0,z1,h}))
const resumen={unidades:'metros, segundos, radianes. Las pendientes se expresan como razón entre desnivel y distancia horizontal.',
 paso:DT,camara:2*DT,edificios:rutas.map(u=>({archivo:u.pathname.split('/').at(-1),sha256:sello(u)})),
 caras:frentes.originales,indexadas:frentes.caras,perfiles:metas,galibo:galiboPuerta,escenas:[]}
const carpeta=new URL('./',import.meta.url)
const solo=process.argv.slice(2)
fs.mkdirSync(new URL('tmp/',carpeta),{recursive:true})
const destino=new URL(process.env.SALIDA||(solo.length?'tmp/recorrido.json':'Recorrido.json'),carpeta)
const guardar=()=>fs.writeFileSync(destino,JSON.stringify(resumen,(_,x)=>typeof x==='number'?n(x):x,2)+'\n')
function preparar(indice,nombre){
 e.colocar(indice);vista.reiniciar(e);vista.actualizar(e,0,true)
 const ext={},tiempos={},eventos=[],entradas=[],aire={},pisadas={}
 let tics=0,rondas=0,rayos=0,vistas=0,tropiezos=0,pasos=0,obstaculos=0,bajoUltimo=0
 let anteriorOjo=vista.ojo.clone(),ultimo=e.modo,previo=null,distPie=0,distCaballo=0
 let base=e.base,peon=e.peon,camina=e.aPie
 const tocando=e.marcha.cascos.map(p=>({p:p.p.clone(),libre:false}))
 const m={nombre,inicio:ESCENAS[indice].titulo,entradas,tiempos,aire,pisadas,eventos,extremos:ext}
 const maximo=(k,v,id='')=>{
  if(!Number.isFinite(v))throw Error('Valor no finito '+k+' en '+e.t)
  if(ext[k]&&ext[k].valor>=v)return
  ext[k]={valor:v,t:e.t,modo:e.modo,id}
 }
 const minimo=(k,v,id='')=>{
  if(!Number.isFinite(v))throw Error('Valor no finito '+k+' en '+e.t)
  if(ext[k]&&ext[k].valor<=v)return
  ext[k]={valor:v,t:e.t,modo:e.modo,id}
 }
 const contar=(mapa,id,x=1)=>{mapa[id]=(mapa[id]??0)+x}
 const nota=id=>eventos.push({id,...ubicacion(),pendiente:rasante(e.protagonista)})
 nota('Inicio')
 function medir(){
  tics++
  if(e.modo!==ultimo){nota(ultimo+' → '+e.modo);ultimo=e.modo}
  contar(tiempos,e.modo,DT)
  const marcha=e.marcha
  if(e.modo==='silla'||e.modo==='retorno')contar(aire,e.marchaActual,DT)
  distCaballo+=distancia(base,e.base)
  if(e.aPie&&camina)distPie+=distancia(peon,e.peon)
  base=e.base;peon=e.peon;camina=e.aPie
  const cabeza=absoluto(base,e.a.cabeza.p),pelvis=absoluto(base,e.a.cadera.p)
  if(previo){
   maximo('avance_cabeza_por_tic',cabeza.distanceTo(previo.cabeza))
   maximo('avance_pelvis_por_tic',pelvis.distanceTo(previo.pelvis))
   maximo('giro_cabeza_por_tic',base.q.clone().multiply(e.a.cabeza.q).angleTo(previo.rotacion))
  }
  previo={cabeza,pelvis,rotacion:base.q.clone().multiply(e.a.cabeza.q)}
  maximo('cambio_bajada_hombros',abs(marcha.pose.baja-bajoUltimo));bajoUltimo=marcha.pose.baja
  maximo('bajada_hombros',marcha.pose.baja)
  maximo('rapidez',abs(e.v));maximo('giro',abs(e.w))
  maximo('pendiente',rasante(base));minimo('declive',rasante(base))
  maximo('error_patas',marcha.pose.error)
  const enPiso=marcha.cascos.filter(p=>!p.vuelo).length
  if(abs(e.v)>.002||abs(e.w)>.002){
   contar(pisadas,e.marchaActual+' · '+enPiso)
   if(e.v<1.6&&!enPiso)pasos++
  }
  for(const [i,p] of marcha.cascos.entries()){
   const h=p.pata.huesos[4],punto=absoluto(base,h.p),angulo=base.q.clone().multiply(h.q)
   const d=ajuste(p.pata.contorno,punto,angulo,suelo),u=tocando[i]
   const id=p.pata.codigo
   maximo('casco_bajo_firme',max(0,d),id)
   maximo('altura_vuelo',-d,id)
   maximo('rapidez_casco',punto.distanceTo(u.p)/DT,id)
   if(!p.vuelo){
    maximo('separacion_casco_apoyado',abs(d),id)
    if(!u.libre)maximo('deriva_casco',punto.distanceTo(u.p),id)
    else contar(pisadas,'Apoyos '+id)
   }
   for(let j=0;j<4;j++){
    const f=p.pata.huesos[j],g=p.pata.huesos[j+1]
    maximo('longitud_segmento_pata',abs(f.p.distanceTo(g.p)-p.pata.largos[j]),id)
   }
   u.p=punto;u.libre=Boolean(p.vuelo)
  }
  const pos=e.contactos
  for(const [i,b] of e.a.piernas.entries()){
   const id=i?'D':'I',pie=b.pie
   const altura=ajuste(b.contorno,absoluto(base,pie.p),base.q.clone().multiply(pie.q),suelo)
   maximo('suela_bajo_firme',max(0,altura),id)
   if(!pos)continue
   const datos=pos.botas[i],dedo=pie.local(...BOLA),brazo=e.a.brazos[i]
   if(datos.enHierro)maximo('error_estribo',dedo.distanceTo(e.c.estribos[i].estribo.p),id)
   if(datos.enSuelo)maximo('separacion_bota_apoyada',abs(altura),id)
   maximo('cadena_tobillo',abs(b.pantorrilla.p.distanceTo(pie.local(...TOBILLO))-.401),id)
   maximo('cadena_muslo',abs(b.muslo.p.distanceTo(b.pantorrilla.p)-.401),id)
   maximo('cadena_brazo',abs(brazo.hombro.p.distanceTo(brazo.codo.p)-.285),id)
   if(pos.manos[i].recoge)maximo('error_rienda',brazo.codo.local(...mano).distanceTo(e.c.riendas[i].anillas.at(-1).p),id)
   if(pos.clave>=HITO.tomar&&pos.clave<=HITO.soltar)maximo('error_mano_soporte',pos.manos[i].meta,id)
   maximo('correccion_bota_libre',datos.ajuste,id)
  }
  if(pos?.asiento!=null)maximo('error_silla',pos.asiento)
  const tipo=e.modo==='silla'?'montada':e.aPie?'caballo':'maniobra'
  const pie=e.aPie?'caminante':tipo
  const animal=hc.medir(),arriera=ha.medir(e.aPie?aPie(e):null)
  minimo('margen_'+tipo,margen(animal,PERFIL[tipo]),'Castaña')
  minimo('margen_'+pie,margen(arriera,PERFIL[pie]),'Elvira')
  maximo('altura_Castana',animal.alto[1]);maximo('altura_'+pie,arriera.alto[1])
  if(tics%491===1){
   maximo('contraste_envolvente',hc.contrastar(),'Castaña')
   maximo('contraste_envolvente',ha.contrastar(e.aPie?aPie(e):null),'Elvira')
  }
  if(tics%2===0){
   rondas++
   const h=frentes.interferencia(base,PERFIL[tipo])||(e.aPie?frentes.interferencia(peon,PERFIL[pie]):null)
   if(h){obstaculos++;if(obstaculos===1)nota('Cruce con '+h.pieza)}
   vista.actualizar(e,2*DT);vista.aplicar(principal)
   maximo('avance_ojo_por_cuadro',vista.ojo.distanceTo(anteriorOjo));anteriorOjo.copy(vista.ojo)
   minimo('ojo_sobre_suelo',vista.alturaOjo);minimo('brazo',vista.brazo)
   maximo('interposicion_animal',vista.cruce)
   const libre=frentes.visible(vista.ojo,cabeza)
   if(libre<.99999){rayos++;if(rayos===1)nota('Cabeza tras fachada')}
   const enCamara=proyectado.copy(cabeza).project(principal)
   maximo('cabeza_proyeccion',max(abs(enCamara.x),abs(enCamara.y)))
   if(abs(enCamara.x)>1||abs(enCamara.y)>1||enCamara.z>1||enCamara.z< -1)vistas++
   const bloqueo=frentes.visible(vista.ojo,vista.punto)
   if(bloqueo<.99999)tropiezos++
  }
 }
 function tecla(k){entradas.push(k.toUpperCase());e.accion(k)}
 function avanzar(n,teclas={},hasta=()=>false){
  let ticks=0
  for(;ticks<n&&!hasta();ticks++){e.paso(teclas);medir()}
  entradas.push([Object.keys(teclas).join('+')||'esperar',ticks])
 }
 function cerrar(){
  nota('Fin')
  Object.assign(m,{tics,cuadros:rondas,distancia_a_pie:distPie,distancia_caballo:distCaballo,
   cruces_modelos:obstaculos,cabeza_tapada_por_arquitectura:rayos,cabeza_fuera:vistas,punto_tapado:tropiezos,
   sin_apoyos_bajo_1_6:pasos,ultima_barrera:e.ultima})
  resumen.escenas.push(m);guardar()
  const valor=k=>n(ext[k]?.valor||0)
  console.log(nombre,tics,'tics',n(distCaballo),'m',valor('avance_ojo_por_cuadro'),'m cámara',valor('cabeza_proyeccion'),'NDC',rayos,vistas,tropiezos,obstaculos,pasos)
 }
 return {avanzar,tecla,nota,cerrar}
}
function realizar(i,id){
 const {avanzar,tecla,nota,cerrar}=preparar(i,id)
 tecla('e');avanzar(640,{},()=>e.modo==='silla');assert.equal(e.modo,'silla')
 if(id==='Giro'){
  avanzar(134,{w:true});avanzar(144,{freno:true})
  avanzar(95,{s:true});avanzar(185,{d:true});avanzar(95,{a:true,w:true,trote:true})
  avanzar(130,{freno:true});avanzar(139,{s:true});avanzar(133)
 }else if(id==='Estrecho'){
  avanzar(640,{w:true,trote:true},()=>e.ultima);avanzar(70,{w:true});avanzar(116)
  assert.equal(e.ultima?.tipo,'anchura')
  nota('Falta anchura')
  avanzar(156,{s:true});avanzar(132)
 }else{
  tecla('g')
  if(id==='Trote')avanzar(7800,{w:true,trote:true},()=>e.ultima&&e.v===0)
  else if(i>=3)avanzar(810,{w:true},()=>e.ultima?.tipo==='altura'&&e.v===0)
  else avanzar(420,{w:true,trote:i===0})
 }
 if(i>=3||id==='Trote'){
  assert.equal(e.ultima?.tipo,'altura')
  nota('Parada ante dintel')
  avanzar(89)
 }
 tecla('e');avanzar(600,{},()=>e.modo==='pie')
 if(i>=3){
  assert.equal(e.modo,'pie')
  nota('Inicio del paso a pie')
  tecla('g');avanzar(1240,{w:true},()=>i===3?eje.near(mapa(e.peon)).m>182:eje.near(mapa(e.peon)).m<155)
  avanzar(58)
  nota('Al otro lado')
  tecla('r')
  avanzar(60)
  assert.equal(e.modo,'retorno')
  avanzar(1540,{},()=>e.modo==='pie')
  assert.equal(e.modo,'pie')
  assert(distancia(e.base,e.peon)<2.13)
  nota('Reunión')
  tecla('e');avanzar(1130,{},()=>e.modo==='silla')
  assert.equal(e.modo,'silla')
 }
 avanzar(60)
 cerrar()
}
for(const [i,id] of [[3,'Ida'],[4,'Vuelta'],[0,'Giro'],[2,'Estrecho'],[1,'Plaza'],[2,'Barbacana'],[0,'Trote']]){
 if(!solo.length||solo.includes(id))realizar(i,id)
}
for(const r of resumen.escenas){
 for(const [k,h] of Object.entries(r.extremos)){
  if(k.startsWith('margen_'))assert(h.valor>=0,k+' en '+r.nombre)
  if(k.startsWith('cadena_')||['error_patas','error_estribo','error_silla','error_rienda','contraste_envolvente'].includes(k))
   assert(h.valor<.00005,k+' en '+r.nombre+' '+h.valor)
 }
 assert.equal(r.cruces_modelos,0)
 assert.equal(r.cabeza_tapada_por_arquitectura,0)
 assert.equal(r.cabeza_fuera,0)
 assert.equal(r.punto_tapado,0)
 assert.equal(r.sin_apoyos_bajo_1_6,0)
 for(const k of ['casco_bajo_firme','separacion_casco_apoyado','deriva_casco','error_mano_soporte','suela_bajo_firme'])assert((r.extremos[k]?.valor||0)<.0005,r.nombre+' '+k)
 assert(r.extremos.avance_ojo_por_cuadro.valor<.35)
 assert(r.extremos.ojo_sobre_suelo.valor>1)
 assert(r.extremos.interposicion_animal.valor<.05)
}
