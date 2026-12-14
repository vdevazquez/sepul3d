// Suelo de presentación. La marcha conserva Perfil_2 y las sondas del pie
// reciben la superficie nueva, incluida la cota superior de un canto común.
export function superficieTabicas(perfil,activa){
 const indice=new Map()
 if(activa){
  const v=perfil.vertices.map(p=>p.map(Math.fround))
  for(const [a,b,c,t]of perfil.triangulos){
   if(t!==0)continue
   const [x,y,z]=v[a],[u,w,h]=v[b],[p,q,k]=v[c]
   const dx=u-x,dy=w-y,ex=p-x,ey=q-y,D=dx*ey-dy*ex
   if(!(D>0))throw Error('Revisar orientación del suelo del Salvador')
   const fila=[x,y,z,h-z,k-z,ey/D,-ex/D,-dy/D,dx/D]
   const f0=Math.floor((152.5-Math.max(y,w,q))*2-1e-7),f1=Math.floor((152.5-Math.min(y,w,q))*2+1e-7)
   const c0=Math.floor((152.5+Math.min(x,u,p))*2-1e-7),c1=Math.floor((152.5+Math.max(x,u,p))*2+1e-7)
   for(let f=f0;f<=f1;f++)for(let j=c0;j<=c1;j++){
    const id=f*1000+j
    if(!indice.has(id))indice.set(id,[])
    indice.get(id).push(fila)
   }
  }
 }
 return (x,y)=>{
  if(!activa||x< -57||x> -45||y<29||y>40)return
  const id=1000*Math.floor((152.5-y)*2)+Math.floor((152.5+x)*2)
  const col=indice.get(id)
  if(!col)return
  let alto=-Infinity
  for(let i=0;i<col.length;i++){
   const f=col[i],dx=x-f[0],dy=y-f[1]
   const u=f[5]*dx+f[6]*dy,v=f[7]*dx+f[8]*dy
   if(u>=-1e-7&&v>=-1e-7&&u+v<=1.0000001)alto=Math.max(alto,f[2]+u*f[3]+v*f[4])
  }
  if(alto!==-Infinity)return alto
 }
}
