// Las posiciones, cotas y dos radios proceden de Arte/Villa/Vegetacion.
// El ramaje es una interpretación en volumen. No añade colisiones ni caminos.
import * as T from 'three'
import {ejemplares} from './silva.js'
import {texturaCorteza} from './corteza.js'
import {height,extendida} from './geo.js'
const {cos,sin,PI,min,max,sqrt,abs,floor}=Math
const TAU=2*PI,V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)
const azar=n=>()=>((n=n*16807%2147483647)/2147483647)
const clamp=(x,m=0,M=1)=>max(m,min(M,x))
export function atlas(){
 const lienzo=document.createElement('canvas'),d=lienzo.getContext('2d')
 const n=512
 lienzo.width=lienzo.height=2*n
 const r=azar(128323),t=()=>r()-.5
 function hoja(x,y,l,a,k,b){
    const c=clamp(k,.19,1)
    d.fillStyle='rgb('+floor(c*248)+','+floor(c*255)+','+floor(c*(237+b))+')'
    d.beginPath();d.ellipse(x,y,l,l*(.329+r()*.29),a,0,TAU);d.fill()
 }
 function mata(ramas,grupos,multiplica,tamano,tono){
    // Racimos de hojas con huecos interiores, sin fotografía ni iluminación solar.
    const rama=(x,y,X,Y,p)=>{
       d.lineWidth=p;d.lineCap='round';d.strokeStyle='#837969';d.beginPath()
       d.moveTo(x,y);d.quadraticCurveTo(.47*x+.53*X+t()*27,.56*y+.44*Y+t()*18,X,Y);d.stroke()
    }
    const bolson=[]
    for(let i=0;i<ramas;i++){
      const a=i*2.399963+t()*.371,l=(.408+.503*sqrt((i+.3)/ramas))*202
      const x=cos(a)*l,y=sin(a)*l
      rama(0,51,x,y,2.1+3.89*r())
      for(let j=0;j<grupos;j++){
        const u=(j+.432)/grupos
        const tx=x*(.555+.588*u)+t()*76,ty=y*(.538+.599*u)+t()*81
        if(tx*tx+ty*ty>216*216)continue
        rama(x*.735,y*.703+8,tx,ty,1.52+1.23*r())
        bolson.push([tx,ty,21+22*r(),.583+.363*r(),r()*13])
      }
    }
    bolson.sort((a,b)=>a[3]-b[3])
    for(const [x,y,ancho,luz,verde]of bolson){
       for(let j=0;j<multiplica;j++){
          const a=j*2.399963+2*r(),q=ancho*sqrt(r())
          const u=x+q*cos(a),v=y+q*sin(a)*.917
          if(u*u+v*v>239**2)continue
          hoja(u,v,tamano*(.42+.75*r()),a+1.83*t(),luz+.31*t()-.061*q/ancho+tono,verde)
       }
    }
 }
 for(let i=0;i<4;i++){
    d.save()
    d.translate((i%2+.5)*n,((i>>1)+.5)*n)
    if(i<2)mata(43,7,47,6.6,.096)
    else mata(14,6,26,10.3,.089)
    d.restore()
 }
 const tex=new T.CanvasTexture(lienzo)
 tex.anisotropy=2;tex.colorSpace=T.SRGBColorSpace
 return tex
}
function malla(){
 const pos=[],nrm=[],uv=[],rgb=[],idx=[]
 function vert(x,y,z,n,u,v,k){
    pos.push(x,y,z);uv.push(u,v);n.normalize();nrm.push(n.x,n.y,n.z);rgb.push(k,k,k)
 }
 function plano(p,a,alto,ancho,incl,cuadro,luz,curva=false){
   const b=V(cos(a),0,sin(a)),c=V(-sin(a)*sin(incl),cos(incl),cos(a)*sin(incl))
   const inicio=pos.length/3,contenido=cuadro%4
   const cara=b.clone().cross(c).normalize()
   const D=curva?2:1
   for(let j=0;j<=D;j++)for(let i=0;i<=D;i++){
     const x=i/D-.5,y=j/D-.5
     const e=p.clone().addScaledVector(b,x*ancho).addScaledVector(c,y*alto)
     if(curva)e.addScaledVector(cara,-.235*(x*x+y*y)*ancho)
     // Curvar los extremos sin convertirlos en tapas planas.
     const h=e.y<.142?.142*Math.exp(e.y/.142-1):e.y>.845?1-.155*Math.exp((.845-e.y)/.155):e.y
     const normal=V(e.x*.63,.181+(h-.425)*.859,e.z*.63)
     if(normal.dot(cara)<0)normal.negate()
     vert(e.x,h,e.z,normal,(contenido%2+i/D)*.5,((contenido>>1)+j/D)*.5,luz*(.729+.311*h))
     if(i&&j){
        const q=inicio+i+j*(D+1)
        idx.push(q-D-2,q-D-1,q,q-D-2,q,q-1)
     }
   }
 }
 function varilla(A,B,a,b,n=5){
    const eje=B.clone().sub(A).normalize(),derecha=eje.clone().cross(V(.9,0,.4)).normalize(),fuera=eje.clone().cross(derecha)
    const p=pos.length/3
    for(let j=0;j<=1;j++)for(let i=0;i<n;i++){
      const t=TAU*i/n
      const d=derecha.clone().multiplyScalar(cos(t)).addScaledVector(fuera,sin(t))
      const q=(j?B:A).clone().addScaledVector(d,j?b:a)
      vert(q.x,q.y,q.z,d,i/n,j,.86+.13*j)
      if(j){
        const u=p+i,v=p+(i+1)%n
        idx.push(u,v,v+n,u,v+n,u+n)
      }
    }
 }
 function fuste(nivel){
    // Malla continua de raíz a copa. Se comparte cada aro entre los tramos
    // de distinto calibre. El duplicado en la costura separa solo las UV.
    const n=[0,3,6,8,12][nivel],base=pos.length/3,detalle=nivel>=3
    const aros=detalle?[
      [0,-.163,0,.0002],[0,-.029,0,.068],[.002,.007,0,.056],
      [-.003,.048,.009,.045],[-.016,.158,.014,.038],
      [-.023,.238,.011,.036],[-.019,.289,.007,.039],
      [.009,.379,-.016,.034],[.027,.456,-.029,.026],[-.038,.763,.019,.009]
    ]:[[0,-.163,0,.0002],[0,.003,0,.05],[.027,.456,-.029,.026],[-.038,.763,.019,.007]]
    for(let j=0;j<aros.length;j++)for(let i=0;i<=n;i++){
      const [x,y,z,radio]=aros[j],t=(i%n)*TAU/n
      const angular=1+.069*cos(3*t+y*19)+.047*cos(5*t-y*2)
      const r=radio*angular
      const a=V(cos(t),0,-sin(t))
      const q=V(x+r*a.x,y,z+r*a.z)
      const saliente=detalle&&y<.149?.22:0
      a.y=.031+saliente*.5
      vert(q.x,q.y,q.z,a,i/n,3.713*y,.81+.127*sin(2*t+.82)+clamp(y,0,.215))
      if(j&&i){
        const h=base+(j-1)*(n+1)+i-1
        idx.push(h,h+1,h+n+2,h,h+n+2,h+n+1)
      }
    }
 }
 function cerrar(){
    const g=new T.BufferGeometry()
    for(const [k,v,n]of [['position',pos,3],['uv',uv,2],['normal',nrm,3],['color',rgb,3]])g.setAttribute(k,new T.Float32BufferAttribute(v,n))
    g.setIndex(idx);g.computeBoundingSphere()
    return g
 }
 return {plano,varilla,cerrar,fuste}
}
export function copa(nivel){
 const g=malla(),r=azar(129393),t=()=>r()-.5
 // La capa de zenit conserva una silueta horizontal para cada grupo.
 if(nivel<=1){
    if(nivel===1)for(let k=0;k<3;k++){
      const a=k*PI/3+.112
      g.plano(V(.042*cos(a),.475,.081*sin(a)),a,1.105,2.12,.426*t(),k%2,.977)
    }
    g.plano(V(0,.718,0),.44,2.074,2.072,PI/2-.157,0,1.047)
    if(!nivel)g.plano(V(.051,.504,.043),2.097,1.78,1.921,PI/2+.116,1,.965)
 }else{
    // Núcleo de racimos con centros distribuidos en espiral sobre el alzado.
    const semidenso=nivel===2,n=semidenso?9:17
    for(let k=0;k<n;k++){
      const u=(k+.5)/n,a=k*2.399963
      const d=.598*sqrt(max(.0,1-(2*u-1)**2))*(.79+.356*r())
      const p=V(cos(a)*d,.179+.658*u,sin(a)*d)
      const w=semidenso?1.31:1.04,h=semidenso?.664:.489
      g.plano(p,a+1.56,h,w,t()*.874,k%2,.916+.119*r(),!semidenso)
      g.plano(p,a+.57,w,w*.931,PI*.5+t()*.947,(k+1)%2,.867+.262*r(),!semidenso)
    }
    if(!semidenso){
      const n=nivel===3?35:119
      for(let k=0;k<n;k++){
        const u=(k+.43)/n,a=k*2.399963+1.41*t()
        const d=(.617+.236*r())*sqrt(1-.84*(2*u-1)**2)
        const p=V(cos(a)*d,.079+.841*u,sin(a)*d)
        const w=(.293+.217*r())*(nivel===3?1.465:1)
        g.plano(p,a+1.625+.623*t(),w*.465,w,t()*1.081,2+k%2,.971+.182*r())
        g.plano(p,a+.519,w,w*.748,PI*.46+t(),3-k%2,1.021+.147*r())
      }
    }
 }
 return g.cerrar()
}
export function tronco(nivel){
 const g=malla(),r=azar(109315),t=()=>r()-.5
 // El eje y las ramas se expresan como fracción de la altura desde la base.
 const b=V(-.023,.238,.011),c=V(.027,.456,-.029),d=V(-.038,.763,.019)
 g.fuste(nivel)
 if(nivel>=3)for(let i=0;i<13;i++){
    const u=i/12,ang=i*2.399963
    const p=u<.56?b.clone().lerp(c,.652+.62*u):c.clone().lerp(d,(u-.56)*1.62)
    const q=V(.292*cos(ang),p.y+.121,.282*sin(ang))
    const z=V(.654*cos(ang+.307*t()),p.y+.198+.061*r(),.697*sin(ang+.194*t()))
    g.varilla(p,q.clone().lerp(p,-.066),.016,.009,5);g.varilla(q.clone().lerp(z,-.057),z,.009,.0023,4)
    if(nivel===4){
      g.varilla(q,V(q.x*1.413+.161*t(),q.y+.189+r()*.107,q.z*1.42+.176*t()),.009,.0021,4)
      g.varilla(z,V(z.x+.315*t(),z.y+.017+r()*.089,z.z+.382*t()),.0045,.0011,4)
    }
 }
 return g.cerrar()
}
export function plantacion(){
 const lista=ejemplares(),cantidad=lista.length
 const d=new T.Matrix4(),oscuro=new T.Color(),r=azar(4572050)
 const copasM=new Float32Array(16*cantidad),troncosM=new Float32Array(16*cantidad),tintes=new Float32Array(3*cantidad)
 const parcelas=new Map(),esferas=[]
 for(let i=0;i<cantidad;i++){
   const o=lista[i],p=height([o.x,o.y]),h=o.z-p,H=o.espesor??h*(1-o.base)
   const {a,b,bordes}=o,u=cos(o.giro),v=sin(o.giro)
   d.set(a*u,0,b*v,o.x,0,h,0,p,-a*v,0,b*u,-o.y,0,0,0,1)
   if(o.pie){
     // La copa sigue sobre las muestras. El apoyo puede estar desplazado
     // bajo las ramas. La base toma la rasante del nuevo punto.
     const [x,y]=o.pie
     const z=x===o.x&&y===o.y?p:height(o.pie)
     d.elements[12]=x;d.elements[13]=z;d.elements[14]=-y;d.elements[5]=o.z-z
     if(o.eje_inclinado){
        const [ancho,pendiente,largo]=o.eje_inclinado
        d.elements[0]*=ancho;d.elements[2]*=ancho
        d.elements[8]*=ancho;d.elements[10]*=ancho
        d.elements[5]*=largo
        d.elements[4]=(o.x-x)*pendiente;d.elements[6]=(y-o.y)*pendiente
     }
     d.toArray(troncosM,i*16)
     if(o.eje_inclinado)d.set(a*u,0,b*v,o.x,0,h,0,p,-a*v,0,b*u,-o.y,0,0,0,1)
     d.elements[12]=o.x;d.elements[14]=-o.y
   }
   d.elements[5]=H;d.elements[13]=o.z-H
   d.elements[1]=.215*H*(bordes[2]-bordes[0]);d.elements[9]=.215*H*(bordes[1]-bordes[3])
   d.toArray(copasM,i*16)
   const vigor=clamp((o.indice-.29)*2.89),lum=clamp(.758+(o.luz-54)*.0085,.71,1.31)
   const tono=clamp(.187+.329*vigor+.211*r()-.032*sin(o.y*.672)+.0151*h)
   oscuro.setRGB(.198-.118*tono,.221-.075*tono,.079-.032*tono).multiplyScalar(lum*(.867+.373*r()))
   const especial=o.tinte
   if(especial)oscuro.fromArray(especial).multiplyScalar(lum)
   oscuro.toArray(tintes,i*3)
   const k=floor(o.x/46)*100+floor(o.y/46)
   let caja=parcelas.get(k)
   if(!caja){
      caja={bounds:new T.Box3(),indices:[]}
      parcelas.set(k,caja)
   }
   caja.bounds.expandByPoint(V(o.x-1.42*a,p,-o.y-1.42*a))
   caja.bounds.expandByPoint(V(o.x+1.42*a,o.z+1.41,-o.y+1.42*a))
   caja.indices.push(i)
   const R=1.44*a
   esferas.push(new T.Sphere(V(o.x,p+h*.5,-o.y),sqrt(R*R+(h*.55)**2)+.174))
 }
 const conjuntos=[...parcelas.values()]
 for(const q of conjuntos)q.bola=q.bounds.getBoundingSphere(new T.Sphere())
 return {lista,cantidad,copasM,troncosM,tintes,conjuntos,esferas}
}
const apagado=()=>({})
export function arboleda(scene){
 if(!extendida||new URLSearchParams(location.search).has('sinBosque'))return apagado
 const group=new T.Group();group.name='Vegetación alta · 2025';scene.add(group)
 const hojas=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide,map:atlas(),alphaTest:.39})
 // Al pasar dentro de la copa se retiran solo las hojas pegadas a la
 // cámara. La sombra y el follaje observado desde fuera no se mueven.
 function proximidad(m,hoja){
    m.customProgramCacheKey=()=>hoja?'follaje':'madera'
    m.onBeforeCompile=obj=>{
      obj.fragmentShader=obj.fragmentShader.replace('#include <clipping_planes_fragment>',[
        '#include <clipping_planes_fragment>',
        'float ojo=length(vViewPosition);',
        'if(ojo<'+(hoja?'4.4':'3.46')+'){',
        'float velo=smoothstep('+(hoja?'2.36,4.4':'1.55,3.46')+',ojo);',
        'float grano=fract(52.982*.999*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));',
        'if(velo*velo <= grano)discard;}'
      ].join('\n'))
      if(hoja)obj.fragmentShader=obj.fragmentShader.replace('#include <opaque_fragment>',[
         'outgoingLight=outgoingLight*.941+diffuseColor.rgb*vec3(.152,.163,.126);',
         '#include <opaque_fragment>'
      ].join('\n'))
    }
 }
 proximidad(hojas,true)
 hojas.shadowSide=T.DoubleSide
 const corteza=new T.MeshLambertMaterial({vertexColors:true,color:0x937f69,map:texturaCorteza()})
 proximidad(corteza,false)
 const {lista,cantidad,copasM,troncosM,tintes,conjuntos,esferas}=plantacion()
 function lote(g,mat,n){
   const m=new T.InstancedMesh(g,mat,cantidad)
   m.count=0;m.frustumCulled=false
   m.instanceMatrix.setUsage(T.DynamicDrawUsage)
   m.castShadow=n>=2;m.receiveShadow=n>=2
   m.name=(mat===hojas?'Copas ':'Fustes ')+n
   if(mat===hojas){
     m.instanceColor=new T.InstancedBufferAttribute(new Float32Array(cantidad*3),3)
     m.instanceColor.setUsage(T.DynamicDrawUsage)
   }
   group.add(m);return m
 }
 const niveles=[0,1,2,3,4].map(n=>({hojas:lote(copa(n),hojas,n),troncos:n>0?lote(tronco(n),corteza,n):null}))
 function fin(m){
    if(!m)return
    m.visible=m.count>0
    if(!m.visible)return
    for(const p of [m.instanceMatrix,m.instanceColor])if(p){
        p.clearUpdateRanges();p.addUpdateRange(0,m.count*p.itemSize);p.needsUpdate=true
    }
 }
 let anterior=null
 const fr=new T.Frustum(),vp=new T.Matrix4()
 return function escena(activa,cam,rapida=false,cenital=0){
   group.visible=!!activa
   if(!activa||!cam){group.visible=false;return null}
   vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
   if(anterior&&anterior.matriz.equals(vp)&&anterior.rapida===rapida&&anterior.cenital===cenital)return anterior.info
   fr.setFromProjectionMatrix(vp)
   for(const g of niveles){g.hojas.count=0;if(g.troncos)g.troncos.count=0}
   const ojo=cam.position
   for(const q of conjuntos){
     const dist=cenital||q.bounds.distanceToPoint(ojo)
     if(!fr.intersectsSphere(q.bola)&&dist>67)continue
     for(const i of q.indices){
        const s=esferas[i]
        // Una tesela puede contener un barranco entero. Seleccionamos el
        // nivel por grupo y mantenemos los emisores próximos de sombra.
        const distancia=cenital||(dist>330?dist:max(0,s.distanceToPoint(ojo)))
        if(distancia>36&&!fr.intersectsSphere(s))continue
        const diam=rapida&&distancia>74?distancia+.51*(distancia-74):distancia
        const alto=cenital>570?0:diam>248?1:diam>74?2:diam>21?3:4
        const {hojas,troncos}=niveles[alto]
        const k=hojas.count++
        for(let l=0;l<16;l++)hojas.instanceMatrix.array[k*16+l]=copasM[i*16+l]
        for(let l=0;l<3;l++)hojas.instanceColor.array[k*3+l]=tintes[i*3+l]
        if(troncos&&lista[i].pie){
          const t=troncos.count++
          for(let l=0;l<16;l++)troncos.instanceMatrix.array[t*16+l]=troncosM[i*16+l]
        }
     }
   }
   const cantidad=[]
   for(const g of niveles){
     cantidad.push(g.hojas.count)
     fin(g.hojas);fin(g.troncos)
   }
   const info={grupos:cantidad.reduce((a,b)=>a+b,0),niveles:cantidad}
   anterior={matriz:vp.clone(),rapida,cenital,info}
   return info
 }
}
