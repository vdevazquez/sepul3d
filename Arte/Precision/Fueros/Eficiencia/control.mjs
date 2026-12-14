/** Pruebas de malla y de interpolación. Los polígonos artificiales de laboratorio se mantienen en memoria. */
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {piezas,montar,liberar} from './mallas.mjs'
import {bordes} from './borde.mjs'
const u=n=>new URL(n,import.meta.url),leer=k=>JSON.parse(readFileSync(u(k)))
const sha=k=>createHash('sha256').update(readFileSync(u(k))).digest('hex')
const lista=leer('Bordes.json'),muestras=leer('Muestras.json'),normales=leer('Normales.json')
const informe={estado:'Comprobación del tramado de firme',verificados:0,superficie:0,muestras:0,max_z:0,max_dif_z:0,
  max_perimetro:0,normales_interiores:0,estres:[],sha:{}}
for(let j=0;j<piezas.length;j++){
 const p=piezas[j],dato=lista[j],con=muestras[j],normal=normales[j]
 const g=montar(p,1,false),b=bordes(g,p)
 assert.equal(p.id,dato.id)
 assert.equal(p.id,normal.id)
 assert.equal(p.id,con.id)
 assert.deepEqual(JSON.parse(JSON.stringify(b)),dato.nuevo)
 assert(Math.abs(b.excesoArea)<1e-6&&Math.abs(b.excesoPerimetro)<1e-4)
 assert(!(b.vertical||b.degenerados||b.invertidos||b.multiples))
 assert(con.comun===con.previo.cuadricula&&con.comun===con.ensayo.cuadricula)
 assert(!con.ensayo.solapes&&!con.ensayo.zero)
 assert(con.ensayo.maxZ<.00001&&con.diferencias.z.max<.00001)
 if(p.borde_difuso)assert(con.funcion.ensayo.p95<con.funcion.previo.p95)
 if(p.id==='J01')assert(con.diferencias.z.max===0&&con.diferencias.angulo_grados.max<.00001)
 if(!p.borde_difuso&&p.id!=='J01'&&normal.ensayo){
  assert(normal.ensayo.max<.00001)
  informe.normales_interiores+=normal.ensayo.n
 }
 informe.max_dif_z=Math.max(informe.max_dif_z,con.diferencias.z.max)
 informe.max_z=Math.max(informe.max_z,con.ensayo.maxZ)
 informe.max_perimetro=Math.max(informe.max_perimetro,Math.abs(b.excesoPerimetro))
 informe.verificados++
 informe.superficie+=b.area
 informe.muestras+=con.comun
 liberar(g)
}
const figuras={
 caja:[[0,0],[1,0],[1,1],[0,1]],
 concava:[[0,0],[.48,0],[.48,.85],[.36,.85],[.36,.12],[.15,.12],[.15,.85],[0,.85]],
 discontinua:[[.01,.04],[.08,.04],[.08,.4],[.18,.4],[.18,.04],[.26,.04],[.26,.4],[.44,.4],[.44,.46],[.01,.46]],
 aguja:[[0,0],[2,0],[1,.02]],
 cruz:[[.3,0],[.7,0],[.7,.3],[1,.3],[1,.7],[.7,.7],[.7,1],[.3,1],[.3,.7],[0,.7],[0,.3],[.3,.3]],
 escalera:[[0,0],[.5,0],[.5,.5],[1,.5],[1,1],[1.5,1],[1.5,1.5],[0,1.5]]
}
for(const [nombre,pts]of Object.entries(figuras)){
 const p={id:'prueba',tipo:'losa_clara',azimut:0}
 for(const signo of [1,-1]){
  p.puntos=(signo===1?pts:pts.slice().reverse()).map(([x,y])=>[110+x,-95+y])
  const g=montar(p,1,false),d=bordes(g,{puntos:pts.map(([x,y])=>[110+x,-95+y])})
  informe.estres.push({nombre,signo,caras:d.caras,area:d.area,alternativos:d.alternativos,excesoArea:d.excesoArea,excesoPerimetro:d.excesoPerimetro})
  assert(Math.abs(d.excesoArea)<1e-6&&Math.abs(d.excesoPerimetro)<.0001,[nombre,signo,JSON.stringify(d)].join(' '))
  liberar(g)
 }
}
for(const p of ['tramado.js','Referencia.js.txt','control.mjs','mallas.mjs','borde.mjs','medir.mjs','normales.mjs','tiempos.mjs','Bordes.json','Muestras.json','Normales.json','Tiempos.json'])informe.sha[p]=sha(p)
console.log(informe.verificados,'paños',informe.muestras,'posiciones',informe.estres.length,'polígonos de ensayo')
if(process.argv.includes('--guardar'))writeFileSync(u('Control.json'),JSON.stringify(informe,null,1)+'\n')
