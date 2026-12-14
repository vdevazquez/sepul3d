// Restaurar una partida del plano 9 y poder salir andando al cargar el plano 10.
// La maqueta de Catastro mantiene su terreno y su plano, sin obstáculos de ensayo.
import {M,A,G,F,L,lotesActivos,antes,cuelloAntes,sumas,aislado} from '../../Subida/Ladera/banco.mjs'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const red=x=>+x.toFixed(5),hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex')
const leer=n=>JSON.parse(readFileSync(new URL(n,import.meta.url)))
const {dist,closest,lerp,height}=G
const {C,World,bearing,offset}=M
const r=[C.radioElvira,C.radioMula],epsilon=.0005
const campo=G.fixedObstacles(true,true).concat(M.props)
const carro=M.props.find(x=>x[0]===G.places.corral)
const salida=[],riesgos=[]
const mula=leer('../../../Pruebas/Porte/Maniobras/cargarS1.json')
const pie=leer('../../../Pruebas/Mision/Partidas/07_Alba_publica.json')
assert(!pie.s.ramal&&pie.s.escena==='calle')
function animal(d,g,f){
 const v=f.cuello(d.m,d.ma)
 for(const [a,R,,b]of [v,v[3].grupa,v[3].flanco]){
    if(g.wallTramo(a,b.extremo,R-epsilon,true))return 'muro'
    if(dist(carro[0],closest(carro[0],a,b.extremo))<R+carro[1]-epsilon)return 'carro'
 }
 return f.despeje(d.p,v)<-epsilon?'pie':''
}
const choca=(d,g)=>[d.p,d.m].some((p,k)=>g.wall(p,r[k]-epsilon,true)||g.invadido(p,r[k]-epsilon)||campo.some(o=>g.nearObstacle(p,o,r[k]-epsilon)))
function valida(d){
 if(choca(d,antes)||animal(d,antes,cuelloAntes))return false
 if(!d.s.ramal)return true
 return dist(d.p,d.m)>1.84&&dist(d.p,d.m)<3.1&&antes.clear(d.p,d.m,.096,true)&&!antes.onStairs(d.p)&&!antes.onStairs(d.m)&&Math.abs(height(d.p)-height(d.m))<.46*dist(d.p,d.m)
}
function avance(inicio,l,rumbo,hz){
 const w=new World(structuredClone(inicio)),d=w.data
 d.yaw=d.a=rumbo
 const p=d.p,m=d.m
 let zona=Infinity,pasada=0,muros=0,otra=0,cuadra=0,cam=0,menor=Infinity
 for(let i=0;i<hz/2;i++){
   const a=d.p
   w.step(1/hz,{y:1})
   const v=w.camera(1/hz)
   const golpe=animal(d,G,A)
   if(choca(d,G))muros++
   if(golpe==='carro')cuadra++
   if(golpe&&golpe!=='carro'||F.conflicto(l,d))otra++
   if(G.wall(v.position,.119,true,v.z)||v.z<height(v.position)+.12)cam++
   menor=Math.min(menor,v.arm)
   zona=Math.min(zona,dist(d.p,carro[0])-r[0]-carro[1])
   pasada=Math.max(pasada,Math.abs(height(d.p)-height(a)))
 }
 return {distancia_m:red(dist(p,d.p)),mula_m:red(dist(m,d.m)),carro_m:red(zona),salto_m:red(pasada),muros,otra,cuadra,cam,brazo_m:red(menor)}
}
function probar(l,k,p,q,ma,rumbo,hz){
 const d=Object.assign(structuredClone(q?mula:pie),{lab:true,plano:9,p,entry:-1,trail:[],t:0})
 for(const a of ['paseo','rondaLope','impulso'])delete d[a]
 if(q)Object.assign(d,{m:q,ma})
 if(!valida(d)||!F.conflicto(l,d))return
 const w=new World(structuredClone(d)),fin=w.data
 assert(w.ajustePlano&&fin.plano===L.PLANO)
 assert.deepEqual(fin.s,d.s)
 const contacto=animal(fin,G,A),choque=choca(fin,G)
 const inicial=dist(p,fin.p)>.001?bearing(p,fin.p):rumbo
 const pruebas=[]
 for(const dir of [inicial,rumbo,rumbo+Math.PI,rumbo-Math.PI/2,rumbo+Math.PI/2,inicial-.7,inicial+.7,inicial+Math.PI]){
   const h=avance(fin,l,dir,hz)
   h.rumbo=red(dir)
   h.libre=h.distancia_m>=.32&&!(h.muros||h.otra||h.cuadra||h.cam)
   pruebas.push(h)
   if(h.libre)break
 }
 const buen=pruebas.at(-1),exito=buen.libre&&!choque&&!contacto
 const fila={lote:l.id,k,hz,ramal:!!q,p,m:q,tras:[fin.p,fin.m],choque,contacto,ajuste_m:red(dist(p,fin.p)),salidas:pruebas.length,primera:pruebas[0],buen,exito}
 salida.push(fila)
 if(!exito)riesgos.push(fila)
}
for(const l of lotesActivos.filter(x=>['Curva','Peana'].includes(x.id))){
 for(const [i,{p}]of l.nuevas.entries()){
  const segmentos=p.length>4?p.map((a,j)=>[a,p[(j+1)%p.length]]):[[lerp(p[0],p[1],.5),lerp(p[2],p[3],.5)]]
  for(const [j,[a,b]]of segmentos.entries()){
    const dir=bearing(a,b),centro=lerp(a,b,.5)
    for(const [u,t] of (p.length>4?[-.34,0,.2]:[-.51,0,.51]).entries()){
     const pin=offset(centro,dir+Math.PI/2,t),hz=[30,60,120][(u+i+j)%3]
     const index=[i,j,u]
     probar(l,index,pin,null,0,dir,hz)
     for(const giro of [0,Math.PI,Math.PI/2,-Math.PI/2]){
       const q=offset(pin,dir+giro,2.1)
       probar(l,index,pin,q,bearing(q,pin),dir,hz)
     }
    }
  }
 }
}
const lotes={}
for(const l of lotesActivos.filter(x=>['Curva','Peana'].includes(x.id))){
 const filas=salida.filter(x=>x.lote===l.id),fallo=filas.filter(x=>!x.exito)
 assert(filas.length>0)
 lotes[l.id]={
  poligonos:hash(l.nuevas.map(x=>x.p)),guardados:filas.length,mula_con_ramal:filas.filter(x=>x.ramal).length,
  salidas:filas.filter(x=>x.exito).length,primera:filas.filter(x=>x.primera.libre).length,
  fallos:fallo.length,contacto_al_cargar:filas.filter(x=>x.contacto||x.choque).length,
  camara_primer_rumbo:filas.filter(x=>x.primera.cam).length,
  menor_avance_m:Math.min(...filas.map(x=>x.buen.distancia_m)),mayor_paso_vertical_m:Math.max(...filas.map(x=>x.buen.salto_m)),
  firmas:hash(filas),muestra:fallo.slice(0,2)}
}
const entrega={nota:'Posiciones de control en planta libres en el plano 9 y afectadas por un obstáculo del plano 10. Carga mediante World, nuevo arranque y medio segundo de marcha real. Éxito al avanzar al menos 32 cm sin choque con el muro, la bestia, el carro del corral ni la cámara. Hasta ocho rumbos ensayados por caso. Los brazos se miden en tercera persona.',aislado,sumas,plano:L.PLANO,hz:[30,60,120],lotes}
console.log(JSON.stringify(lotes))
if(process.argv[2]&&!process.argv[2].startsWith('-'))writeFileSync(process.argv[2],JSON.stringify(entrega,null,1)+'\n')
if(process.env.TRAZAS)writeFileSync(process.env.TRAZAS,JSON.stringify(salida)+'\n')
assert.equal(riesgos.length,0)
