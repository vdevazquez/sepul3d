/** Verifica el ramal tal como aparece a 30 o 60 Hz. El eje de cada tramo se
 * enfrenta a cada triángulo visible, a los muros y a la cota de suelo. */
import {wall,banco,T,dist,sueloVisual}from '../../../Apoyo/Ramal/banco.mjs'
import {carasEn}from '../../../../../PrototipoWeb/geo.js'
import {empezar,avanzar,lugares,planes,paso,marca}from './encerrar.mjs'
import {guiones,abrir,ejecutar}from './guiones.mjs'
import fs from 'node:fs'
const {min,max,abs}=Math
const tics=process.env.DIBUJO==="60"?1:2
const archivo=s=>new URL(s,import.meta.url)
const v=()=>new T.Vector3()
function piezas(raiz){
 const g=[]
 raiz.traverse(o=>{
  if(!o.isMesh)return
  const n=o.geometry.attributes.position.count
  const lado=process.env.LADOS&&(o.name.startsWith('Antebrazo')||o.name==='Manga'||o.name==='Zapato'||o.name.startsWith('Pierna'))?((o.name.startsWith('Antebrazo')?o.parent.position:o.position).x<0?' Izq':' Der'):''
  const etiqueta=o.parent.name.startsWith('Saco')?o.parent.name:o.name+lado
  g.push({o,n,nombre:etiqueta,p:Array.from({length:n},v),i:o.geometry.index.array,caja:new T.Box3()})
 })
 return g
}
function transformar(g){
 const {o,n,p,caja}=g
 if(!o.visible||!o.parent.visible)return false
 const a=o.geometry.attributes.position
 caja.makeEmpty()
 for(let j=0;j<n;j++)caja.expandByPoint(p[j].fromBufferAttribute(a,j).applyMatrix4(o.matrixWorld))
 return true
}
const rayo=new T.Ray(),caja=new T.Box3(),corte=v(),a=v(),b=v(),h=v(),g=v()
const radio=.012
function chocar(r,punto,anilla,impacto){
 const {i,p}=r
 if(!r.caja.intersectsBox(caja))return
 const l=a.distanceTo(b)
 for(let j=0;j<i.length;j+=3){
  if(!rayo.intersectTriangle(p[i[j]],p[i[j+1]],p[i[j+2]],false,corte))continue
  if(corte.distanceTo(a)>l+.0000001)continue
  // Aísla el acople metálico en la anilla. Se conserva el recuento bruto.
  // El último aro del puño de la manga aún es tejido. Identificar la
  // piel con el mismo atributo de material que emplea el juego.
  const hilo=r.o.geometry.attributes.hilo
  const mano=r.o.name==='Antebrazo y mano'&&(hilo?hilo.getW(i[j])%32===5:i[j]>=96)
  impacto(r.nombre,corte.distanceTo(anilla),corte.distanceTo(punto),corte,mano)
 }
}
const suelo=[0,0]
function rasante(f){
 h.lerpVectors(a,b,f)
 suelo[0]=h.x;suelo[1]=-h.z
 return h.y-sueloVisual(suelo)-radio
}
function cota(){
 // La retícula LiDAR de 0,50 m se triangula por la misma diagonal en todo
 // el banco. Incluye extremos, quiebros x/y y x−y, y cada 1 cm entre ellos.
 const n=Math.ceil(a.distanceTo(b)*100)
 let z=Infinity
 for(let j=0;j<=n;j++)z=min(z,rasante(j/n))
 for(const [u,w]of [[a.x,b.x],[-a.z,-b.z],[a.x+a.z,b.x+b.z]]){
  for(let k=Math.floor(2*min(u,w))+1;k<2*max(u,w);k++)z=min(z,rasante((.5*k-u)/(w-u)))
 }
 return z
}
function muro(){
 const x=a.x,y=-a.z,dx=b.x-x,dy=-b.z-y
 for(const e of carasEn([x,y])){
  if(e.mode<0)continue
  const ux=e.b[0]-e.a[0],uy=e.b[1]-e.a[1]
  const l=dx*uy-dy*ux
  if(abs(l)<1e-10)continue
  const px=e.a[0]-x,py=e.a[1]-y,t=(px*uy-py*ux)/l,u=(px*dy-py*dx)/l
  if(t<0||t>1||u<0||u>1)continue
  const altura=a.y+(b.y-a.y)*t
  if(altura>=e.bottom&&altura<=e.top)return e.id
 }
}
function recorrer(k,nombre){
 const normal=k===-1,w=normal?abrir(nombre):empezar(k),d=w.data,st=banco(),fig=piezas(st.nodes.mula),jug=piezas(st.nodes.elvira)
 const r={k,nombre,lugar:normal?'Juego':lugares[k].nombre,acciones:[],cuadros:0,atada:0,suelta:0,ocultos:0,terreno:0,
   paredes:0,atraviesa:0,tocaAnimal:0,tocaElvira:0,anclaje:0,extremos:{},piezas:{},muros:{}}
 let anterior
 if(normal)st.draw(w,paso,false,false)
 for(let j=0;j<(normal?guiones:planes)[nombre].fin;j++){
  if(normal)ejecutar(w,nombre,j,r.acciones)
  else avanzar(w,k,nombre,j,r.acciones)
  st.pisadas.avanzar(w);w.camera(paso,false,false)
  if((j+1)%tics)continue
  st.draw(w,paso*tics,false,true);r.cuadros++
  const medir=(id,dato,minimo=false,tramo)=>{
   if(!r.extremos[id]||(minimo?-1:1)*(dato-r.extremos[id].dato)>0)
    r.extremos[id]={dato,tramo,...marca(j+1,w)}
  }
  medir('altura',abs(sueloVisual(d.p)-sueloVisual(d.m)))
  if(!st.cord.some(o=>o.visible)){r.ocultos++;continue}
  if(d.s.ramal)r.atada++;else r.suelta++
  const anilla=st.nodes.mula.userData.agarre.getWorldPosition(v()),mano=st.nodes.elvira.userData.agarre.getWorldPosition(v())
  if(process.env.EXTREMOS){
   const e=r.cabos??={anilla:0,mano:0,anillaSuelo:0,manoSuelo:0,roce:0}
   if(d.s.ramal){
    a.copy(mano);b.set(d.p[0],a.y,-d.p[1]);if(muro()!==undefined)e.mano++
    if(rasante(0)<0)e.manoSuelo++
   }
   a.copy(anilla);b.set(d.m[0],a.y,-d.m[1]);if(muro()!==undefined)e.anilla++
   if(rasante(0)<0)e.anillaSuelo++
  }
  const actor=fig.filter(transformar),elvira=jug.filter(transformar)
  if(process.env.EXTREMOS&&d.s.ramal){
   const o=st.nodes.elvira,q=o.worldToLocal(mano.clone())
   const a=r.brazo??={manga:0,bajo:0,interior:0,menor:3,profundo:0}
   const tela=Math.hypot(q.x/.231,q.z/.177)
   a.menor=min(tela,a.menor)
   if(tela<1)a.interior++
   const borde=wall(d.p,.84,d.lab,o.position.y+.84)
   if(borde?.d>0){
    const {c}=borde,nx=(d.p[0]-c[0])/borde.d,ny=(d.p[1]-c[1])/borde.d
    const {brazo,bajo}=st.gestoRamal
    for(const g of elvira)if(g.o===brazo||g.o===bajo){
     let invadido=0
     for(const v of g.p)invadido=max(invadido,(c[0]-v.x)*nx+(c[1]+v.z)*ny)
     if(invadido>.0001){if(g.o===brazo)a.manga++;else a.bajo++}
     a.profundo=max(invadido,a.profundo)
    }
   }
  }
  const curva=[]
  const vistos=new Set(),paredes=new Set()
  let bajo=false,longitud=0,cuerpo=false,torso=false,enganche=false
  if(d.s.ramal)medir('entreManoYAnilla',anilla.distanceTo(mano))
  for(const [i,o]of st.cord.entries()){
   if(!o.visible)continue
   const pos=.5-.0015/o.scale.y
   a.set(0,-pos,0).applyMatrix4(o.matrixWorld)
   b.set(0,pos,0).applyMatrix4(o.matrixWorld)
   if(!curva.length)curva.push(a.clone())
   curva.push(b.clone())
   longitud+=a.distanceTo(b)
   if(process.env.SALTOS)medir('tramo',a.distanceTo(b),false,i)
   const d0=cota()
   medir(d.s.ramal?'sueloAtada':'sueloSuelta',d0,true,i)
   if(d0<-.00001)bajo=true
   const id=muro()
   if(id!==undefined){
    paredes.add(id)
    if(process.env.EXTREMOS){
     const q=r.marcaMuro??={primero:j+1,ultimo:j+1,cruces:[]}
     q.ultimo=j+1
     if(j+1>=((q.cruces.at(-1)?.i??-30)+30))q.cruces.push({...marca(j+1,w),a:[a.x,-a.z,a.y],b:[b.x,-b.z,b.y],iTramo:i,id,plano:st.gestoRamal.pared,
       hit:wall(d.p,1.5,d.lab),hitM:wall(d.m,1.5,d.lab)})
    }
   }
   caja.makeEmpty().expandByPoint(a).expandByPoint(b)
   rayo.set(a,g.subVectors(b,a).normalize())
   function anotar(pieza,distBoca,distMano,pt,dedos=false,persona=false){
    if(!persona&&distBoca<.057||persona&&d.s.ramal&&distMano<.082){enganche=true;return}
    if(persona)torso=true;else cuerpo=true
    const id=(persona?'Elvira':'Mula')+'/'+(process.env.MANOS&&dedos?'Palma y dedos '+pieza.slice(-3):pieza)
    const h=r.piezas[id]??={primero:j+1,ultimo:j+1,total:0,atada:0,suelta:0,maximo:0}
    h.ultimo=j+1
    if(!vistos.has(id)){
     h.total++
     if(d.s.ramal)h.atada++;else h.suelta++
     vistos.add(id)
    }
    const alcance=persona?distMano:distBoca
    if(alcance>h.maximo){h.maximo=alcance;h.punto=[pt.x,-pt.z,pt.y];h.tramo=i;h.marca=marca(j+1,w)}
   }
   for(const pieza of actor)chocar(pieza,mano,anilla,anotar)
   for(const pieza of elvira)chocar(pieza,mano,anilla,(...args)=>anotar(...args,true))
  }
  if(process.env.SALTOS){
   if(d.s.ramal&&curva.length===11){
    const z=r.curva??={ct:0,codo:0,agudos:0,atras:0,suma:0}
    for(let t=1;t<10;t++){
     const p=curva[t],a=g.subVectors(p,curva[t-1]),b=h.subVectors(curva[t+1],p)
     const grados=a.angleTo(b)*180/Math.PI
     if(t===1){
      medir('giroMano',grados,false,t);z.ct++;z.suma+=grados
      if(grados>90)z.codo++
     }else medir('giroMedio',grados,false,t)
     if(grados>90)z.agudos++
     if(grados>120)z.atras++
    }
   }
   if(anterior&&j===anterior.j+tics&&curva.length===anterior.curva.length){
    const fin=curva.length-1
    if(d.s.ramal){
     const u=v().subVectors(curva[0],anterior.curva[0]),v1=v().subVectors(curva[fin],anterior.curva[fin]),ref=v()
     for(let n=0;n<=fin;n++){
      const q=curva[n],p=anterior.curva[n]
      medir('saltoAtada',q.distanceTo(p),false,n)
      ref.copy(p).addScaledVector(u,1-n/fin).addScaledVector(v1,n/fin)
      medir('saltoLocal',q.distanceTo(ref),false,n)
     }
     medir('variacion',abs(longitud-anterior.longitud))
    }
   }
   if(anterior&&j===anterior.j+tics&&d.s.ramal===false&&anterior.ramal)
    medir('soltar',abs(longitud-anterior.longitud))
   anterior={curva,longitud,j,ramal:d.s.ramal}
  }
  if(bajo)r.terreno++
  if(cuerpo||torso)r.atraviesa++
  if(cuerpo)r.tocaAnimal++
  if(torso)r.tocaElvira++
  if(enganche)r.anclaje++
  if(paredes.size){
   r.paredes++
   for(const id of paredes)r.muros[id]=(r.muros[id]||0)+1
  }
  medir(d.s.ramal?'longitudAtada':'longitudSuelta',longitud)
 }
 console.log(k,nombre,r.atraviesa,r.terreno,r.paredes,r.tocaAnimal,r.tocaElvira)
 return r
}
const casos=[]
for(const k of (process.env.LUGARES||(process.env.NORMAL?'-1':lugares.map((_,i)=>i).join(','))).split(',').map(Number))
 for(const nombre of (process.env.PLANES||Object.keys(k===-1?guiones:planes).join(',')).split(',')){
  casos.push(recorrer(k,nombre))
  fs.writeFileSync(archivo(process.env.SALIDA||'Cordon.json'),JSON.stringify(casos,(k,v)=>typeof v==='number'?+v.toFixed(8):v,2)+'\n')
 }
