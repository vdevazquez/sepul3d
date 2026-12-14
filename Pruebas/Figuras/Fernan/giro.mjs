/** Tránsitos de Elvira con S2 y media vuelta, con la misma lógica que la marcha
 * asistida. El corredor alto se ensaya en paralelo al eje, sin mover la cartografía. */
import {G,M,Q,F,guardar,leer,fuentes} from './banco.mjs'
import {punto,margen,cuello} from './bandas.mjs'
import {guiaAlta,guiaBaja} from './guia.mjs'
import assert from 'node:assert/strict'
const {path,roads,dist,height}=G
const {C,World,bearing}=M
const referencia=leer('../Continuidad/Hilo/Flanco/Peldaños/05.json')
const salida={fuentes,recorridos:[]}
const soloGuias=!!process.env.GUIAS
if(soloGuias)salida.guias=[]
const bandas=process.env.TANTEO ?
 [0,.2,.4,.6].flatMap(b=>[23,24,25].map(pk=>[292739247,b,pk,38])) :
 [[292739207,-1.1,54,74],[292739207,-1.2,54,74],[292739207,-1.3,54,74],[292739247,0,23,38],[292739247,.6,23,38]]
for(const [id,banda,inicio,fin]of bandas){
 const guia=banda===-1.30&&inicio===54?guiaAlta(G):banda===.60&&inicio===23?guiaBaja(G):null
 if(soloGuias&&!guia)continue
 const eje=path(roads.find(q=>q[5]==id)[2])
 // En la calzada alta la separación solo es necesaria en el extremo
 // de la curva. Cerca de 74 m el giro se prueba sobre el propio eje.
 const via=m=>punto(eje,m,id===292739207 ? banda*Math.max(0,Math.min(1,(71-m)/5)):banda)
 const original=path(Array.from({length:(fin-inicio)*5+1},(_,i)=>via(inicio+i*.2)))
 const ruta=guia||original
 if(guia)assert.deepEqual(guia.points,original.points)
 if(soloGuias)salida.guias.push({id,inicio,fin,longitud:ruta.length,creciente:guia.entrada(1),decreciente:guia.entrada(-1)})
 for(const sentido of process.env.TANTEO?[-1]:[-1,1])for(const hz of process.env.TANTEO?[60,120]:[30,60,120]){
  const d=structuredClone(referencia),pk=sentido>0?inicio:fin
  d.plano=9;d.lab=true;d.t=0;d.entry=-1;d.s.ramal=true
  delete d.impulso;delete d.paseo;delete d.rondaLope
  d.p=via(pk)
  // La longitud en planta puede acortarse en la curva. Imponer 2,22 m
  // en línea recta evita inicializar a Elvira dentro de la testera.
  const prev=via(pk-sentido*2.22)
  d.m=prev.map((x,k)=>d.p[k]+(x-d.p[k])*2.22/dist(prev,d.p))
  d.ma=d.a=d.yaw=bearing(d.m,d.p)
  if(guia){
   const e=guia.entrada(sentido)
   assert.deepEqual({p:d.p,m:d.m,a:d.a,ma:d.ma,yaw:d.yaw},e)
   Object.assign(d,e)
  }
  const w=new World(d)
  w.configure(false,true)
  const referenciaValida=!F.afectaFernan(d.p,d.m,d.ma,true)&&Q.despeje(d.p,Q.cuello(d.m,d.ma))>0&&!w.ajustePlano&&dist(w.data.p,d.p)<1e-4&&dist(w.data.m,d.m)<1e-4
  const casos=[]
  for(const [l,dir] of [sentido,-sentido].entries()){
   const c={id,banda,inicio,fin,hz,dir,giro:l===1,referenciaValida,peor:{},contactos:{},tics:0}
   const finM=dir>0?ruta.length:0,dt=1/hz
   w.startWalk(ruta,dir,1.65,finM)
   const medir=(k,v,n)=>{
    const a=c.peor[k]
    if(!a||v<a.valor)c.peor[k]={valor:v,tic:c.tics,n}
    if(v<-.0005)c.contactos[k]=(c.contactos[k]||0)+1
   }
   for(let i=0;i<=hz*45;i++){
    const {p,m,ma}=w.data
    const a=margen(p,C.radioElvira),b=margen(m,C.radioMula),h=cuello(m,ma)
    if(c.tics){
     const previa=c.anterior
     for(const [x,n]of [[p,'Elvira'],[m,'Mula']]){
      const dy=Math.abs(height(x)-height(previa[n]))
      const dx=dist(x,previa[n]);if(dx>.001){
       const g=dy/dx
       if(!c.grado[n]||g>c.grado[n].ratio)c.grado[n]={ratio:g,tic:c.tics,x}
      }
     }
    }else c.grado={}
    c.anterior={Elvira:p,Mula:m}
    medir('pie',a.libre,a.n);medir('mula',b.libre,b.n);medir('carga',h.d,[h.id,h.tipo])
    medir('conElvira',Math.min(dist(p,m)-C.radioElvira-C.radioMula,Q.despeje(p,Q.cuello(m,ma))))
    medir('linea',F.cruzaFernan(p,m,.06)?-1:1)
    medir('rasante',.48*dist(p,m)-Math.abs(height(p)-height(m)))
    medir('tension',3.15-dist(p,m))
    if(!w.follow||i===hz*45){
     c.p=p;c.m=m;c.ma=ma;c.aviso=w.info;c.faltaM=Math.abs(finM-ruta.near(p).m)
     c.ok=c.faltaM<.12
     break
    }
    w.step(dt);w.camera(dt);c.tics++
   }
   delete c.anterior;casos.push(c)
   console.log(id,banda,inicio,hz,dir,l,c.grado.Elvira?.ratio.toFixed(2),c.grado.Mula?.ratio.toFixed(2),c.aviso,c.faltaM.toFixed(3),c.referenciaValida,c.contactos)
   if(!c.ok)break
   for(let i=0;i<hz;i++){w.step(dt);w.camera(dt)}
  }
  salida.recorridos.push(...casos)
 }
}
if(soloGuias){
 const previos=leer('Giros.json').recorridos.filter(q=>q.banda===-1.3||q.banda===.6)
 const ahora=JSON.parse(JSON.stringify(salida.recorridos,(k,v)=>typeof v==='number'?+v.toFixed(7):v))
 assert.deepEqual(ahora,previos)
 assert.equal(ahora.length,24)
 for(const q of ahora){
  assert(q.ok&&q.referenciaValida&&!Object.keys(q.contactos).length)
  assert(q.peor.carga.valor>.1&&q.grado.Elvira.ratio<.31&&q.grado.Mula.ratio<.31)
 }
}
guardar(salida,soloGuias?'Guias':process.env.TANTEO?'Tanteo':'Giros')
