import alzados from '../Arte/Villa/Exterior/Alzados.json' with {type:'json'}
const reemplazadas=new Set(alzados.flatMap(q=>q.anteriores))
import nuevasBases from '../Arte/Villa/Exterior/Bases.json' with {type:'json'}
import {ampliacion,uvTeja} from './region.js'
import {paisajeExterior} from './terrazas.js'
import {asignar,cubrir} from './bajoCubierta.js'
import {guardarCotas} from './paramentos.js'
import {mojado,matiz,density} from './humedad.js'
import {bordeCells} from './borde.js'
import {talud} from './talud.js'
import {firmes} from './firme.js'
import {piezas,cargar,sustitutos} from './modelos.js'
import * as T from 'three'
import apoyosVuelo from '../Arte/Geometria/apoyos_2025.json' with {type:'json'}
import esquinaAzogue from '../Arte/Precision/PieAzogue/Apoyo0583.json' with {type:'json'}
import solar from '../Arte/Trigo/Solar/abierto.json' with {type:'json'}
const apoyos={...apoyosVuelo,...esquinaAzogue,...(extendida?nuevasBases:{})}
import {extendida,usarNube,height,parts,heights,equipamiento,portico,dem,gate,feet,dist,lerp,clamp,main,ejePaso,hill,access} from './geo.js'
import orto from '../Arte/Referencias/IGN/PNOA_2023_07_25cm.jpg'

