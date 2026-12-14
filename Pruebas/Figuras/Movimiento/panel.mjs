/** Dos juegos completos ante las mismas pulsaciones. Se usa el Stage real
 * con dibujo de diagnóstico ortográfico en lugar de la escena WebGL. El
 * orden reside en un archivo externo que no se incorpora al material ciego.
 */
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {registerHooks} from 'node:module';
import {pathToFileURL} from 'node:url';
import {once} from 'node:events';
import {resolve,join} from 'node:path';
import {lamina,pegar} from './raster.mjs';
import {huellas} from './huellas.mjs';
const ppm=(buf,W,H)=>Buffer.concat([Buffer.from('P6 '+W+' '+H+' 255\n'),buf]);
const {sin,cos,hypot,min,max,acos,atan2,asin,PI}=Math;
const rad=180/PI,mono=x=>max(-1,min(1,x)),ang=x=>atan2(sin(x),cos(x));
const config=JSON.parse(readFileSync(new URL('../../Movimiento/Trigo.json',import.meta.url)));
const dt=1/config.hz;
const orden=['',...config.pasos.flatMap(([n,botones])=>Array(n).fill(botones))];
const variantes=JSON.parse(readFileSync(process.env.ORDEN));
const salida=process.env.DESTINO;
mkdirSync(salida,{recursive:true});
const {ancho:w,alto:h}=config,W=w*2,H=h,perfil=508;
const ver=new Set((process.env.CUADROS||'').split(',').filter(Boolean).map(Number));
const peli=process.argv.includes('--pelicula'),extra=!!process.env.DIAGNOSTICO;
const dibujo=lamina(w,perfil,+(process.env.MUESTREO||2));
const bancoURL=new URL('../Apoyo/Ramal/banco.mjs',import.meta.url);
const claves='muestra cuadro tiempo_s teclas pie estado audio altura_mm apoyo_mm x_m y_m eje_x_m eje_y_m d_origen_mm d_eje_mm d_rodilla_mm d_tobillo_mm angulo_pie_deg rodilla_deg rumbo_pie_deg torsion_deg velocidad_ms rumbo_deg giro_rad_s raiz_x_m raiz_y_m'.split(' ');
const CSV=[claves.join(',')];
const imprimir=x=>typeof x==='number'?String(+x.toFixed(7)):x;
function anotar(o){
 if(Object.keys(o).length!==claves.length||Object.values(o).some(x=>x==null||typeof x==='number'&&!Number.isFinite(x)))throw Error('Dato ausente en '+JSON.stringify(o));
 CSV.push(claves.map(k=>imprimir(o[k])).join(','));
}
const suave=(i,a,b)=>{
 const t=min(1,max(0,(i-a)/(b-a)));
 return t*t*(3-2*t);
};
// La cámara conserva la misma orientación en las inversiones. Cambia de
// ángulo entre desplazamientos o al pasar por una diagonal de teclas.
function azimut(i,inicial){
 const u=1-suave(i,116,146)+suave(i,252,280)-suave(i,366,396)+
    .5*suave(i,594,616)+.5*suave(i,658,690);
 return -inicial+u*PI/2;
}
async function pista(id){
 const web=pathToFileURL(resolve(variantes[id])+'/');
 const url=new URL('?lado='+id,bancoURL).href;
 const hook=registerHooks({load(u,c,siguiente){
   if(u!==url)return siguiente(u,c);
   const previo="new URL('../../../../PrototipoWeb/',import.meta.url)";
   const fuente=readFileSync(bancoURL,'utf8');
   if(!fuente.includes(previo))throw Error('Cambió el banco');
   return {format:'module',source:fuente.replace(previo,'new URL('+JSON.stringify(web.href)+')'),shortCircuit:true};
 }});
 let datos;
 try{datos=await import(url)}finally{hook.deregister()}
 const {World,comienzo,banco,T,sueloVisual:z}=datos;
 const {usarNube}=await import(new URL('geo.js',web));
 const d=comienzo();
 if(d.t!==0||hypot(d.p[0]-13.25,d.p[1]+45.59)>.01)throw Error('El comienzo no es el del Trigo');
 d.lab=usarNube;
 const world=new World(d),st=banco(),o=st.nodes.elvira;
 world.configure(false,true);
 Object.assign(d,config.inicial);
 if(world.separacion!=null)world.separacion=d.zoom;
 const inicial=d.yaw;
 const v=(...p)=>new T.Vector3(...p);
 const piezas=nombre=>{
   const out=[];o.traverse(b=>{if(b.name===nombre)out.push(b)});return out;
 };
 const muslos=piezas('Muslo cubierto'),piernas=piezas('Pierna y caña');
 const prev=[],memoria=[],arch=[];
 let i,teclas,audio,lienzo,col;
 const alfa=()=>azimut(i,inicial);
 const punto=(M,k=0)=>v(0,0,k).applyMatrix4(M);
 st.renderizar=()=>{
   st.scene.updateMatrixWorld(true);
   if(!o.visible)throw Error('Figura oculta');
   const pies=o.userData.apoyos.map((pie,lado)=>{
     const M=pie.matrixWorld.clone(),u=pie.userData,ant=prev[lado];
     const eje=u.bisagra||0,libre=u.despeje??u.vuelo??0;
     const contacto=libre<=.000001;
     const planta=u.contorno.map(n=>n.clone().applyMatrix4(M));
     const h=min(...planta.map(p=>p.y-z([p.x,-p.z])))*1000;
     const r=punto(M),e=punto(M,eje),rodilla=piernas[lado].getWorldPosition(v());
     const tobillo=v(0,.087,0).applyMatrix4(M);
     const muslo=v(0,-1,0).applyQuaternion(muslos[lado].quaternion);
     const cana=v(0,-1,0).applyQuaternion(piernas[lado].quaternion);
     const flex=acos(mono(muslo.dot(cana)))*rad;
     const dir=v(0,0,-1).transformDirection(M);
     const rumbo=atan2(dir.x,-dir.z),torsion=ang(rumbo-d.a);
     const base={M,r,rodilla,tobillo,eje,X:u.X,Z:u.Z,h,contacto};
     let dr=0,de=0,dk=0,dtob=0;
     if(ant){
       const b=eje||ant.eje,p=punto(ant.M,b),q=punto(M,b);
       dr=hypot(ant.r.x-r.x,ant.r.z-r.z)*1000;
       de=1000*(ant.eje&&eje&&ant.eje!==eje?hypot(u.X-ant.X,u.Z-ant.Z):hypot(p.x-q.x,p.z-q.z));
       dk=rodilla.distanceTo(ant.rodilla)*1000;
       dtob=tobillo.distanceTo(ant.tobillo)*1000;
     }
     anotar({muestra:id,cuadro:i,tiempo_s:i*dt,teclas:teclas.toUpperCase()||'-',pie:lado?'D':'I',
       estado:!contacto?'vuelo':eje===0?'planta':eje>0?'talon':'punta',audio:Number(audio.includes(lado)),
       altura_mm:h,apoyo_mm:libre*1000,x_m:r.x,y_m:-r.z,eje_x_m:e.x,eje_y_m:-e.z,
       d_origen_mm:dr,d_eje_mm:de,d_rodilla_mm:dk,d_tobillo_mm:dtob,angulo_pie_deg:asin(mono(dir.y))*rad,
       rodilla_deg:flex,rumbo_pie_deg:rumbo*rad,torsion_deg:torsion*rad,
       velocidad_ms:world.speed,rumbo_deg:ang(d.a)*rad,giro_rad_s:world.mando.giro,raiz_x_m:d.p[0],raiz_y_m:d.p[1]});
     const huella={i,lado,contacto,planta:planta.slice(0,u.n).map(p=>[p.x,p.z])};
     if(contacto&&(!ant||!ant.contacto))memoria.push(huella);
     prev[lado]=base;
     return huella;
   });
   if(extra)arch.push({i,t:d.t,p:d.p.slice(),a:d.a,rumbo:d.yaw,v:world.speed,m:d.m.slice(),teclas});
   if(!lienzo)return;
   const [x,y]=d.p,gx=(z([x+.16,y])-z([x-.16,y]))/.32,gz=(z([x,y-.16])-z([x,y+.16]))/.32;
   const imagen=dibujo(o,{yaw:alfa(),elevacion:.20,escala:.466,base:.891,gx,gz});
   pegar(lienzo,W,imagen,col,0,w,perfil);
   const trazos=huellas(w,h-perfil,o,alfa(),pies,memoria,i);
   pegar(lienzo,W,trazos,col,perfil,w,h-perfil);
 };
 return {paso(j,buf,k){
    i=j;lienzo=buf;col=k*w;teclas=orden[j];
    if(i>0){
       world.step(dt,{x:+teclas.includes('d')-teclas.includes('a'),y:+teclas.includes('w')-teclas.includes('s'),
         run:teclas.includes('+'),look:false,turn:0});
    }
    audio=st.pisadas.avanzar(world).elvira;
    if(i>0)world.camera(dt,false,false);
    st.actuacion={dialogo:null,segundos:0,reloj:d.t};
    st.draw(world,i?dt:0,false,true);
 },arch};
}
const pistas=[await pista('A'),await pista('B')];
for(let i=0;i<orden.length;i++){
 const buf=(peli&&i>0||ver.has(i))?Buffer.alloc(W*H*3):null;
 for(const [k,p] of pistas.entries())p.paso(i,buf,k);
 if(!buf)continue;
 for(let j=0;j<h;j++)buf.fill(j<perfil?Buffer.from([131,125,109]):Buffer.from([173,163,141]),3*(j*W+w-1),3*(j*W+w+1));
 if(ver.has(i))writeFileSync(join(salida,'toma'+i+'.ppm'),ppm(buf,W,H));
 if(peli&&i>0&&!process.stdout.write(buf))await once(process.stdout,'drain');
 if(i%120===0)console.error('Cuadro',i);
}
writeFileSync(join(salida,'Apoyos.csv'),CSV.join('\n')+'\n');
if(extra)writeFileSync(process.env.DIAGNOSTICO,JSON.stringify(pistas.map(p=>p.arch)));
