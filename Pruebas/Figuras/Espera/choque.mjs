export function probarContacto(T){
 const v=()=>new T.Vector3()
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
 return choque
}
