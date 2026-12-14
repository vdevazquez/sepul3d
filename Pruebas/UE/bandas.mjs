// Contraste independiente del conversor. Se leen las posiciones empaquetadas
// como las leería UE y se vuelve a proyectar el eje original de la calle.
import { strict as assert } from 'node:assert'
import { readFileSync } from 'node:fs'
import { proyectorBanda } from '../../Arte/Precision/Fueros/banda.js'
import { mezclaEnBorde, periodo } from '../../PrototipoWeb/mezcla.js'
const tonos=['Precision/Fueros/LF02','Calzada/BA01','Calzada/BA02'].map(r=>JSON.parse(readFileSync(new URL('../../Arte/'+r+'.json',import.meta.url))))
const vistos=new Set()
const hiladas=JSON.parse(readFileSync(new URL('../../Arte/Calzada/Adoquin/Hiladas.json',import.meta.url)))
const carcel=JSON.parse(readFileSync(new URL('../../Arte/Referencias/Pavimentos/Texturas.json',import.meta.url)))
const barbacana=proyectorBanda(hiladas.eje)
let puntosBA=0,puntosT02=0,maxBA=0,maxT02=0
let interpolados=0,borde=0,plenos=0,desfase=0,difuso=0,pigmento=0
const cargar=ruta=>readFileSync(new URL('../../Content/Datos/'+ruta,import.meta.url))
const fuentes=JSON.parse(cargar('Ensayos.json')).fuentes
const firmes=JSON.parse(cargar('firmes.json'))
const lf=firmes.find(f=>f.id==='LF01')
assert.equal(lf.eje.length,98)
const curva=proyectorBanda(lf.eje)
const flujo=cargar('Ensayos.spl')
assert.equal(flujo.subarray(0,4).toString(),'VIS1')
let inicio=8,v=0,t=0,c=0,maximo=0,peorLF=0
const marcas=new Set()
for(const ficha of fuentes){
 for(const material of ficha.materiales){
  const parte=flujo.readUInt32LE(inicio),n=flujo.readUInt32LE(inicio+4),caras=flujo.readUInt32LE(inicio+8)
  const marca=flujo.readUInt8(inicio+15)
  const datos=inicio+24
  inicio=datos+36*n+12*caras
  if(marca===15){
    assert.equal(parte,2003)
    const panel=ficha.elementos[0]
    assert.equal(panel.id,'T02')
    assert.equal(panel.uv.material,'M_Losas_T02')
    const [u,v]=carcel.uv_blender_desde_abajo
    for(let i=0;i<n;++i){
      const k=datos+36*i
      const x=flujo.readFloatLE(k),y=flujo.readFloatLE(k+4)
      const du=u[0]*x+u[1]*y+u[2]-flujo.readFloatLE(k+24)
      const dv=1-(v[0]*x+v[1]*y+v[2])-flujo.readFloatLE(k+28)
      maxT02=Math.max(maxT02,1000*Math.hypot(carcel.ancho_m*du,carcel.fondo_m*dv))
      puntosT02++
    }
  }
  if(marca===13||marca===14||marca===18){
    assert.equal(parte,2003)
    const panel=ficha.elementos[0]
    const [du,dv]=panel.uv.origen_entero
    const lf02=tonos.find(t=>t.id===panel.id)
    vistos.add(panel.id)
    assert.equal(material,lf02.tipo)
    assert.equal(panel.uv.material,marca===18?'M_Adoquin_BA01':marca===14?'M_Calzada':'M_Tono_LF02')
    assert.equal(marca===18,panel.id==='BA01')
    if(marca===18){
      assert.deepEqual(panel.uv.asfalto.origen_entero,[16,-17])
      assert.equal(panel.uv.asfalto.periodo_m,periodo)
      assert.equal(panel.uv.periodo_m,hiladas.periodo)
    }
    assert.ok(!firmes.some(f=>f.id===panel.id))
    for(let i=0;i<n;++i){
      const k=datos+36*i
      const x=flujo.readFloatLE(k),y=flujo.readFloatLE(k+4)
      const u=flujo.readFloatLE(k+24),w=flujo.readFloatLE(k+28)
      if(marca===18){
        const [s,d]=barbacana(x,y),[a,b]=hiladas.origen_uv,p=hiladas.periodo
        maxBA=Math.max(maxBA,1000*Math.hypot(s+a-p*(u+du),-d+b-p*(1-w-dv)))
        puntosBA++
      }else desfase=Math.max(desfase,1000*Math.hypot(x-periodo*(u+du),y-periodo*(1-w-dv)))
      const g=flujo[k+32],a=flujo[k+35]
      assert.ok(g===flujo[k+33]&&g===flujo[k+34])
      const luz=.91+.047*Math.sin(x*1.72+Math.cos(y*.68))+.026*Math.cos(y*2.7+x)
      pigmento=Math.max(pigmento,Math.abs(luz-g/255))
      difuso=Math.max(difuso,Math.abs(mezclaEnBorde(x,y,lf02)-a/255))
      if(a===255)plenos++
      else if(!a)borde++
      else interpolados++
    }
  }
  if(marca<8||marca>11)continue
  assert.equal(parte,2003)
  const panel=ficha.elementos[0]
  const f=firmes.find(a=>a.id===panel.id)
  const p=f.tipo==='losa_clara'?3.25:1.86
  assert.equal(material,f.tipo)
  assert.equal(marca,panel.id==='LF01'?11:f.tipo==='losa_clara'?8:f.tipo==='adoquin_azogue'?9:10)
  const [du,dv]=panel.uv.origen_entero
  assert.ok(Number.isInteger(du)&&Number.isInteger(dv))
  const a=Math.sin(f.azimut*Math.PI/180),b=Math.cos(f.azimut*Math.PI/180)
  marcas.add(panel.id)
  for(let j=0;j<n;j++){
    const k=datos+36*j,r=i=>flujo.readFloatLE(k+i*4)
    const x=r(0),y=r(1)
    const [s,d]=marca===11?curva(x,y):[x*a+y*b,-x*b+y*a]
    const esperado=(s+(marca===11?lf.origen_uv[0]:0))/p
    const otro=(-d+(marca===11?lf.origen_uv[1]:0))/p
    const distancia=1000*p*Math.hypot(esperado-r(6)-du,1-otro-r(7)-dv)
    maximo=Math.max(maximo,distancia)
    if(marca===11){peorLF=Math.max(peorLF,distancia);c++}
    v++
  }
  t+=caras
 }
}
assert.equal(inicio,flujo.length)
assert.equal(marcas.size,firmes.length-5)
assert.ok(v+puntosT02>16000&&c>5000&&maximo<.02)
assert.ok(puntosT02>1200&&puntosBA>7500&&maxT02<.01&&maxBA<.01,[puntosT02,puntosBA,maxT02,maxBA])
console.log('144 OK  T02 ·',puntosT02,'vértices. BA01 ·',puntosBA,'en hiladas. Desvíos UV en mm',maxT02.toFixed(6),'y',maxBA.toFixed(6)+'.')
assert.ok(interpolados>100&&borde>100&&plenos>100&&desfase<.01&&difuso<.00198&&pigmento<.00198)
assert.equal(vistos.size,3)
console.log('105 OK  LF02, BA01 y BA02 ·',borde,'puntos de rasante,',interpolados,'de transición y',plenos,'de tono pleno. Desvío UV',desfase.toFixed(6),'mm y peso',difuso.toFixed(6)+'.')
console.log('100 OK  UV del pavimento ·',marcas.size,'paños,',t,'caras y',v,'vértices. Desvío máximo',maximo.toFixed(6),'mm. En los',c,'vértices de LF01,',peorLF.toFixed(6),'mm.')
