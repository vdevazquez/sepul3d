/** Aísla la capa para comprobar su aspecto y coste sin la carga del pueblo.
 * La rejilla central usa la misma diagonal, origen y separación que el juego. */
import {createRequire} from 'node:module';
import {writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
const base=fileURLToPath(new URL('../../../PrototipoWeb/',import.meta.url));
const requireWeb=createRequire(new URL('../../../PrototipoWeb/package.json',import.meta.url));
const {build}=requireWeb('esbuild');
const result=await build({absWorkingDir:base,
 stdin:{resolveDir:base,contents:`
 import * as T from 'three';
 import {flight} from './vuelo.js';
 import {sueloVisual} from './figuras.js';
 import datos from '../Arte/Geometria/objetos_pnoa.json' with {type:'json'};
 const r=new T.WebGLRenderer({antialias:true}),s=new T.Scene(),c=new T.PerspectiveCamera(54,innerWidth/innerHeight,.052,84);
 r.setSize(innerWidth,innerHeight);
 document.body.appendChild(r.domElement);
 const capas=flight(s);
 const geo=new T.PlaneGeometry(46,46,92,92);
 const p=geo.attributes.position;
 const piso=new T.Mesh(geo,new T.MeshStandardMaterial({color:0x9b9792,roughness:.72}));
 piso.receiveShadow=true;piso.frustumCulled=false;
 const sol=new T.DirectionalLight(0xffe6c6,2.4),cielo=new T.HemisphereLight(0xcbe1ff,0xe0c6a9,2.14);
 s.add(sol,sol.target,cielo,piso);
 s.background=new T.Color(0xd8e4ed);
 s.fog=new T.Fog(0xd8e4ed,14,23);
 Object.assign(sol.shadow.camera,{left:-10,right:10,bottom:-10,top:10,near:1,far:150});
 sol.shadow.camera.updateProjectionMatrix();sol.shadow.mapSize.set(1024,1024);
 sol.shadow.bias=-.00022;sol.shadow.normalBias=.019;
 r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
 window.preparado=()=>true;
 window.encuadrar=([id,az,dist,h,mirar,hora,sombras=true])=>{
   const o=datos.find(q=>q.id===id),z=sueloVisual([o.x,o.y]),a=az*Math.PI/180;
   c.position.set(o.x+Math.sin(a)*dist,z+h,-o.y-Math.cos(a)*dist);
   c.lookAt(o.x,z+mirar,-o.y);
   c.updateMatrixWorld(true);
   for(let i=0;i<p.count;i++){
      const X=Math.round(o.x*2)*.5+(i%93)*.5-23;
      const Y=Math.round(o.y*2)*.5-Math.floor(i/93)*.5+23;
      p.setXYZ(i,X,sueloVisual([X,Y]),-Y);
   }
   p.needsUpdate=true;geo.computeVertexNormals();
   const phi=41.297*Math.PI/180,delta=-9.5*Math.PI/180,ang=(hora-12)*Math.PI/12;
   const dir=new T.Vector3(-Math.cos(delta)*Math.sin(ang),Math.sin(phi)*Math.sin(delta)+Math.cos(phi)*Math.cos(delta)*Math.cos(ang),Math.sin(phi)*Math.cos(delta)*Math.cos(ang)-Math.cos(phi)*Math.sin(delta));
   sol.target.position.set(o.x,z,-o.y);
   sol.position.copy(sol.target.position).addScaledVector(dir,70);
   sol.intensity=1.7+dir.y*1.65;
   sol.castShadow=sombras;
   capas(o.tipo==='vehiculo',o.tipo==='copa');
   for(const g of capas.capas.copas.children)g.visible=(g.name===id||Math.hypot(g.position.x-o.x,g.position.z+o.y)<10);
   const gl=r.getContext(),px=new Uint8Array(4);
   const paso=()=>{r.render(s,c);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)};
   paso();
   const inicio=performance.now();paso();
   const ms=Number((performance.now()-inicio).toFixed(2));
   const img=r.domElement.toDataURL('image/jpeg',.939);
   return {imagen:img,dibujo:{...r.info.render,paseConLectura_ms:ms}};
 };
 `},bundle:true,minify:true,legalComments:'inline',target:'es2022',write:false});
writeFileSync(process.argv[2],result.outputFiles[0].text);
