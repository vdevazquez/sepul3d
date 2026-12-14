import {piezas,montar,liberar} from './mallas.mjs'
import {writeFileSync} from 'node:fs'
const r=x=>+x.toFixed(9)
const salida={}
for(const t of piezas){
 const g=montar(t,1,false),p=g.attributes.position
 const mapa=new Map()
 for(let i=0;i<p.count;i++){
  const k=p.getX(i)+','+-p.getZ(i)
  if(!mapa.has(k))mapa.set(k,[])
  mapa.get(k).push(p.getY(i))
 }
 const dobles=Array.from(mapa).filter(([k,y])=>y.length>1).map(([k,l])=>({xy:k,z:l,d:r(Math.max(...l)-Math.min(...l))}))
 if(dobles.length)console.log(t.id,dobles.length,Math.max(...dobles.map(v=>v.d)),JSON.stringify(dobles[0]))
 salida[t.id]={coincidentes:dobles}
 liberar(g)
}
if(process.argv.includes('--guardar'))writeFileSync(new URL('Nodos.json',import.meta.url),JSON.stringify(salida,null,1)+'\n')
