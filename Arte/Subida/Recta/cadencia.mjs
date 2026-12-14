// Posturas de Elvira en la zona con gradas. Variante solo para recta, sin cambios de ritmo ni giros en marcha.
import {fileURLToPath,pathToFileURL}from'node:url'
import {resolve,dirname}from'node:path'
import {readFileSync as read,writeFileSync as write,existsSync as existe}from'node:fs'
import {createHash}from'node:crypto'
import {registerHooks}from'node:module'
import {cpus}from'node:os'
import assert from'node:assert/strict'
import {superficie,compas}from'./compas.mjs'
import {adaptarAnclajes}from'./anclajes.mjs'
import {ensayo}from'./paso_cmu.mjs'
import {escaleraAlta}from'./recta.mjs'
import {central}from'./enlace.mjs'
const externa=process.argv.includes('--enlace')
const opciones=JSON.parse(process.env.AJUSTE_PASO||'{}')
const D=dirname(fileURLToPath(import.meta.url)),S=process.env.S||resolve(D,'..')
const WEB=resolve(S,'../../PrototipoWeb'),SAL=process.env.RECTA_OUT||D
const fuente=k=>existe(resolve(SAL,k))?resolve(SAL,k):resolve(D,k)
const sha=f=>createHash('sha256').update(read(f)).digest('hex')
const leer=f=>JSON.parse(read(f))
const T=await import(resolve(WEB,'node_modules/three/build/three.module.js'))
const original=resolve(WEB,'figuras.js'),url=pathToFileURL(original).href
const hook=registerHooks({load(u,c,next){
 if(u!==url||externa)return next(u,c)
 const base=adaptarAnclajes(read(original,'utf8'))
 const clave='let alcancePiernas=Infinity;'
 assert(base.includes(clave))
 return {format:'module',source:base.replace(clave,'if(padre.userData.altoRecta!==undefined)y=padre.userData.altoRecta;'+clave),shortCircuit:true}
}})
const {persona}=await import(url)
const {height}=await import(resolve(WEB,'geo.js'))
const {situar}=await import(resolve(WEB,'pisadas.js'))
hook.deregister()
const eje=leer(resolve(S,'medicion_desembarco.json')),taller=leer(fuente('Taller.json'))
const {extremo:o,longitud_eje_m:L,direccion_ascendente:u,normal_positiva:v}=eje
const xy=(s,e)=>o.map((q,i)=>q+(s-L)*u[i]+e*v[i])
const se=p=>[L+(p[0]-o[0])*u[0]+(p[1]-o[1])*u[1],(p[0]-o[0])*v[0]+(p[1]-o[1])*v[1]]
const red=x=>+x.toFixed(7),rms=x=>Math.sqrt(x.reduce((s,p)=>s+p*p,0)/x.length)
const pct=(x,p)=>x.length?x[Math.min(x.length-1,Math.floor(p*x.length))]:null
const cuant=x=>{if(!x.length)return null;x=x.slice().sort((a,b)=>a-b);return [0,.5,.95,.99,1].map(p=>red(pct(x,p)))}
const datos=leer(fuente('Perfil_recta.json'))
const v3=new T.Vector3(),vPie=new T.Vector3(),n=new T.Vector3()
const a=persona('elvira')
const g=a.userData.apoyos[0].geometry.attributes.position
const muestras=[]
for(let i=0;i<12;i++){
 const a=new T.Vector3().fromBufferAttribute(g,i),b=new T.Vector3().fromBufferAttribute(g,(i+1)%12)
 assert(Math.abs(a.y)<1.e-6)
 for(let j=0;j<4;j++)for(let k=1;k<=4;k++)muestras.push(a.clone().lerp(b,j/4).lerp(new T.Vector3(0,0,-.046),1-.25*k))
}
const filas=[],tiempoInicial=performance.now(),u0=process.cpuUsage()
function ejecutar(m,e,dir,tipo,vel){
   const tramo=escaleraAlta(eje,m,taller)
   const raiz=persona('elvira'),yaw=Math.atan2(u[0],u[1])+(dir===1?0:Math.PI)+(externa?Math.sign(e)*.083:0),inicio=dir===1?m.s_inferior-.34:m.s_superior+.34
   const c=Math.cos(yaw),a=Math.sin(yaw)
   const alcances=[],alto=[],avance=[],apoyo=[],vuelo=[],calzado=[],inclinacion=[],suspension=[]
   const prev=[null,null],medidas={zapato:[],pierna:[],saya:[],tobillo:[],paso_cadera:[]}
   const elementos=[]
   raiz.traverse(v=>{if(v.isMesh&&['Zapato','Pierna y caña','Saya y bajos'].includes(v.name))elementos.push(v)})
   const trazas=[]
   const muslos=[]
   raiz.traverse(v=>{if(v.name==='Muslo cubierto')muslos.push(v)})
   assert.equal(muslos.length,2)
   const inferiores=elementos.filter(v=>v.name==='Pierna y caña')
   const cadera=raiz.getObjectByName('Muslo cubierto')
   let origenPrevio=null
   assert.equal(elementos.length,5)
   let poses=0,maxArrastre=0,cambios=0
   for(let i=0;i<850;i++){
      const t=inicio+dir*vel/60*i
      if(dir===1?t>m.s_superior+.01:t<m.s_inferior-.01)break
      const p=xy(t+m.k*e,e)
      const activo=situar(raiz,p,yaw)
      let ajustado=false
      const suelo=externa?tramo.apoyoLocal(p,yaw,raiz.position.y,activo):(x,z)=>superficie(m,t+dir*(m.k*x-z))-raiz.position.y
      if(externa)suelo.escalera=(estado,r,q)=>{
        const resultado=central(estado,r,q,{margen:-.18})
        ajustado=resultado?.sentido===dir
      }
      else raiz.userData.lecturaRecta=(r,q)=>(tipo==='actual'?compas:ensayo)(m,r,dir,q,t,opciones)
      raiz.userData.animate(2+i/60,vel,0,false,suelo)
      raiz.updateMatrixWorld(true)
      if(t<m.s_inferior+.22||t>m.s_superior-.22)continue
      if(externa)assert(ajustado,'No se ha aplicado el apoyo central')
      poses++
      {
         const altoCadera=cadera.getWorldPosition(vPie).y
         if(origenPrevio!==null)medidas.paso_cadera.push(Math.abs(altoCadera-origenPrevio))
         origenPrevio=altoCadera
         for(const pieza of elementos){
           const A=pieza.geometry.attributes.position
           let min=Infinity
           for(let j=0;j<A.count;j++){
              v3.fromBufferAttribute(A,j).applyMatrix4(pieza.matrixWorld)
              const k=(v3.x-o[0])*(u[0]-m.k*v[0])+(-v3.z-o[1])*(u[1]-m.k*v[1])+L
              min=Math.min(min,v3.y-superficie(m,k))
           }
           medidas[pieza.name==='Zapato'?'zapato':pieza.name==='Pierna y caña'?'pierna':'saya'].push(min)
         }
         const registro={i,t,fijos:[],tobillos:[],rodillas:[],vuelo:[],caderas:[]}
         for(let j=0;j<2;j++){
            const H=muslos[j].getWorldPosition(new T.Vector3)
            const K=inferiores[j].getWorldPosition(new T.Vector3)
            const A=new T.Vector3(0,.087,0).applyMatrix4(raiz.userData.apoyos[j].matrixWorld)
            const angle=K.clone().sub(H).angleTo(A.clone().sub(K))*180/Math.PI
            registro.rodillas.push(angle)
            registro.tobillos.push(A.toArray())
            registro.caderas.push(H.toArray())
            registro.vuelo.push(raiz.userData.apoyos[j].userData.vuelo)
            registro.fijos.push(+(registro.vuelo[j]===0))
            vPie.set(0,.087,0).applyMatrix4(raiz.userData.apoyos[j].matrixWorld)
            v3.set(0,-.401,0).applyMatrix4(inferiores[j].matrixWorld)
            medidas.tobillo.push(vPie.distanceTo(v3))
         }
         trazas.push(registro)
      }
      let masCerca=Infinity,h=Infinity
      for(const [j,pie]of raiz.userData.apoyos.entries()){
         const sueloFijo=pie.userData.vuelo<=1.e-6
         const X=muestras.map(q=>{
             v3.copy(q).applyMatrix4(pie.matrixWorld)
             const k=(v3.x-o[0])*(u[0]-m.k*v[0])+(-v3.z-o[1])*(u[1]-m.k*v[1])+L
             return v3.y-superficie(m,k)
         })
         const min=Math.min(...X),max=Math.max(...X)
         let angulo=Math.acos(Math.max(-1,Math.min(1,n.set(0,1,0).transformDirection(pie.matrixWorld).y)))*180/Math.PI
         masCerca=Math.min(min,masCerca)
         pie.getWorldPosition(vPie)
         if(prev[j]){
             const delta=vPie.distanceTo(prev[j].p)
             avance.push(delta)
             if(sueloFijo&&prev[j].fijo){alcances.push(delta);maxArrastre=Math.max(maxArrastre,delta)}
             if(sueloFijo&&!prev[j].fijo)cambios++
         }
         prev[j]={p:vPie.clone(),fijo:sueloFijo}
         if(sueloFijo){apoyo.push(min);calzado.push(X.filter(q=>Math.abs(q)<.003).length/muestras.length);inclinacion.push(angulo)}
         else vuelo.push(min)
      }
      suspension.push(masCerca)
   }
   const visitas=[]
   for(let i=1;i<trazas.length;i++)for(let lado=0;lado<2;lado++){
     if(trazas[i].fijos[lado]&&!trazas[i-1].fijos[lado])visitas.push([i,lado])
   }
   const fases=[]
   const distancia=(a,b)=>Math.hypot(...a.map((v,k)=>v-b[k]))
   for(let i=1;i<visitas.length;i++){
      const [j,u]=visitas[i-1],[k,v]=visitas[i]
      assert(u!==v)
      const tramo=trazas.slice(j,k+1)
      const rod=tramo.map(q=>q.rodillas[v]),alt=tramo.map(q=>q.tobillos[v][1]-trazas[k].tobillos[v][1])
      const rapidez=tramo.slice(1).map((q,i)=>60*distancia(q.tobillos[v],tramo[i].tobillos[v]))
      const pico=r=>Math.max(...r)
      const cuando=r=>r.indexOf(pico(r))/(k-j)
      fases.push({cadera_inicio:tramo[0].caderas[u][1]-tramo[0].tobillos[u][1],cadera_llegada:tramo.at(-1).caderas[u][1]-tramo.at(-1).tobillos[u][1],flexion_inicio:tramo[0].rodillas[u],cadencia:3600/(k-j),flexion:pico(rod),instante:cuando(rod),alza:pico(alt),cresta:cuando(alt),
        doble:tramo.slice(0,-1).filter(q=>q.fijos[0]+q.fijos[1]===2).length/60,punta:pico(rapidez)})
   }
   const datos={fases,n:m.n,e,dir,tipo,vel,poses,cambios,...medidas,apoyo,vuelo,calzado,inclinacion,suspension,avance,alcances}
   filas.push(datos)
}
const abreviado=process.argv.includes('--breve')
for(const v of Object.values(datos.modulos))for(const e of (abreviado?[0.]:[0.,-.82,.92]))for(const dir of (abreviado?[1]:[1,-1]))for(const vel of (abreviado?[.35]:[.35,.65,.76])){
 for(const tipo of (dir===1&&!abreviado&&!externa?['actual','cmu']:['cmu']))ejecutar(v,e,dir,tipo,vel)
}
const us=process.cpuUsage(u0)
function evaluar(r){
 const f=k=>r.flatMap(x=>x[k])
 const a=f('apoyo'),b=f('vuelo'),v=f('suspension')
 const faso=f('fases')
 const fase=Object.fromEntries(['cadera_inicio','cadera_llegada','flexion_inicio','cadencia','flexion','instante','alza','cresta','doble','punta'].map(k=>[k,cuant(faso.map(q=>q[k]))]))
 return {ciclos:faso.length,fase,series:r.length,poses:v.length,apoyos:a.length,sondas:(a.length+b.length)*muestras.length,perforacion_apoyo:a.filter(n=>n<-.001).length,
    perforacion_vuelo:b.filter(n=>n<-.001).length,aire:v.filter(n=>n>.01).length,altura_min_apoyo:cuant(a),min_vuelo:cuant(b),
    proporcion_de_suela_a_3mm:cuant(f('calzado')),inclinacion_grados:cuant(f('inclinacion')),cambio_pie_m:cuant(f('avance')),cambio_pie_fijo_m:cuant(f('alcances')),control_malla:Object.fromEntries(['zapato','pierna','saya','tobillo','paso_cadera'].map(k=>[k,{cuantiles:cuant(f(k)),n:f(k).length,conflictos_mm:f(k).filter(v=>k==='tobillo'?v>.001:v<-.001).length}]))}
}
const prueba={}
for(const tipo of ['actual','cmu'])for(const dir of [1,-1]){
 const r=filas.filter(q=>q.tipo===tipo&&q.dir===dir)
 if(!r.length)continue
 const version=externa?(dir>0?'subida':'bajada'):tipo==='actual'?'visor':dir>0?'paso':'bajada_visor'
 prueba[version]={total:evaluar(r)}
 for(const n of [9,10,11]){
   const fila=r.filter(x=>x.n===n)
   prueba[version][n]={total:evaluar(fila)}
   for(const vel of [.35,.65,.76]){
     const z=fila.filter(x=>x.vel===vel)
     if(!z.length)continue
     const f=prueba[version][n][String(vel)]=evaluar(z)
     console.log(version,n,vel,f.poses,f.perforacion_apoyo,f.perforacion_vuelo,f.aire,
       ...Object.values(f.control_malla).map(v=>v.conflictos_mm),
       ...Object.values(f.fase).map(v=>+v[1].toFixed(3)))
   }
 }
}
const out={entorno:{Node:process.version,Three:T.REVISION,cpu:cpus()[0].model,ms_pared:red(performance.now()-tiempoInicial),ms_cpu:red((us.user+us.system)*.001)},
 fuentes:{figuras:sha(original),perfil:sha(fuente('Perfil_recta.json')),compas:sha(resolve(D,'compas.mjs')),nuevo:sha(resolve(D,'paso_cmu.mjs')),referencia:sha(fuente('Pasos_CMU.json'))},opciones,
 metodo:'Cuantiles mínimo, mediana, p95, p99 y máximo. Las fases separan apoyos alternos de dos pies. Cadencia en apoyos/min, flexión de rodilla en grados desde extensión completa y su instante en proporción del intervalo. Alza del tobillo sobre su altura al plantar y cresta en proporción del intervalo. Doble apoyo en segundos y punta de velocidad del tobillo en m/s. Sondas de toda la planta y comprobación de vértices como en Botas.json.',
 alcance:'Visor es el paso de compas.mjs, marcha longitudinal continua. Paso toma como referencia de subida los dos intervalos de 143_17. La bajada conserva el perfil del visor sin inferir su movimiento de una retirada de espaldas. Ninguno corresponde al controlador activo.',prueba}
if(externa){
 out.alcance='Paso constante y movimiento de pies de enlace.mjs sobre el controlador de prueba de locomoción. Tres líneas por sentido y módulo con 0 y ±0,083 rad de oblicuidad. Se inicia el cálculo antes del centro, se evalúa a 22 cm o más del primer y último frente. Sin validar todavía la transición entre controladores.'
 for(const f of ['locomocion.js','control.json','pisadas.js'])out.fuentes[f]=sha(resolve(WEB,f))
 for(const f of ['recta.mjs','enlace.mjs'])out.fuentes[f]=sha(resolve(D,f))
}
if(process.argv.includes('--guardar')&&!abreviado)write(resolve(SAL,externa?'Enlace.json':'Cadencia.json'),JSON.stringify(out,null,1)+'\n')
