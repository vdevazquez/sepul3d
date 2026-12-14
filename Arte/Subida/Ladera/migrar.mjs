// Bancos reproducibles de guardados válidos en plano 9 y control de casos heredados.
import {strict as assert} from 'node:assert'
import {antes,cuelloAntes,G,A,F,L,M,lotesActivos,dir,leer,guardar,sumas,aislado} from './banco.mjs'
const {dist,closest,lerp,height}=G
const {C,World,bearing}=M
const r=[C.radioElvira,C.radioMula],ancho=r[0]+r[1]+.06
const rapida=process.argv.includes('--breve')
const partidas=['01_Antes_de_la_queja','02_Antes_del_pacto','03_Tras_acusar_por_el_aro','04_Uno_entregado','05_Camino_del_Trigo','06_Ultima_entrega','07_Alba_publica','08_Alba_privada','09_Alba_silencio'].map(n=>leer(dir('../../../Pruebas/Mision/Partidas/'+n+'.json')))
const pie=partidas[6],montura=partidas[4]
assert.deepEqual(M.props[1],[G.places.corral,.94,1.66])
const campo=[...M.props,...G.fixedObstacles(true,true)]
const radio=(p,perfil,k)=>!perfil.wall(p,r[k]-.0005,true)&&!perfil.invadido(p,r[k]-.0005)&&!campo.some(o=>perfil.nearObstacle(p,o,r[k]-.0005))
function antesOdespues(d,paso){
 const g=paso?G:antes,a=paso?A:cuelloAntes
 if(!radio(d.p,g,0)||!radio(d.m,g,1))return 'centro'
 if(g.onStairs(d.m)||d.s.ramal&&g.onStairs(d.p))return 'peldaño'
 const largo=dist(d.p,d.m)
 if(largo<(d.s.ramal?1.84:ancho)-1e-8||d.s.ramal&&largo>3.1+1e-8)return 'distancia'
 const v=a.cuello(d.m,d.ma)
 for(const [x,r,,e]of [v,v[3].grupa,v[3].flanco])if(g.wallTramo(x,e.extremo,r-.0005,true))return 'mula'
 const [o,z]=M.props[1]
 for(const [x,r,,e]of [v,v[3].grupa,v[3].flanco])if(dist(o,closest(o,x,e.extremo))<r+z-.0005)return 'carro'
 if(d.s.ramal&&dist(o,closest(o,d.p,d.m))<z+.06)return 'carro-ramal'
 if(a.despeje(d.p,v)<.002-1e-8)return 'separación'
 if(d.s.ramal&&Math.abs(g.height(d.p)-g.height(d.m))>.46*largo+1e-8)return 'altura'
 if(d.s.ramal&&!g.clear(d.p,d.m,.06,true))return 'ramal'
 return ''
}
const vista=(d)=>({p:d.p,m:d.m,ma:d.ma})
const m=val=>+val.toFixed(7)
const resultados=[],bloques={},alertas=[],ejemplos=[]
const entrada=(p,q,ma,ramal)=>({...structuredClone(ramal?montura:pie),lab:true,plano:9,p,m:q,ma,impulso:[0,.83],entry:-1})
function trabajo(id,k,p,q,ma,ramal=false){
 const origen=entrada(p,q,ma,ramal)
 if(antesOdespues(origen,false))return
 const b=bloques[id]??={n:0,antes:0,ajuste:0,sinCausa:0,reincidente:0,tras:0,cambioP:0,cambioM:0,giro:0,maxP:0,maxM:0,maxZP:0,maxZM:0,errores:0,maximo_ramal:0}
 const motivos=lotesActivos.filter(l=>F.conflicto(l,origen))
 const toca=motivos.length>0
 b.n++
 if(toca)b.antes++
 try{
   const w=new World(structuredClone(origen))
   const d=w.data,tras=antesOdespues(d,true)
   const pp=dist(origen.p,d.p),mm=dist(origen.m,d.m),aa=Math.abs(origen.ma-d.ma)
   const dzp=Math.abs(height(origen.p)-height(d.p)),dzm=Math.abs(height(origen.m)-height(d.m))
   const cambio=pp+mm+aa>1e-8
   if(cambio)b.ajuste++
   if(cambio&&!toca)b.sinCausa++
   if(tras||lotesActivos.some(l=>F.conflicto(l,d)))b.tras++
   b.cambioP+=Number(pp>1e-8);b.cambioM+=Number(mm>1e-8);b.giro+=Number(aa>1e-8)
   b.maxP=Math.max(b.maxP,m(pp));b.maxM=Math.max(b.maxM,m(mm))
   b.maxZP=Math.max(b.maxZP,m(dzp));b.maxZM=Math.max(b.maxZM,m(dzm))
   if(ramal)b.maximo_ramal=Math.max(b.maximo_ramal,m(dist(d.p,d.m)))
   assert.equal(d.plano,10);assert.equal(cambio,!!w.ajustePlano)
   assert.deepEqual(d.s,origen.s)
   if(cambio)assert(!d.impulso);else assert.deepEqual(d.impulso,origen.impulso)
   const w2=new World(structuredClone(d))
   if(w2.ajustePlano||JSON.stringify(vista(w2.data))!==JSON.stringify(vista(d)))b.reincidente++
   const caso={grupo:id,k,ramal,p,q:undefined,m:q,ma,z:[height(p),height(q)],tras:{...vista(d),ajuste:!!w.ajustePlano}}
   resultados.push(caso)
   if(b.n<3||cambio&&b.ajuste<=2)ejemplos.push(caso)
   if(tras||cambio&&!toca||lotesActivos.some(l=>F.conflicto(l,d)))alertas.push({causa:tras,caso})
 }catch(e){
   b.errores++
   if(b.errores<=5)alertas.push({causa:String(e),grupo:id,k,p,q,ma,ramal})
 }
}
function simular(l){
 const h=l.nuevas,div=rapida?5:1
 for(let j=0;j<h.length;j+=div){
   const b=h[j].p
   const arista=b.length===4?[[lerp(b[0],b[1],.5),lerp(b[2],b[3],.5)]]:b.map((p,i)=>[p,b[(i+1)%b.length]])
   for(const [a,t]of arista){
     const u=(t[0]-a[0])/dist(a,t),v=(t[1]-a[1])/dist(a,t)
     const fin=Math.max(1,Math.ceil(dist(a,t)/.39))
     for(let i=0;i<fin;i++){
       const z=lerp(a,t,(i+.5)/fin)
       const lugar=(d,g=0)=>[z[0]-d*v+u*g,z[1]+d*u+v*g]
       const clave=l.id+'/'
       const resolver=(nombre,p,q,ma,r=false)=>trabajo(clave+nombre,j+'/'+i+'/'+m(dist(z,p))+'/'+m(dist(z,q)),p,q,ma,r)
       for(const d of rapida?[-.71,.03,.69]:[-1.28,-.885,-.585,-.47,-.235,.004,.243,.517,.682,.91,1.31]){
         const p=lugar(d),rumbo=bearing(a,t)
         resolver('a pie',p,pie.m,pie.ma)
         for(const giro of [0.,Math.PI*.5,-Math.PI*.5])resolver('suelta',pie.p,p,rumbo+giro)
         for(const [e,g]of [[d,2.24],[d,-2.18],[d-2,.98],[d+1.86,-1.2]]){
           const q=lugar(e,g)
           resolver('ramal',p,q,bearing(q,p),true)
           if(g>0&&Math.abs(d)>.5)resolver('junto sin cuerda',p,q,bearing(q,p)+.52,false)
         }
       }
     }
   }
 }
}
const inicio=performance.now()
for(const l of lotesActivos){
 console.log(l.id,l.nuevas.length,'prismas')
 simular(l)
 console.log('tiempo',l.id,Math.round(performance.now()-inicio),'ms')
}
const a=lotesActivos.find(l=>l.id==='Margen'),b=lotesActivos.find(l=>l.id==='Curva')
if(a&&b){
 for(const [x,y]of [[a,b],[b,a]])for(let i=0;i<x.nuevas.length;i+=rapida?4:1){
   const anillo=x.nuevas[i].p,centro=u=>u.reduce((q,p)=>[q[0]+p[0]/u.length,q[1]+p[1]/u.length],[0,0])
   const p=centro(anillo),q=centro(y.nuevas[i%y.nuevas.length].p)
   for(let j=0;j<4;j++)trabajo('Dos lugares/'+x.id,i+'/'+j,p,q,j*Math.PI*.5)
 }
}
const control=[]
for(const[funcion,d]of partidas.entries()){
 const previo=structuredClone(d)
 previo.plano=9
 const w=new World(structuredClone(previo))
 assert.deepEqual(w.data.s,previo.s)
 assert.deepEqual(vista(w.data),vista(previo))
 assert(!w.ajustePlano)
 control.push({id:funcion+1,plano:w.data.plano})
}
const reanudaciones=[]
for(const plano of [undefined,1,2,3,4,5,6,7,8,9]){
  const h=lotesActivos[0]
  const p=lerp(h.nuevas[3].p[0],h.nuevas[3].p[2],.5)
  const previo=entrada(p,pie.m,pie.ma)
  previo.plano=plano
  const w=new World(structuredClone(previo))
  assert(w.ajustePlano&&w.data.plano===10&&dist(p,w.data.p)>.001)
  assert.deepEqual(w.data.s,previo.s)
  const z=structuredClone(previo);z.lab=false
  const sin=new World(z)
  assert(!sin.ajustePlano&&sin.data.plano===10);assert.deepEqual(vista(sin.data),vista(previo))
  reanudaciones.push({plano:plano??0,ensayo:w.data.p,maqueta:sin.data.p})
}
const destinos=lotesActivos.map(l=>({id:l.id,prismas:l.nuevas.length,candidatos:[F.candidatos(l,0).length,F.candidatos(l,1).length]}))
for(const [id,b]of Object.entries(bloques))console.log(id,b.n,b.antes,b.ajuste,b.sinCausa,b.tras,b.reincidente,b.errores,b.maxP,b.maxM)
console.log('sumas',resultados.length,alertas.length)
if(alertas.length)console.log(JSON.stringify(alertas.slice(0,4)))
const ficha={aislado,sumas,destinos,bloques,alertas,control,reanudaciones,ejemplos}
guardar('Migracion.json',ficha)
guardar('Partidas.json',resultados,true)
if(!process.argv.includes('--diagnostico')){
 for(const b of Object.values(bloques)){
   assert.equal(b.tras+b.sinCausa+b.reincidente+b.errores,0)
   assert.equal(b.antes,b.ajuste)
 }
 assert.equal(alertas.length,0)
}
