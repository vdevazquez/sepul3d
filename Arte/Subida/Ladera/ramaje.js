// Ensayo independiente con ramaje interpretativo, sin colisión. Los brotes se apoyan en datos de la pasada 7531.
import datos from './Ramaje.json' with {type:'json'}
const {sin,cos,min,max,sqrt}=Math
const limitar=(v,a,b)=>Math.max(a,Math.min(v,b))
function nivel(T,hoja,hojas,tam,cantidad){
 const centro=new T.Vector3(-50.33,107.40,-35.19)
 const grupo=new T.Group()
 grupo.position.copy(centro)
 const clase=[0x597142,0x607846,0x6b753b,0x628242,0x506d37,0x597c3c,0x63803d].map(c=>new T.Color(c))
 const dorado=new T.Color(0xab7637)
 const puntos=hoja.attributes.position
 const partes=[[],[]]
 const m=new T.Matrix4(),v=new T.Vector3(),g=new T.Quaternion(),esc=new T.Vector3(),pos=new T.Vector3()
 const semilla=init=>()=>{init=init*16807%2147483647;return init/2147483647}
 for(const [j,[x,y,z,radio,bajoObservado,alto,sector,num]]of datos.copas.entries()){
   if(datos.sin_enlace.includes(j))continue
   const azar=semilla(7621+191*j)
   const [libre,bajo]=datos.resguardo[j]
   const factor=[1.10,.99,.99,.85,1.01,1.02,1.][sector]
   const n=Math.max(2,Math.round(cantidad*(4.75+min(4,num)*1.5)*(sector===0?1.05:1)))
   for(let i=0;i<n;i++){
     const a=6.28318530718*azar(),r=min(radio*.765,libre*.56)*sqrt(azar())
     pos.set(x+r*cos(a),z,-y+r*sin(a))
     const largo=tam*factor*(.363+.334*azar())
     esc.set(largo*(.82+.37*azar()),largo,largo*.94)
     g.setFromEuler(new T.Euler((azar()-.5)*2.65,a+.47,(azar()-.5)*2.6,'YXZ'))
     m.makeRotationFromQuaternion(g).scale(esc)
     let sup=0,inf=0,rad=0
     for(let k=0;k<puntos.count;k++){
       v.fromBufferAttribute(puntos,k).applyMatrix4(m)
       sup=max(sup,v.y);inf=max(inf,-v.y);rad=max(rad,Math.hypot(v.x,v.z))
     }
     // Ninguna punta puede superar la cota más alta observada en la celda.
     const f=min(1,(alto-bajo-.001)/(sup+inf),(libre-r)/rad)
     if(f<1){m.scale(new T.Vector3(f,f,f));sup*=f;inf*=f}
     pos.y=i===0?alto-sup:limitar(alto-.25+radio*(azar()-.5)*1.30,bajo+inf,alto-sup)
     m.setPosition(pos.sub(centro))
     const c=clase[sector].clone(),d=azar()
     c.lerp(dorado,d>(sector===4?.95:.775)?.18+.51*azar():.061*azar())
     c.multiplyScalar((.73+.67*azar())*(.91+.2*(z-bajo)))
     partes[(j+i)%3?1:0].push([m.clone(),c])
   }
 }
 for(const [j,piezas]of partes.entries()){
   const malla=new T.InstancedMesh(hoja,hojas,piezas.length)
   for(const [i,[q,color]]of piezas.entries()){
     malla.setMatrixAt(i,q)
     malla.setColorAt(i,color)
   }
   malla.name=j?'Ladera · Ramillas de relleno':'Ladera · Ramillas de sombra'
   malla.userData.banda=j
   malla.castShadow=!j
   malla.receiveShadow=true
   malla.computeBoundingSphere()
   grupo.add(malla)
 }
 return grupo
}
export function copasLadera(T,padre,hoja,hojas,Pieza,corteza){
 const raiz=new T.Group(),lod=new T.LOD(),q=new T.Vector3(-50.33,107.40,-35.19)
 raiz.name='Ladera · siete sectores de copa'
 const rama=new Pieza()
 for(const [x,y,z,u,v,h,r,s]of datos.ramas){
   const a=new T.Vector3(x,z,-y).sub(q),b=new T.Vector3(u,h,-v).sub(q)
   rama.varilla(a,b,r,s,0x57442d,r>.044?6:4)
 }
 const madera=new T.Mesh(rama.geo(),corteza)
 madera.castShadow=madera.receiveShadow=true
 madera.name='Ladera · Enlaces de lectura'
 madera.position.copy(q)
 raiz.add(madera,lod)
 lod.position.copy(q)
 for(const [distancia,escala,fraccion]of [[0,1,1],[26,1.37,.5],[53,1.69,.294]]){
   const pieza=nivel(T,hoja,hojas,escala,fraccion)
   pieza.position.sub(q);lod.addLevel(pieza,distancia,.11)
 }
 raiz.userData.revision=true
 padre.add(raiz)
 return raiz
}
