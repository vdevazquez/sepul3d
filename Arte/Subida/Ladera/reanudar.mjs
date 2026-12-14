// Al cargar la partida se dan pasos reales a 60 Hz en una serie de direcciones de salida.
// Cada caso usa entrada, aceleración, avance de la mula y contactos del motor principal.
import {G,F,M,leer,dir,guardar} from './banco.mjs'
import {strict as assert} from 'node:assert'
const {radioMula:rm,radioElvira:rp,simulacionHz:hz}=M.C
const partida=n=>leer(dir('../../../Pruebas/Mision/Partidas/'+n+'.json'))
const bases=[partida('07_Alba_publica'),partida('05_Camino_del_Trigo')]
const banco=leer(dir('Partidas.json'))
const grupos={},trazas=[]
function ensayo(x){
 const r=grupos[x.grupo]??={casos:0,entradas:0,exitos:0,choques:0,capturas:0,minimo:1,fallos:[]}
 const previo={...structuredClone(bases[+x.ramal]),plano:9,lab:true,p:x.p,m:x.m,ma:x.ma,entry:-1}
 const inicial=new M.World(structuredClone(previo))
 assert(inicial.ajustePlano)
 assert.deepEqual(inicial.data.s,previo.s)
 const pos=inicial.data.p
 const prior=M.bearing(x.tras.m,pos)
 r.casos++
 let exito=false,mejor=0
 for(const factor of [0,2,-2,4,-4,6,-6,8,1,-1,3,-3,5,-5,7,-7]){
   const copia=structuredClone(inicial.data)
   copia.yaw=copia.a=prior+factor*Math.PI/8
   const w=new M.World(copia)
   assert(!w.ajustePlano)
   assert(w.configure(true,true))
   assert(w.configure(false,true))
   r.entradas++
   let fallo=''
   for(let j=0;j<20;j++){
     w.step(1/hz,{y:1})
     const d=w.data
     if(G.wall(d.p,rp-.0005,true)||G.wall(d.m,rm-.0005,true)||F.afectaMuretes(d)){fallo='contacto';break}
     if(x.ramal&&(G.dist(d.p,d.m)>3.15+.00001||!G.clear(d.m,d.p,.06,true)||G.onStairs(d.m)||G.onStairs(d.p))){fallo='ramal';break}
   }
   const distancia=G.dist(pos,w.data.p)
   if(fallo){r.choques++;continue}
   mejor=Math.max(mejor,distancia)
   if(distancia>.20){
     exito=true;r.exitos++
     const v=JSON.stringify(w.data),z=new M.World(JSON.parse(v))
     assert(!z.ajustePlano)
     assert.equal(JSON.stringify(z.data),v);r.capturas++
     if(r.casos<=2)trazas.push({id:x.grupo,k:x.k,inicial:[pos,inicial.data.m],final:[w.data.p,w.data.m],pasos:20,distancia})
     break
   }
 }
 r.minimo=Math.min(r.minimo,mejor)
 if(!exito&&r.fallos.length<4)r.fallos.push({k:x.k,tras:x.tras,mejor})
}
const cuenta={}
for(const v of banco){
 if(!v.tras.ajuste||v.grupo.startsWith('Dos lugares/'))continue
 const q=(cuenta[v.grupo]??=0)
 cuenta[v.grupo]++
 if(q%13!==0)continue
 ensayo(v)
}
const errores=Object.values(grupos).reduce((a,r)=>a+r.casos-r.exitos,0)
console.log(JSON.stringify({errores,grupos}))
guardar('Reanudacion.json',{hz,criterio:'Un caso de cada trece con corrección de posiciones, agrupados por lote y tipo de reanudación. Salida de al menos 20 cm en 20 actualizaciones de 1/60 s, hasta 16 direcciones. Guardado y apertura en el apoyo final.',grupos,trazas})
if(!process.argv.includes('--diagnostico'))assert.equal(errores,0)
