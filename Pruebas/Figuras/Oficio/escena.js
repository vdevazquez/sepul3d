// Banco de figuras. Iluminación solar y hemisférica de la calle sin la villa.
import * as T from 'three';
import * as A from 'figuras-control';
import * as B from '../../../PrototipoWeb/figuras.js';
const V=(...v)=>new T.Vector3(...v),r=new T.WebGLRenderer({antialias:true});
r.setSize(innerWidth,innerHeight);
document.body.appendChild(r.domElement);
const c=new T.PerspectiveCamera(42,innerWidth/innerHeight,.052,86);
const s=new T.Scene(),sol=new T.DirectionalLight(0xffeed1,2.4),cielo=new T.HemisphereLight(0xcbe1ff,0xe0c6a9,2.14);
s.background=new T.Color(0x9b9792);
const suelo=new T.Mesh(new T.PlaneGeometry(24,24).rotateX(-Math.PI/2),new T.MeshStandardMaterial({color:0x928e87}));
suelo.receiveShadow=true;
s.add(sol,sol.target,cielo,suelo);
Object.assign(sol.shadow.camera,{left:-2.7,right:2.7,bottom:-2.7,top:2.7,near:1,far:28});
sol.shadow.camera.updateProjectionMatrix();sol.shadow.mapSize.set(1024,1024);sol.shadow.bias=-.0002;sol.shadow.normalBias=.006;
r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
let actores=[];
const prueba=new T.Group();
const materialGLB=new T.MeshStandardMaterial({vertexColors:true,roughness:.91});
s.add(prueba);
const casos={
 rostro:{cam:[.21,1.594,-.549],mira:[0,1.535,-.056],fov:36,hora:0,elems:[['elvira']]},
 espalda:{cam:[.271,1.648,1.825],mira:[.012,1.102,0],fov:44,hora:0,elems:[['elvira',0,0,.048,.51,1.65,0,true]]},
 frontal:{cam:[-.36,1.51,-1.37],mira:[0,1.21,0],fov:47,hora:0,elems:[['elvira',0,0,0,.15]]},
 manos:{cam:[.68,1.49,-.827],mira:[.022,1.159,-.38],fov:43,hora:0,elems:[['elvira'],['saco1',0,-.418,0,0,0,0,false,.922]]},
 vecinos:{cam:[0,1.442,-1.638],mira:[0,1.195,0],fov:44,hora:0,elems:[['ines',.652,0,.31,.4],['martin',0,.055,.04,.65],['sancha',-.656,0,-.259,.88]]},
 plaza:{cam:[0,1.683,-1.91],mira:[0,1.25,0],fov:46,hora:9.85,elems:[['domingo',.75,.041,.33,.2],['yusuf',.055,0,.05,.1],['lope',-.745,.066,-.24,.23]]},
 subida:{cam:[.177,1.62,3.54],mira:[0,1.02,0],fov:54,hora:10.1,elems:[['elvira',0,0,.04,.222,1.15]]},
 mula:{cam:[.81,1.568,-1.903],mira:[0,1.44,-.961],fov:42,hora:0,elems:[['mula',0,0,0,.22,0,0,true]]},
 albarda:{cam:[.46,1.92,1.55],mira:[0,1.32,-.236],fov:41,hora:0,elems:[['mula',0,0,-.13,.91,1.35]]},
 lana:{cam:[.312,.912,-1.72],mira:[0,.59,-.116],fov:42,hora:0,elems:[['oveja1',-.386,0,-.66,.47],['oveja2',.383,-.112,.91,.52]]},
 camino:{cam:[1.638,1.39,-1.823],mira:[-.023,1.028,.137],fov:52,hora:13.6,elems:[['elvira',.51,.13,-.11,.26,1.55,0,true],['mula',-.496,.49,-.34,.47,1.35,2,true]]},
 reata:{cam:[-.172,1.667,3.47],mira:[-.097,1.345,.36],fov:41,hora:0,elems:[['elvira',.29,0,0,.26,1.55,0,true],['mula',-.468,1.823,-.2,.39,1.43]]}
};
window.lista=Object.keys(casos);
for(const [i,t] of [1.761,1.817,1.868,1.958,2.035].entries()){
 casos['ojo'+i]={...casos.rostro,elems:[['elvira',0,0,0,t]]};
}
function montar(clave,version) {
 const {elems,cam,mira,fov,hora}=casos[clave],mod=version==='A'?A:B;
 actores=[];prueba.clear();
 const t0=performance.now();
 for(const [id,x=0,z=0,a=0,t=0,v=0,n=0,ramal=false,y=0] of elems){
   const o=id==='mula'?mod.mula():id.startsWith('oveja')||id.startsWith('saco')?mod.objeto(id):mod.persona(id);
   if(version==='C')o.traverse(q=>{
     if(!q.isMesh)return;
     // Equivalente a exportar.mjs. Actores de la prueba, sin shader de oficio.
     q.material=materialGLB;
     const c=q.geometry.attributes.color.array;
     for(let j=0;j<c.length;j++)c[j]=Math.min(1,Math.max(0,c[j]));
   });
   actores.push(o);prueba.add(o);o.position.set(x,y,z);o.rotation.y=a;
   for(let i=1;i<=Math.ceil(t*60);i++)o.userData.animate(t*i/Math.ceil(60*t),v,n,ramal);
   if(!t)o.userData.animate(0,v,n,ramal);
 }
 if(clave==='manos'){
   actores[0].userData.porte({tiempo:2,suelo:()=>0,huellas:[[-.129,.109,0,0],[.122,-.012,0,0]],
    objetivos:[V(-.201,1.126,-.421),V(.201,1.126,-.421)],cerrar:1,flexion:.027,inclina:.182,vaiven:0,mirada:-.419});
 }
 const construir=performance.now()-t0;
 c.fov=fov;c.updateProjectionMatrix();c.position.fromArray(cam);c.lookAt(...mira);c.updateMatrixWorld(true);
 const phi=41.297*Math.PI/180,delta=-9.5*Math.PI/180,ang=(hora-12)*Math.PI/12;
 const dir=V(-Math.cos(delta)*Math.sin(ang),Math.sin(phi)*Math.sin(delta)+Math.cos(phi)*Math.cos(delta)*Math.cos(ang),Math.sin(phi)*Math.cos(delta)*Math.cos(ang)-Math.cos(phi)*Math.sin(delta));
 sol.target.position.set(0,1,0);sol.position.copy(sol.target.position).addScaledVector(dir,12);
 sol.intensity=hora?1.7+dir.y*1.65:0;sol.castShadow=!!hora;
 suelo.visible=cam[1]>1.6&&fov>45||clave==='camino';
 return construir;
}
window.caso=(clave,version,repetir=1)=>{
 const construccion=montar(clave,version);
 const gl=r.getContext(),px=new Uint8Array(4);
 const paso=()=>{r.render(s,c);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)};
 paso();
 const ms=[];
 for(let i=0;i<repetir;i++){
    const t=performance.now();paso();ms.push(+(performance.now()-t).toFixed(2));
 }
 const {triangles,calls}=r.info.render;
 const img=r.domElement.toDataURL('image/jpeg',.962);
 for(const o of actores)o.traverse(x=>x.geometry?.dispose());
 return {img,ms,triangles,calls,construccion_ms:+construccion.toFixed(2)};
};
// Diferencia entre el programa completo y el simple a igual distancia y pose.
// Se comparan los bytes de WebGL sin introducir pérdidas de compresión JPEG.
window.umbral=(id,d,hora,rumbo)=>{
 const carga=id==='mula'?2:0;
 casos.umbral={cam:[0,1.32,-d],mira:[0,id.startsWith('oveja')?.55:id.startsWith('saco')?.29:.99,0],
   fov:47,hora,elems:[[id,0,0,rumbo,.331,1.11,carga,false]]};
 montar('umbral','B');
 const N=innerWidth*innerHeight,gl=r.getContext();
 const guardar=id==='mula'&&d===6&&hora===0&&rumbo===0;
 function pasada(activo){
    B.detalleFiguras(actores[0],activo);
    r.render(s,c);
    const datos=new Uint8Array(N*4);
    gl.readPixels(0,0,innerWidth,innerHeight,gl.RGBA,gl.UNSIGNED_BYTE,datos);
    const {triangles,calls}=r.info.render;
    return {datos,img:guardar?r.domElement.toDataURL('image/jpeg',.962):null,triangles,calls};
 }
 const a=pasada(false),b=pasada(true);
 if(a.triangles!==b.triangles||a.calls!==b.calls)throw Error('Cambió la geometría');
 let cambio=0,max=0,suma=0,n5=0,n20=0;
 for(let j=0;j<N*4;j+=4){
    const delta=Math.max(...[0,1,2].map(k=>Math.abs(a.datos[j+k]-b.datos[j+k])));
    cambio+=delta>0;n5+=delta>5;n20+=delta>20;
    max=Math.max(max,delta);suma+=delta;
 }
 for(const o of actores)o.traverse(x=>x.geometry?.dispose());
 return {id,d,hora,rumbo,triangulos:a.triangles,llamadas:a.calls,pixeles:N,cambio,n5,n20,max,media:+(suma/N).toFixed(7),simple:a.img,detalle:b.img};
};
