// Reparto por longitud de arco. La vuelta alrededor de la saya requiere
// más de un nudo junto a la mano cuando el resto del ramal queda flojo.
function repartir(r,x){
 const a=r.molde??=x.map(p=>p.clone())
 const d=r.reparto??=new Float64Array(x.length)
 const n=x.length-1
 for(let i=1;i<=n;i++){
  a[i].copy(x[i])
  if(i>1)d[i]=d[i-1]+a[i].distanceTo(a[i-1])
 }
 let j=2
 for(let i=2;i<n;i++){
  const t=d[n]*(i-1)/(n-1)
  while(j<n&&d[j]<t)j++
  r.q.lerpVectors(a[j-1],a[j],(t-d[j-1])/(d[j]-d[j-1]||1))
  x[i].lerp(r.q,.72)
 }
}
