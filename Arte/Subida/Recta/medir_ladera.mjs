// Paseo a 60 Hz en copia física. La misma raíz se mide sobre la cuesta activa y sobre N10.
import {fileURLToPath}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write}from'node:fs'
import {createHash}from'node:crypto'
import {cpus}from'node:os'
import assert from'node:assert/strict'
import {escaleraAlta}from'./recta.mjs'
import {aproximar}from'./pasaje.mjs'
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..')
const WEB=resolve(S,'../../PrototipoWeb'),SAL=process.env.RECTA_OUT||D
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const leer=f=>JSON.parse(read(f))
const T=await import(resolve(WEB,'node_modules/three/build/three.module.js'))
const {persona}=await import(resolve(WEB,'figuras.js'))
const M=await import(resolve(WEB,'motor.js')),G=await import(resolve(WEB,'geo.js'))
const {situar}=await import(resolve(WEB,'pisadas.js'))
const eje=leer(resolve(S,'medicion_desembarco.json')),taller=leer(resolve(D,'Taller.json'))
const m=leer(resolve(D,'Perfil_recta.json')).modulos['10'],tramo=escaleraAlta(eje,m,taller)
const guardar=process.argv.includes('--guardar'),corto=process.argv.includes('--breve'),detalle=process.argv.includes('--trazas')
const opciones=JSON.parse(process.env.PASAJE||'{}')
const red=x=>+x.toFixed(7),cuant=x=>{if(!x.length)return null;x=x.slice().sort((a,b)=>a-b);return [0,.5,.95,.99,1].map(p=>red(x[Math.min(x.length-1,Math.floor(p*x.length))]))}
const vec=new T.Vector3(),vPie=new T.Vector3(),dt=1/M.C.simulacionHz
const a=persona('elvira'),g=a.userData.apoyos[0].geometry.attributes.position
const muestras=[]
for(let i=0;i<12;i++){
 const a=new T.Vector3().fromBufferAttribute(g,i),b=new T.Vector3().fromBufferAttribute(g,(i+1)%12)
 assert(Math.abs(a.y)<1.e-6)
 const N=corto?1:4
 for(let j=0;j<N;j++)for(let k=1;k<=N;k++)muestras.push(a.clone().lerp(b,j/N).lerp(new T.Vector3(0,0,-.046),1-k/N))
}
function mapa(raiz){
 const muslos=[],piernas=[],saya=[],zapatos=raiz.userData.apoyos
 raiz.traverse(v=>{
    if(v.name==='Muslo cubierto')muslos.push(v)
    if(v.name==='Pierna y caña')piernas.push(v)
    if(v.name==='Saya y bajos')saya.push(v)
 })
 const cabeza=raiz.getObjectByName('Cabeza y tocado')
 assert(muslos.length===2&&piernas.length===2&&saya.length===1&&cabeza)
 return {muslos,piernas,saya,zapatos,cabeza}
}
function historial(){
 return {n:0,zonas:{},contactos:0,choques:0,corte:0,despegadas:0,arrastres:0,pico:{},serie:{suela:[],pie:[],ancla:[],contacto:[],saya:[],pierna:[],zapato:[],rodilla:[],tobillo:[],pasoCadera:[],pasoCabeza:[],suspension:[],tiempo:[]}}
}
function maximo(b,nombre,v,i,t){
 if(!(nombre in b.pico)||b.pico[nombre][0]<v)b.pico[nombre]=[v,i,t]
}
function resumen(b){
 const {serie,pico,...c}=b
 return {...c,serie:Object.fromEntries(Object.entries(serie).map(([k,v])=>[k,cuant(v)])),pico:Object.fromEntries(Object.entries(pico).map(([k,v])=>[k,v.map(red)]))}
}
function ejecutar(salida,dir,e,accion){
 const auto=accion==='auto',corre=accion==='correr'
 const inicio=dir===1?(opciones.min??86.65):(opciones.max??92.47),meta=dir===1?(opciones.max??92.47):(opciones.min??86.65)
 const p=auto?G.hill.at(inicio):tramo.mundo(inicio,e),q=auto?G.hill.at(meta):tramo.mundo(meta,e)
 if(G.wall(p,M.C.radioElvira-.0001,true))return null
 const st=M.spawn();st.p=p;st.lab=true;st.entry=-1;st.a=st.yaw=M.bearing(p,q)
 const w=new M.World(st)
 if(!w.configure(false,true))return null
 if(auto)w.startWalk(G.hill,dir,1.65,meta)
 const modos=opciones.modos??['continua'],series=modos.map(modo=>{
  const raiz=persona('elvira'),partes=mapa(raiz)
  return {modo,raiz,partes,nota:historial(),prev:[null,null],trazas:[]}
 })
 let fin=false,stop=0,n=0
 const firma=createHash('sha256')
 for(let i=0;i<1300;i++){
   w.step(dt,auto?{}:{y:1,run:corre})
   const {p,a,t:seg}=w.data
   const c=Math.cos(a),s=Math.sin(a)
   const {t,s:longitud,e:en}=tramo.proyectar(p)
   firma.update(JSON.stringify([p,a,seg,w.speed]))
   for(const aux of series){
      const {raiz,modo,partes,nota:b,prev,trazas}=aux
      const {serie:h}=b
      const inicio=performance.now()
      const plano=situar(raiz,p,a),z0=raiz.position.y
      const suelo=modo==='continua'?plano:modo==='directa'?tramo.apoyoLocal(p,a,z0,plano):aproximar(tramo,p,a,z0,plano,opciones)
      raiz.userData.lab=!!w.data.lab;raiz.userData.mando=w.mando
      raiz.userData.animate(seg,w.speed,0,false,suelo)
      h.tiempo.push((performance.now()-inicio)*1000)
      raiz.updateMatrixWorld(true)
      assert(raiz.position.x===p[0]&&raiz.position.y===z0&&raiz.position.z===-p[1])
      const altura=v=>v.y-z0-suelo((v.x-p[0])*c+(v.z+p[1])*s,-(v.x-p[0])*s+(v.z+p[1])*c)
      const nominal=suelo.estudio
      b.n++
      const fase=nominal?(nominal.arranque?'ajuste':nominal.fin?'salida':'central'):'general'
      b.zonas[fase]=(b.zonas[fase]||0)+1
      const {muslos,piernas,saya,zapatos,cabeza}=partes
      const alturaCadera=(muslos[0].getWorldPosition(vec).y+muslos[1].getWorldPosition(vec).y)*.5
      const alturaCabeza=cabeza.getWorldPosition(vec).y
      if(aux.alto){
        const cadera=Math.abs(alturaCadera-aux.alto),craneo=Math.abs(alturaCabeza-aux.cabeza)
        h.pasoCadera.push(cadera);h.pasoCabeza.push(craneo)
        maximo(b,'cadera',cadera,i,t);maximo(b,'cabeza',craneo,i,t)
      }
      aux.alto=alturaCadera;aux.cabeza=alturaCabeza
      let peor=Infinity
      const salida=[i,t,en,p[0],p[1],z0,a,w.speed,alturaCadera,alturaCabeza,nominal?.p??-99]
      for(const [j,pie]of zapatos.entries()){
         const v=pie.userData.despeje??pie.userData.vuelo??0
         const plantado=v<1.e-6
         const tobillo=new T.Vector3(0,.087,0).applyMatrix4(pie.matrixWorld)
         const rodilla=piernas[j].getWorldPosition(new T.Vector3)
         const cadera=muslos[j].getWorldPosition(new T.Vector3)
         const angulo=rodilla.clone().sub(cadera).angleTo(tobillo.clone().sub(rodilla))*180/Math.PI
         h.rodilla.push(angulo)
         h.tobillo.push(tobillo.distanceTo(vec.set(0,-.401,0).applyMatrix4(piernas[j].matrixWorld)))
         let distancia=Infinity,contacto=0
         for(const x of muestras){
            const y=altura(vec.copy(x).applyMatrix4(pie.matrixWorld))
            if(Math.abs(y)<.003)contacto++
            if(y<distancia)distancia=y
         }
         if(distancia<-.001)b.choques++
         h.suela.push(distancia)
         if(plantado)h.contacto.push(contacto/muestras.length)
         maximo(b,'hundimiento',-distancia,i,t)
         peor=Math.min(peor,distancia)
         const posicion=pie.getWorldPosition(new T.Vector3)
         if(prev[j]){
           const paso=posicion.distanceTo(prev[j].p)
           h.pie.push(paso);maximo(b,'pie',paso,i,t)
           if(plantado&&!prev[j].plantado)b.contactos++
           if(plantado&&prev[j].plantado&&!pie.userData.rodando&&!prev[j].rodando){
             h.ancla.push(paso);maximo(b,'ancla',paso,i,t)
             if(paso>.002)b.arrastres++
           }
         }
         prev[j]={p:posicion,plantado,rodando:pie.userData.rodando}
         if(detalle)salida.push(v,distancia,angulo,...tobillo.toArray(),...rodilla.toArray(),...cadera.toArray())
      }
      if(!corto)for(const [nombre,vv]of [['saya',saya],['pierna',piernas],['zapato',zapatos]])for(const parte of vv){
        const X=parte.geometry.attributes.position
        let min=Infinity
        for(let j=0;j<X.count;j++){
          const d=altura(vec.fromBufferAttribute(X,j).applyMatrix4(parte.matrixWorld))
          min=Math.min(min,d)
        }
        h[nombre].push(min)
        if(min<-.001)b.corte++
      }
      if(peor>.006)b.despegadas++
      h.suspension.push(peor)
      maximo(b,'suspension',peor,i,t)
      if(detalle)trazas.push(salida.map(red))
   }
   n++
   const alcance=auto?longitud:t
   if(!auto&&(meta-alcance)*dir<=0){fin=true;break}
   if(auto&&!w.follow){fin=w.info.startsWith('Fin');break}
   stop=w.speed<.0001?stop+1:0
   if(stop>24)break
 }
 for(const {modo,nota:b,trazas}of series){
  const k=salida[modo]??=historial()
  for(const [j,v]of Object.entries(b.serie))k.serie[j].push(...v)
  for(const j of ['n','contactos','choques','corte','despegadas','arrastres'])k[j]+=b[j]
  for(const [j,v]of Object.entries(b.zonas))k.zonas[j]=(k.zonas[j]||0)+v
  for(const [j,v]of Object.entries(b.pico))maximo(k,j,...v)
  if(detalle)write(resolve(SAL,'T_'+[modo,dir,e,accion].join('_')+'.json'),JSON.stringify(trazas))
 }
 return {e,dir,accion,fin,n,raiz:firma.digest('hex'),...Object.fromEntries(series.map(q=>[q.modo,resumen(q.nota)]))}
}
const series={},pruebas=[],omitidas=[]
const t0=performance.now(),u0=process.cpuUsage()
for(const dir of opciones.sentidos??[1,-1])for(const e of opciones.bandas??(corto?[0]:[-1.60,0,1.52,null]))for(const accion of e===null?['auto']:opciones.marchas??['andar','correr']){
  const r=ejecutar(series,dir,e,accion)
  if(r)pruebas.push(r)
  else omitidas.push({dir,e,accion})
}
const uso=process.cpuUsage(u0)
const salida={fuentes:Object.fromEntries(['motor.js','figuras.js','pisadas.js','locomocion.js','control.json'].map(k=>[k,sha(resolve(WEB,k))])),
 estudio:Object.fromEntries(['enlace.mjs','pasaje.mjs','recta.mjs','paso_cmu.mjs','medir_ladera.mjs','Taller.json','Perfil_recta.json'].map(k=>[k,sha(resolve(D,k))])),
 nota:'Unidades en m, grados y microsegundos por animación. Cuantiles mínimo, mediana, p95, p99 y máximo. Se mide el zapato contra la misma superficie recibida para animación. Roce si un punto penetra más de un milímetro. Sin variar la raíz ni el estado de misión. Ensayo de desplazamiento longitudinal.',
 equipo:{node:process.version,cpu:cpus()[0].model,msPared:red(performance.now()-t0),msCPU:red((uso.system+uso.user)*.001)},
 opciones,muestrasPorPie:muestras.length,series:Object.fromEntries(Object.entries(series).map(([k,v])=>[k,resumen(v)])),pruebas,omitidas}
for(const p of pruebas)for(const k of Object.keys(series)){
 const v=p[k]
 console.log(k,p.dir,p.e,p.accion,p.fin,p.n,v.choques,v.arrastres,v.despegadas,...['pie','hundimiento','ancla','cabeza','suspension'].map(i=>v.pico[i]?.map(x=>+x.toFixed(4)).join('/')),v.serie.rodilla[4])
}
if(guardar)write(resolve(SAL,'Cuerpo.json'),JSON.stringify(salida,null,1)+'\n')
