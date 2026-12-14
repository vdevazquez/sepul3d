// Estudio aislado, sin troncos ni colisión. Los brotes se apoyan en datos de la pasada 7531.
import datos from './Ramaje.json' with {type:'json'}
const {sin,cos,min,max,sqrt}=Math
const limitar=(v,a,b)=>Math.max(a,Math.min(v,b))
function nivel(T,hoja,hojas,tam,cantidad){
 const centro=new T.Vector3(-25.61,101.39,-25.78)
 const grupo=new T.Group()
 grupo.position.copy(centro)
 const clase=[0x4a653b,0x557043,0x607244,0x637b4b,0x405e35].map(c=>new T.Color(c))
 const dorado=new T.Color(0xab7637)
 const puntos=hoja.attributes.position
 const partes=[[],[]]
 const m=new T.Matrix4(),v=new T.Vector3(),g=new T.Quaternion(),esc=new T.Vector3(),pos=new T.Vector3()
 const semilla=init=>()=>{init=init*16807%2147483647;return init/2147483647}
 for(const [j,[x,y,z,radio,bajo,alto,sector,num]]of datos.copas.entries()){
   const azar=semilla(14539+191*j)
   const n=Math.max(2,Math.round(cantidad*(8+min(4,num)*3)))
   for(let i=0;i<n;i++){
     const a=6.28318530718*azar(),r=radio*sqrt(azar())*.9
     pos.set(x+r*cos(a),z,-y+r*sin(a))
     const largo=tam*(.51+.357*azar())
     esc.set(largo*(.82+.37*azar()),largo,largo*.94)
     g.setFromEuler(new T.Euler((azar()-.5)*2.65,a+.47,(azar()-.5)*2.6,'YXZ'))
     m.makeRotationFromQuaternion(g).scale(esc)
     let sup=0,inf=0,occ=0
     for(let k=0;k<puntos.count;k++){
       v.fromBufferAttribute(puntos,k).applyMatrix4(m)
       sup=max(sup,v.y);inf=max(inf,-v.y);occ=max(occ,-v.x)
     }
     // Ninguna punta puede superar la cota más alta observada en la celda.
     const f=min(1,(alto-bajo-.001)/(sup+inf))
     if(f<1){m.scale(new T.Vector3(f,f,f));sup*=f;inf*=f;occ*=f}
     pos.y=i===0?alto-sup:limitar(z-.25+radio*(azar()-.5)*1.5,bajo+inf,alto-sup)
     pos.x=max(pos.x,-35.23+occ)
     m.setPosition(pos.sub(centro))
     const c=clase[sector].clone(),d=azar()
     c.lerp(dorado,d>(sector===4?.97:.865)?.18+.51*azar():.061*azar())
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
   malla.name=j?'Ramillas de relleno':'Ramillas de sombra'
   malla.userData.banda=j
   malla.castShadow=!j
   malla.receiveShadow=true
   malla.computeBoundingSphere()
   grupo.add(malla)
 }
 return grupo
}
export function copasCierre(T,padre,hoja,hojas){
 const lod=new T.LOD(),q=new T.Vector3(-25.61,101.39,-25.78)
 lod.name='Estudio · vegetación del cierre'
 lod.position.copy(q)
 for(const [distancia,escala,fraccion]of [[0,1,1],[26,1.31,.45],[53,1.49,.18]]){
   const pieza=nivel(T,hoja,hojas,escala,fraccion)
   pieza.position.sub(q);lod.addLevel(pieza,distancia,.11)
 }
 padre.add(lod)
 return lod
}
