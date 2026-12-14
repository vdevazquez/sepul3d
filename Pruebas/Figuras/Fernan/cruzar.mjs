import {G,leer,guardar,fuentes,partes}from'./banco.mjs'
const {height,wall,invadido,move,dist,path,roads}=G
const anterior=leer('../Continuidad/Hilo/Flanco/Talud/Base.json')
const salida={fuentes,cada:{},ejes:{},errores:[]}
for(const [k,hz,v,r,d,antes]of anterior.pruebas){
 const l=anterior.lineas[k],a=d>0?l.q:l.r,b=d>0?l.r:l.q,animal=r>.4
 const key=l.clase
 const q=salida.cada[key]??={muestras:0,inicioInvalido:0,antes:0,llegan:0,soloLegal:0,completanLegales:0,maxDesnivel:0}
 q.muestras++;q.antes+=antes
 const libre=!wall(a,r-.0005,true)&&!invadido(a,r-.0005)
 if(!libre)q.inicioInvalido++
 else q.soloLegal++
 let p=a
 for(let i=0;i<l.largo/v*hz+12;i++){
  const resto=dist(p,b)
  if(resto<.00001)break
  const t=Math.min(1,v/hz/resto),w=move(p,[p[0]+(b[0]-p[0])*t,p[1]+(b[1]-p[1])*t],r,true,[],animal)
  if(dist(p,w)<1e-8)break
  p=w
 }
 const ok=dist(p,b)<.00001
 if(ok){
  q.llegan++
  if(libre)q.completanLegales++
 }
 if(libre)q.maxDesnivel=Math.max(q.maxDesnivel,Math.abs(height(p)-height(a)))
 if((key==='cruce'&&ok)||(key!=='cruce'&&!ok))salida.errores.push({k,hz,v,r,d,antes,libre,p})
}
for(const id of ['292739207','292739247']){
 const eje=path(roads.find(r=>String(r[5])===id)[2]),cercanos=partes.flatMap(q=>q.puntos.map(p=>eje.near(p).m))
 const inicio=Math.min(...cercanos)-1.25,fin=Math.max(...cercanos)+1.25
 let menor=Infinity,s,pt
 const incidencias=[]
 for(let m=inicio;m<fin;m+=.01){
  const p=eje.at(m),h=wall(p,1.98,true)
  if(!h||!(h.id==='Fernan12'))continue
  if(h.d<menor){menor=h.d;s=m;pt=p}
  if(h.d<.57)incidencias.push(m)
 }
 salida.ejes[id]={inicio,fin,menor,s,pt,tramo:incidencias.length?[incidencias[0],incidencias.at(-1)]:null}
}
console.log(partes.length,salida.cada,salida.ejes)
guardar(salida,'Cruces')
