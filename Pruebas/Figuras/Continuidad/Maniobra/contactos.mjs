import {flanco,prueba,web,modulo}from'./base.mjs'
const {T,dist,C,sueloVisual,pisar,apoyos}=await import(prueba('Figuras/Apoyo/Ramal/banco.mjs'))
const {carasEn,closest,wallTramo}=await import(web('geo'))
const {cuello}=await import(web('contactoMula'))
const {min,max,abs,sqrt}=Math
const V=modulo(flanco('volumen'),'function piezas(','function recorrer(',{min,max,abs,sqrt,dist,C},
 'piezas,transformar,distanciaPersona,distancia3,borde,cortar')
const R=modulo(flanco('cordon'),'const v=()=>','function recorrer(',{T,min,max,abs,carasEn,sueloVisual},
 'piezas,transformar,a,b,g,caja,rayo,chocar,cota,muro,radio')
const v=()=>new T.Vector3()
const marca=(w,i)=>({i,t:i/60,atada:w.data.s.ramal,p:w.data.p.slice(),m:w.data.m.slice(),ma:w.data.ma})
const cotaPieza=m=>m.o.name==='Cola'?'cola':'rigida'
// Solo se descartan los huecos de las cajas. Cada arista que entra en el
// volumen se contrasta con el triángulo del otro cuerpo en los dos sentidos.
const ray=new T.Ray(),corte=v(),u=v(),box=new T.Box3()
function segmento(p,q,a,b,c){
 const l=u.subVectors(q,p).length()
 if(l===0)return false
 ray.set(p,u.normalize())
 return ray.intersectTriangle(a,b,c,false,corte)&&corte.distanceTo(p)<l
}
function choque(m,n){
 if(!m.caja.intersectsBox(n.caja))return false
 const {p:j,i:i}=m,{p:y,i:t}=n,c=n.caja
 const s=n.limites??=Array.from({length:t.length/3},()=>new T.Box3())
 let inicia=true
 for(let k=0;k<i.length;k+=3){
  const a=j[i[k]],b=j[i[k+1]],g=j[i[k+2]]
  box.makeEmpty().expandByPoint(a).expandByPoint(b).expandByPoint(g)
  if(!box.intersectsBox(c))continue
  for(let z=0;z<t.length;z+=3){
   const d=y[t[z]],e=y[t[z+1]],f=y[t[z+2]],test=s[z/3]
   if(inicia)test.makeEmpty().expandByPoint(d).expandByPoint(e).expandByPoint(f)
   if(!box.intersectsBox(test))continue
   if(segmento(a,b,d,e,f)||segmento(a,g,d,e,f)||segmento(b,g,d,e,f)||
      segmento(d,e,a,b,g)||segmento(d,f,a,b,g)||segmento(e,f,a,b,g))return true
  }
  inicia=false
 }
 return false
}
export function pruebas(st,w){
 const actores=['elvira','paso0','paso1']
 const {nodes}=st,animal=nodes.mula
 const partes=V.piezas(animal)
 const grupos=Object.fromEntries(['mula',...actores].map(id=>[id,R.piezas(nodes[id])]))
 const r={tics:0,cuadros:0,cascos:apoyos(),botas:apoyos(),pisadas:{mula:0,elvira:0},
  distancias:{},envolventes:{},choques:{},cuerda:{atada:0,suelta:0,oculta:0},
  cruces:[{nombre:'paso0'},{nombre:'paso1'}],incidencias:{},maximos:{}}
 let i=0
 function menor(k,x,info,serie=r.distancias){
  if(!serie[k]||serie[k].x>x)serie[k]={x,...marca(w,i),info}
 }
 function mayor(k,x,info,serie=r.maximos){
  if(!serie[k]||serie[k].x<x)serie[k]={x,...marca(w,i),info}
 }
 function fallo(k,info,serie=r.incidencias){
  const ev=serie[k]??={n:0,i:-1,ventanas:[],peor:null}
  if(ev.i===i)return
  if(ev.i!==i-1||!ev.n)ev.ventanas.push([i,i])
  else ev.ventanas.at(-1)[1]=i
  ev.i=i;ev.n++
  if(!ev.primero)ev.primero={...marca(w,i),info}
 }
 const posiciones=()=>{
  const {p}=w.data
  const gente=w.vecinos.gente
  return [{id:'elvira',p,radio:C.radioElvira},...gente.map((t,k)=>({id:'paso'+k,p:t?.p,radio:.257})).filter(x=>x.p)]
 }
 const actitud=(pasos)=>{
  i++;r.tics++
  const {m,ma,p,s}=w.data
  const pieza=cuello(m,ma)
  for(const [k,id]of ['elvira','mula'].entries()){
   r.pisadas[id]+=pasos[id].length
   const o=nodes[id]
   o.updateMatrixWorld(true)
   if(id==='mula'&&dist(m,p)>43)continue
   pisar(o,k?r.cascos:r.botas,()=>marca(w,i))
  }
  for(const {id,p:q,radio}of posiciones()){
   const sep=dist(m,q)
   menor('centro/'+id,sep)
   if(id!=='elvira'){
    const l=dist(p,q)-C.radioElvira-radio
    menor('disco/Elvira/'+id,l)
    if(l<-.000501)fallo('disco/Elvira/'+id,l)
   }
   const l=sep-C.radioMula-radio
   menor('disco/Mula/'+id,l)
   if(l<-.000501)fallo('disco/Mula/'+id,l)
   if(sep>2.5)continue
   for(const [j,[a,ancho,,e]]of [pieza,pieza[3].grupa,pieza[3].flanco].entries()){
    const d=dist(q,closest(q,a,e.extremo))-ancho-radio
    const k=['testera','grupa','flanco'][j]+'/'+id
    menor(k,d,null,r.envolventes)
    if(d<-.0005)fallo('reserva/'+k,d)
   }
  }
  if(dist(m,p)>43)return
  for(const [j,[a,ancho,,e]]of [pieza,pieza[3].grupa,pieza[3].flanco].entries()){
   const h=wallTramo(a,e.extremo,1.24,true)
   if(!h)continue
   const d=h.d-ancho,k=['testera','grupa','flanco'][j]+'/pared'
   menor(k,d,h.id,r.envolventes)
   if(d<-.0005)fallo('reserva/'+k,h)
  }
  const bordes=[]
  for(const e of carasEn(m))if(e.mode>=0&&dist(closest(m,e.a,e.b),m)<2)bordes.push(V.borde(e,w.data))
  // Los grupos de sacos pueden estar ocultos sin que se oculte su raíz.
  for(const g of partes){
   let visible=true
   for(let o=g.o;o&&o!==animal;o=o.parent)if(!o.visible){visible=false;break}
   if(!visible)continue
   V.transformar(g)
   for(const b of bordes)V.cortar(g,b,(e,t,n,d)=>{
    const k='pared/'+e.id+'/'+t.nombre
    fallo(k,[n,d]);mayor(k,d,n)
   })
   for(const {id,p:q,radio}of posiciones()){
    if(dist(m,q)>2)continue
    const d=V.distanciaPersona(g,q,radio+.16)
    if(d>=radio+.16)continue
    const z=sueloVisual(q)
    const d3=d>radio+.12?d:V.distancia3(g,q,z,z+(id==='elvira'?1.65:1.67),radio+.18)
    const k='perfil/'+id+'/'+cotaPieza(g)
    menor(k,d3-radio,g.nombre)
    if(d3<radio-.000501)fallo(k,[g.nombre,d3-radio])
   }
  }
 }
 const cuadro=()=>{
  r.cuadros++
  const d=w.data
  if(!animal.visible)fallo('oculta',[])
  if(!st.cord.some(o=>o.visible))r.cuerda.oculta++
  else if(d.s.ramal)r.cuerda.atada++;else r.cuerda.suelta++
  if(dist(d.p,d.m)>43)return
  const peaton=posiciones().map(q=>({...q,sep:dist(q.p,d.m)}))
  const examinar=o=>o.sep<2.13||o.id==='elvira'||dist(o.p,d.p)<1.1
  const mallas={}
  for(const id of ['mula',...peaton.filter(examinar).map(t=>t.id)]){
   if(!nodes[id].visible)continue
   nodes[id].updateMatrixWorld(true)
   mallas[id]=grupos[id].filter(R.transformar)
  }
  const pares=(a,b)=>{
   for(const m of mallas[a]||[])for(const n of mallas[b]||[]){
    if(!choque(m,n))continue
    const k=a+'/'+m.nombre+'/'+b+'/'+n.nombre
    fallo(k,corte.toArray(),r.choques)
   }
  }
  for(const {id,p,sep}of peaton){
   if(sep<2.13)pares('mula',id)
   if(id!=='elvira'&&dist(p,d.p)<1.1)pares('elvira',id)
  }
  const mano=nodes.elvira.userData.agarre.getWorldPosition(v()),anilla=animal.userData.agarre.getWorldPosition(v())
  if(d.s.ramal)mayor('entreManoYAnilla',mano.distanceTo(anilla))
  let anterior,longitud=0
  for(const [k,o]of st.cord.entries()){
   if(!o.visible)continue
   const {a,b,g,caja,rayo}=R,h=.5-.0015/o.scale.y
   a.set(0,-h,0).applyMatrix4(o.matrixWorld)
   b.set(0,h,0).applyMatrix4(o.matrixWorld)
   if(anterior)mayor('discontinuidad',anterior.distanceTo(a),k)
   else if(d.s.ramal)mayor('mano',a.distanceTo(mano))
   anterior=b.clone()
   longitud+=a.distanceTo(b)
   const z=R.cota()
   const estado=d.s.ramal?'atada':'suelta'
   menor('ramalSuelo/'+estado,z,k)
   if(z<-.00001)fallo('ramalSuelo/'+estado,[z,k])
   const muro=R.muro()
   if(muro!==undefined)fallo('ramalPared/'+estado,[muro,k])
   caja.makeEmpty().expandByPoint(a).expandByPoint(b)
   rayo.set(a,g.subVectors(b,a).normalize())
   for(const [id,piezas]of Object.entries(mallas)){
    for(const pieza of piezas)R.chocar(pieza,mano,anilla,(nombre,dAnilla,dMano,pt,dedos)=>{
     if(id==='mula'&&dAnilla<.057||id==='elvira'&&d.s.ramal&&dMano<.082)return
     const clave='ramal/'+estado+'/'+id+'/'+(dedos?'dedos':nombre)
     fallo(clave,[dAnilla,dMano,k]);mayor(clave,id==='mula'?dAnilla:dMano,k)
    })
   }
  }
  if(anterior){
   mayor('anilla',anterior.distanceTo(anilla))
   mayor('longitud'+(d.s.ramal?'Atada':'Suelta'),longitud)
  }
 }
 function cerrar(){
  delete r.cascos.prev;delete r.botas.prev;delete r.cruces
  return r
 }
 return {actitud,cuadro,cerrar}
}