export const world=(p,h=0)=>new T.Vector3(p[0],height(p)+h,-p[1])
export const photo=new T.TextureLoader().load(orto)
photo.colorSpace=T.SRGBColorSpace
export function noise(size=256){
 let seed=18379
 function rand(){seed=seed*16807%2147483647;return seed/2147483647}
 const a=new Uint8Array(size*size*4)
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){
  const i=4*(y*size+x),b=157+rand()*74+(rand()-.5)*18
  a[i]=a[i+1]=a[i+2]=b;a[i+3]=255
 }
 const tx=new T.DataTexture(a,size,size)
 tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.magFilter=T.LinearFilter;tx.generateMipmaps=true;tx.minFilter=T.LinearMipMapLinearFilter;tx.needsUpdate=true
 return tx
}
function contactMap(){
 // AO de referencia en las inmediaciones de las huellas. Sin dibujar pavimentos o bordillos.
 const n=1536,canvas=document.createElement('canvas'),tmp=document.createElement('canvas')
 canvas.width=canvas.height=tmp.width=tmp.height=n
 const ctx=canvas.getContext('2d'),src=tmp.getContext('2d'),k=n/305
 src.fillStyle='#000'
 for(const [id,[,loops]] of parts.entries()){
  if(id===591)continue
  src.beginPath()
  for(const loop of loops){
    for(let i=0;i<loop.length;i++)src[i?'lineTo':'moveTo'](loop[i][0]*k+n/2,n/2-loop[i][1]*k)
    src.closePath()
  }
  src.fill('evenodd')
 }
 const imprimir=dest=>{
  dest.fillStyle='white';dest.fillRect(0,0,n,n)
  for(const [r,a] of [[15,.58],[4,.49],[1,.59]]){
   dest.filter='blur('+r+'px)';dest.globalAlpha=a;dest.drawImage(tmp,0,0)
  }
 }
 imprimir(ctx)
 const lab=document.createElement('canvas')
 lab.width=lab.height=n
 const city=lab.getContext('2d')
 // Se descuenta de la penumbra solo el interior de 0543 sin cubierta en
 // el vuelo de septiembre. No se modifica la rasante ni se abre el paso.
 src.save()
 src.globalCompositeOperation='destination-out'
 src.beginPath()
 for(const [x,y] of solar.local_xy)src.lineTo(x*k+n/2,n/2-y*k)
 src.closePath();src.fill();src.restore()
 imprimir(city)
 const sombras=(trazos,muestras)=>{
  src.clearRect(0,0,n,n)
  for(const pol of trazos){
   src.beginPath()
   for(const [x,y] of pol)src.lineTo(x*k+n/2,n/2-y*k)
   src.closePath();src.fill()
  }
  for(const [r,a] of muestras){
   city.filter='blur('+r+'px)';city.globalAlpha=a;city.drawImage(tmp,0,0)
  }
 }
 // El pórtico deja libre la calle. Las dos pilas y su bóveda atenúan la luz indirecta.
 sombras([portico],[[6,.54],[2,.45]])
 sombras(feet,[[9,.6],[3,.65],[1,.59]])
 sombras(equipamiento,[[2.9,.51],[.72,.69]])
 const tx=new T.CanvasTexture(canvas);tx.channel=2
 const cambio=activo=>{
    const fondo=activo?lab:canvas
    if(tx.image!==fondo){tx.image=fondo;tx.needsUpdate=true}
 }
 return {tx,cambio}
}
function relief(scene,texture,ao){
 // Término central con subdivisión bilineal. La malla exterior comparte todos los bordes de celda MDT.
 const sizes=[[0,299,0,119],[0,299,180,299],[0,119,119,180],[180,299,119,180],[119,180,119,180]]
 const surfaces=[],respaldo={}
 const exterior=extendida?paisajeExterior(scene,texture):null
 let cubiertas=()=>{}
 for(const [x0,x1,y0,y1] of sizes){
  const center=x0===119&&y0===119,sub=center?10:1,w=(x1-x0)*sub,h=(y1-y0)*sub
  if(extendida&&!center)continue
  let geo=new T.PlaneGeometry(5*(x1-x0),5*(y1-y0),w,h)
  geo.setAttribute("uv2",geo.attributes.uv.clone())
  const pos=geo.attributes.position,uv=geo.attributes.uv,uv1=uv.clone(),colors=[]
  for(let i=0;i<pos.count;i++){
   const x=x0*5-747.5+(i%(w+1))*5/sub,y=747.5-y0*5-Math.floor(i/(w+1))*5/sub,z=height([x,y])
   pos.setXYZ(i,x,z,-y);uv.setXY(i,x/1.82,y/1.82);uv1.setXY(i,x/450+.5,y/450+.5)
   const f=.91+.047*Math.sin(x*1.72+Math.cos(y*.68))+.026*Math.cos(y*2.7+x)
   colors.push(f,f,f)
  }
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.setAttribute('uv1',uv1);geo.computeVertexNormals()
  const mat=new T.MeshStandardMaterial({color:center?0x969493:0x8c9275,roughness:.61,metalness:.054,aoMap:center?ao:null,vertexColors:true,map:texture})
  if(center){guardarCotas(pos);mojado(mat)}
  // Fragmentar por celdas reduce los triángulos fuera del campo de visión.
  const tile=center?26:24
  for(let row=0;row<h;row+=tile)for(let col=0;col<w;col+=tile){
    const chunk=new T.BufferGeometry(),indices=[],box=new T.Box3()
    for(const k in geo.attributes)chunk.setAttribute(k,geo.attributes[k])
    for(let i=row;i<Math.min(row+tile,h);i++)for(let j=col;j<Math.min(col+tile,w);j++){
      if(center&&bordeCells.has(i*1000+j))continue
      const a=i*(w+1)+j,b=a+w+1
      if(center&&usarNube)asignar(indices,respaldo,i,j,a,b)
      else indices.push(a,b,a+1,b,b+1,a+1)
      box.expandByPoint(new T.Vector3().fromBufferAttribute(pos,a))
    }
    // Incluye el último vértice de cada triángulo. Evita recortar por la arista del borde del cuadro.
    if(!indices.length)continue
    const bottom=Math.min(row+tile,h),right=Math.min(col+tile,w),v=new T.Vector3()
    for(let i=row;i<=bottom;i++)box.expandByPoint(v.fromBufferAttribute(pos,i*(w+1)+right))
    for(let j=col;j<=right;j++)box.expandByPoint(v.fromBufferAttribute(pos,bottom*(w+1)+j))
    if(center&&indices.length===6*(right-col)*(bottom-row))
       chunk.userData.baldosa=[col,row,right-col,bottom-row]
    chunk.boundingBox=box
    chunk.boundingSphere=box.getBoundingSphere(new T.Sphere());chunk.setIndex(indices)
    const m=new T.Mesh(chunk,mat)
    m.receiveShadow=true;m.castShadow=false;m.userData.fija='suelo';scene.add(m)
    if(center)surfaces.push([m,mat])
  }
  if(center&&usarNube)cubiertas=cubrir(scene,geo,respaldo,mat,surfaces)
 }
 talud(scene,texture,ao,surfaces)
 photo.channel=1
 const orthoMat=new T.MeshBasicMaterial({map:photo})
 return (enabled,modelos,cam,movil,vertical)=>{exterior?.(cam,movil,vertical);cubiertas(modelos);for(let [m,mat] of surfaces)m.material=enabled?orthoMat:mat}
}
function extrusion(scene,tex){
 const models=cargar(scene),group={},original={}
 const below=[],std=[],solid=[],test=[],bounds=[],edge=[],flat=[]
 const cambios=[],nuevos=new Map()
 function triangle(dst,a,b,c,shade,roof=false,plano=null){
  const dx=b[0]-a[0],dy=b[1]-a[1]
  const east=Math.abs(dx)>Math.abs(dy)
  for(const [x,y,z] of [a,b,c]){
    const f=roof?.91:.52+.48*clamp((z-height([x,y])+.7)/3,0,1)
    dst.push(x,z,-y,(east||roof?x:y)/2,(roof?y:z)/2,shade.r*f,shade.g*f,shade.b*f,...(plano?uvTeja([x,y],plano):[0,0,0]))
  }
 }
 for(const [id,[,rings]] of parts.entries()){
  const [lo,hi]=heights[id],color=new T.Color([0xd6cabb,0xe1d6c6,0xcac1b6,0xded1bb,0xd8cebc][(id*31)%5])
  // Solo se retiran los ajustes cuya sustitución de Blender ha quedado registrada.
  const ajuste=extendida&&!reemplazadas.has(id)&&ampliacion.get(id)
  if(reemplazadas.has(id)&&!piezas[id])throw Error('Falta el alzado de '+id)
  if(ajuste&&piezas[id])throw Error('Dos cubiertas para '+id)
  const dst=id===591?solid:piezas[id]?(group[id]=[]):ajuste?cambios:std
  if(ajuste){
    const {v,t,l,suelo,color:tono}=ajuste
    const clave=Math.floor(v[0][0]/90)*100+Math.floor(v[0][1]/90)
    if(!nuevos.has(clave))nuevos.set(clave,[])
    const s=nuevos.get(clave)
    const rgb=new T.Color().setRGB(...tono.map(a=>clamp((a/255)**2.2,.085,.73)))
    for(let j=0;j<t.length;j++){
     const [a,b,c]=t[j]
     const plano=ajuste.planos?.[ajuste.faldones[j]]
     triangle(s,v[a],v[b],v[c],rgb,true,plano)
    }
    for(const [a,b,c] of ajuste.muros??[])triangle(s,v[a],v[b],v[c],color)
    for(const [i,j] of l){
     const a=v[i],b=v[j],c=[a[0],a[1],suelo],d=[b[0],b[1],suelo]
     triangle(s,c,d,b,color);triangle(s,c,b,a,color)
    }
  }
  const loops=rings.map((ring,index)=>{
   const v=ring.filter((a,j)=>dist(a,ring[(j+1)%ring.length])>.0001).map(a=>new T.Vector2(...a))
   if(T.ShapeUtils.isClockWise(v)===(index===0))v.reverse()
   for(let j=0;j<v.length;j++){
    const a=v[j].toArray(),b=v[(j+1)%v.length].toArray()
    triangle(dst,[...a,lo],[...b,lo],[...b,hi],color)
    triangle(dst,[...b,hi],[...a,hi],[...a,lo],color)
    if(usarNube&&id in apoyos&&!piezas[id]&&!ajuste){
      const bottom=apoyos[id]
      triangle(below,[...a,bottom],[...b,bottom],[...b,lo],color)
      triangle(below,[...b,lo],[...a,lo],[...a,bottom],color)
    }
    if(!piezas[id]&&!ajuste){
      edge.push(a[0],hi,-a[1],b[0],hi,-b[1],a[0],lo,-a[1],a[0],hi,-a[1])
      bounds.push(a[0],height(a)+.11,-a[1],b[0],height(b)+.11,-b[1])
    }
   }
   return v
  })
  const tri=T.ShapeUtils.triangulateShape(loops[0],loops.slice(1)),v=loops.flat()
  for(let [a,b,c] of tri)triangle(dst,...[a,b,c].map(i=>[v[i].x,v[i].y,hi]),color,true)
 }
 for(const t of gate)triangle(test,...t,new T.Color(0xd0ab7c))
 const mat=new T.MeshStandardMaterial({map:tex,vertexColors:true,side:T.FrontSide,roughness:.98})
 function assemble(data){
   const g=new T.BufferGeometry(),buf=new T.InterleavedBuffer(new Float32Array(data),11)
   for(const [k,n,i] of [['position',3,0],['uv',2,3],['color',3,5],['tejaUV',3,8]])g.setAttribute(k,new T.InterleavedBufferAttribute(buf,n,i))
   g.computeVertexNormals()
   const m=new T.Mesh(g,mat);m.userData.fija='pared';m.userData.masa=true;m.receiveShadow=true;m.castShadow=true;scene.add(m);return m
 }
 for(let [id,data] of Object.entries(group))original[id]=assemble(data)
 const antiguo=cambios.length?assemble(cambios):null
 const alternos=[...nuevos.entries()].map(([key,data])=>{
   const m=assemble(data);m.name='Villa_2025_'+key;m.userData.levantamiento=true;return m
 })
 const skirt=below.length?assemble(below):null,blocks=assemble(std),gateA=assemble(solid),gateB=assemble(test)
 function lines(raw,color,opacity){
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(raw,3))
  const m=new T.LineSegments(g,new T.LineBasicMaterial({color,transparent:true,opacity}))
  scene.add(m);return m
 }
 const seams=lines(edge,0x423e38,.29),contact=lines(bounds,0xff7445,.99)
 const guides=[]
 for(const [line,color] of [[ejePaso,0xf79932],[main,0xfff9d1],[hill,0xd95634],[access,0x74e0db]]){
  const points=[]
  for(let k=0;k<line.length;k+=.2)points.push(world(line.at(k),.096))
  const guide=new T.Line(new T.BufferGeometry().setFromPoints(points),new T.LineBasicMaterial({color}))
  scene.add(guide);guides.push(guide)
 }
 return (lab,debug,traces)=>{
 if(antiguo)antiguo.visible=!lab
 for(const m of alternos)m.visible=lab
 if(skirt)skirt.visible=lab;for(const [id,o] of Object.entries(models)){o.visible=lab;if(original[id])original[id].visible=!lab}
 for(const [id,k] of Object.entries(sustitutos))original[id].visible=!lab||!models[k];gateA.visible=!lab;gateB.visible=lab&&!models[591];contact.visible=!!debug;for(const m of guides)m.visible=!!(debug||traces)&&(m!==guides[0]||lab);return models}
}
export function landscape(scene,renderer){
 // Espesor óptico a lo largo de la visual. Más aire húmedo en el fondo de la hoz
 // que junto a la torre de El Salvador. Condición atmosférica de la ficción.
 if(!T.ShaderChunk.fog_vertex.includes('cotaMedia')){
  T.ShaderChunk.fog_vertex=T.ShaderChunk.fog_vertex.replace('vFogDepth = - mvPosition.z;',`
   float cotaMedia=cameraPosition.y+.5*(mvPosition.xyz*mat3(viewMatrix)).y;
   vFogDepth=-mvPosition.z*(.6+.89*(1.-smoothstep(27.,105.,cotaMedia)));
  `)
 }
 const tex=noise(),{tx:ao,cambio}=contactMap(),ground=relief(scene,tex,ao),houses=extrusion(scene,tex),superficies=firmes(scene,ao)
 const sun=new T.DirectionalLight(0xffdfae,2.4),sky=new T.HemisphereLight(0xc0dcff,0xdac6a7,1.9)
 scene.add(sun,sun.target,sky);sun.castShadow=true
 Object.assign(sun.shadow.camera,{left:-29,right:29,top:29,bottom:-29,near:1,far:200})
 sun.shadow.camera.updateProjectionMatrix();sun.shadow.mapSize.set(1536,1536)
 sun.shadow.bias=-.00022;sun.shadow.normalBias=.027
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 const sphere=new T.Mesh(new T.SphereGeometry(640,28,12),new T.ShaderMaterial({
  uniforms:{velo:density,top:{value:new T.Color()},base:{value:new T.Color()},solar:{value:new T.Vector3()},light:{value:1}},
  side:T.BackSide,depthWrite:false,
  vertexShader:'varying vec3 dir; void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec3 dir;uniform vec3 top,base,solar;uniform float light; uniform sampler2D velo;
  void main(){vec3 v=normalize(dir);float l=max(dot(v,normalize(solar)),0.);
   vec3 tint=mix(base,top,pow(smoothstep(-.03,.72,v.y),.46));
   vec2 alto=v.xz/max(.16,v.y+.13);
   vec2 hebras=vec2(dot(alto,vec2(.86,.5)),dot(alto,vec2(-.5,.86)));
   vec3 cirro=texture2D(velo,hebras*vec2(.32,.147)).rgb;
   float filamento=texture2D(velo,hebras*vec2(2.4,.74)+.117*cirro.rg).b;
   float niebla=smoothstep(.453,.952,.68*cirro.r+.21*cirro.g+.29*filamento);
   float luz=clamp(.17+.37*cirro.b+.18*l,0.,1.);
   tint=mix(tint,base*(.87+.28*l),niebla*luz*smoothstep(-.01,.22,v.y));
   tint+=light*vec3(1.,.76,.49)*(.42*pow(l,14.)+.94*pow(l,165.)+2.55*smoothstep(.99994,.99998,l));
   gl_FragColor=vec4(tint,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
  }`
 }))
 scene.add(sphere);scene.fog=new T.FogExp2(0xe4e6e2,.00315)
 
 return (p,time,lab,debug,traces,orto,lightMode,cam=null,movil=false,vertical=0)=>{
  cambio(lab);ground(orto,houses(lab,debug,traces),cam||world(p,1.65),movil,vertical);superficies(lab&&!orto)
  // Hora solar aparente aproximada en intervalos de 15 s, otoño 15 de octubre. Este, cenit y sur.
  const phi=41.297*Math.PI/180,delta=-9.5*Math.PI/180,angle=(Math.round(time*4)/240-12)*Math.PI/12
  const sunDir=new T.Vector3(-Math.cos(delta)*Math.sin(angle),Math.sin(phi)*Math.sin(delta)+Math.cos(phi)*Math.cos(delta)*Math.cos(angle),Math.sin(phi)*Math.cos(delta)*Math.cos(angle)-Math.cos(phi)*Math.sin(delta))
  const k=clamp(sunDir.y*3.3,0,1),base=world(p)
  sun.target.position.set(Math.round(base.x),Math.round(base.y),Math.round(base.z))
  sun.position.copy(sun.target.position).addScaledVector(sunDir,110)
  sun.intensity=k*(2.26+sunDir.y*2.08);sun.color.set(0xffaa70).lerp(new T.Color(0xfff2d9),k*.92)
  sky.intensity=.4+k*1.33;sky.color.set(0x7797d5).lerp(new T.Color(0xc0dbff),k)
  sky.groundColor.set(0x746e8f).lerp(new T.Color(0xdbc0a0),k)
  const u=sphere.material.uniforms
  sphere.position.copy(base);u.solar.value.copy(sunDir);u.light.value=k
  u.top.value.set(0x152440).lerp(new T.Color(0x3569ab),k)
  u.base.value.set(0x34446a).lerp(new T.Color(0xedece4),k)
  matiz(u.base.value,k)
  scene.fog.color.copy(u.base.value);sun.castShadow=lightMode&&k>.02
 }
}
