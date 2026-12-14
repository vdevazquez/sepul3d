/** Entradas de movimiento. Se calcula cada trayectoria una vez y se aplica
 * a ambas figuras sin introducir sus apoyos en el controlador.
 */
import {archivo,geo,web,webJuego,despues} from './modelo.mjs';
import {readFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
import {runInNewContext} from 'node:vm';
const {min,max,sin,cos,hypot,atan2,PI,abs}=Math;
const {path,hill,barbacana,main,clamp,usarNube}=geo;
const {sueloVisual:z}=despues;
const urbano=(x,y)=>z([x,y]);
const {World,comienzo}=await import(archivo('motor.js'));
const {completarPaso,mando,avanzarTeclas}=await import(archivo('viraje.js'));
const redirigir=registerHooks({resolve(nombre,ctx,siguiente){
    const resultado=siguiente(nombre,ctx);
    if(resultado.url.startsWith(webJuego.href)){
        return {...resultado,url:resultado.url.replace(webJuego.href,web.href)};
    }
    return resultado;
}});
const {casos,traza}=await import('../Apoyo/tramos.mjs');
redirigir.deregister();

export function paseo(vel,pendiente=0,n=500,hz=60){
 const suelo=(x,y)=>pendiente*y;
 return Array.from({length:n},(_,i)=>({x:0,y:i*vel/hz,a:0,t:i/hz,v:vel,suelo}));
}
export function manual(plan,hz=60,combo=0,suelo=(x,y)=>0){
 const w={mando:mando(),vel:[0,0],data:{a:0}},dt=1/hz;
 const out=[];let p=[0,0];
 for(const [duracion,dir,v] of plan){
  for(let i=0;i<Math.round(duracion*hz);i++){
   const destino=dir+combo;
   w.vel=avanzarTeclas(w.vel,w.data.a,w.mando.giro,destino,v,dt);
   const paso=[p[0]+w.vel[0]*dt,p[1]+w.vel[1]*dt];
   w.speed=hypot(...w.vel);
   completarPaso(w,p,paso,dt,v>0?destino:null,false);
   p=paso;
   out.push({x:p[0],y:p[1],a:w.data.a,t:out.length/hz,v:w.speed,suelo,mando:{...w.mando}});
  }
 }
 return out;
}
export function ruta(linea,v,hz=60){
 const suelo=(x,y)=>z([x,y]);
 const pasos=[];
 for(let i=0;i/hz*v<linea.length;i++){
   const m=i/hz*v,[x,y]=linea.at(m);
   const u=linea.at(m-.27),w=linea.at(m+.27);
   pasos.push({t:i/hz,x,y,a:atan2(w[0]-u[0],w[1]-u[1]),v,suelo});
 }
 return pasos;
}
export const pruebas={
 andar:()=>paseo(1.65),correr:()=>paseo(4.2),lento:()=>paseo(.72),vecino:()=>paseo(1.13),vecina:()=>paseo(1.13),lope:()=>paseo(1.45),trote:()=>paseo(2.5),medio:()=>paseo(3.5),ramal:()=>paseo(1.9).map(d=>({...d,ramal:true})),
 giro:()=>manual([[.6,0,0],[1.8,0,1.65],[1.6,PI,1.65],[.9,0,0]]),
 gh:()=>manual([[.6,0,0],[1.8,0,4.2],[1.6,PI,4.2],[.9,0,0]]),
 marcha:()=>manual([[.5,0,0],[2,0,1.65],[.8,0,0]]),arranque:()=>manual([[.5,0,0],[2,0,4.2],[.8,0,0]]),
 parado:()=>manual([[.6,0,0],[1.8,PI,1.65],[.6,PI,0]]),
 planta:()=>manual([[.5,0,0],[1.2,0,1.65],[1.5,0,4.2],[1.2,0,1.65],[1.2,0,0]]),
 subida:()=>ruta(hill,1.15),bajada:()=>ruta(path([...hill.points].reverse()),1.36),barbacana:()=>ruta(path(barbacana),1.65),cr:()=>ruta(path(barbacana),4.2),largo:()=>ruta(main,1.65)
};
const veloz=v=>v<2?'A':'C';
function* pruebasTeclas(detalle=4){
 for(const v of [1.65,4.2])for(const angulo of [0,45,90,135,180,-180,-135,-90,-45])for(let i=0;i<detalle;i++){
    const nombre=veloz(v)+angulo+'_'+i;
    const plan=[[.5,0,0],[1.2+i*.1,0,v],[1.6,angulo*PI/180,angulo?v:0],[.9,0,0]];
    yield [nombre,manual(plan)];
 }
}
function* varios(){
  for(const k of ['andar','correr','lento','vecino','vecina','lope','ramal','trote','medio','gh','giro','planta','parado','marcha','arranque']){
     const serie=pruebas[k]();
     if(serie.length===500)for(const d of serie.slice(0,150))d.ocultar=true;
     yield [k,serie];
  }
}
function* eje(){
  for(const k of ['subida','bajada','barbacana','cr'])yield [k,pruebas[k]()];
}
function* ladera(){
  for(const c of casos){
    if(c[1]==='eje'||c[2]==='correr'||c[3]==='subir'||c[3]==='bajar')continue;
    const {pasos}=traza(c);
    yield [c[0],pasos.map(({t,v,p,a})=>({x:p[0],y:p[1],t,v,a,suelo:urbano}))];
  }
}
function* zigzags(n=20){
 let semilla=13579;
 const azar=()=>{semilla=(Math.imul(1664525,semilla)+1013904223)>>>0;return semilla/4294967296};
 for(let i=0;i<n;i++){
   const plan=[[.5,0,0]];
   for(let j=0;j<20;j++){
     const v=azar(),dir=Math.floor(azar()*8)*PI/4;
     plan.push([.05+azar()**1.7*1.1,dir,v<.17?0:v<.62?1.65:4.2]);
   }
   plan.push([1,0,0]);
   yield ['cambio'+i,manual(plan)];
 }
}
function* piruetas(){
 for(const velocidad of [1.65,4.2]){
   for(const periodo of [.10,.15,.25,.35,.5]){
    for(const alfa of [.25,.5,.75,1]){
     const plan=[[.5,0,0],[1.55,0,velocidad],...Array.from({length:10},(_,i)=>[periodo,(i%2===0?alfa:0)*PI,velocidad]),[1,0,0]];
     yield ['repite'+velocidad+'_'+periodo+'_'+alfa,manual(plan)];
    }
   }
 }
}

// Las mismas pulsaciones que usa la prueba de partida y el mismo paso de cámara.
const controles=new URL('../../Mision/Decision/entrada.js',import.meta.url);
const lista=runInNewContext('('+readFileSync(controles,'utf8')+'\n)()',{},{
    timeout:1000,contextCodeGeneration:{strings:false,wasm:false}
});
const dt=1/60;
export function ensayar(guion,inicial=null){
 const d=comienzo();
 d.lab=usarNube;
 const w=new World(d),serie=[];
 w.configure(false,true);
 if(inicial){
    Object.assign(d,inicial);
    if(w.separacion!=null)w.separacion=d.zoom;
 }
 function paso(){
    const x=d.p[0],y=d.p[1],a=d.a,t=d.t,v=w.speed,mando={...w.mando};
    serie.push({x,y,a,t,v,mando,lab:d.lab,suelo:urbano});
 }
 w.camera(inicial?0:dt,false,false);paso();
 for(const [ticks,teclas='',mx=0,my=0,rueda=0] of guion){
  const u={x:+teclas.includes('d')-teclas.includes('a'),y:+teclas.includes('w')-teclas.includes('s'),
   run:teclas.includes('+'),look:!!(mx||my),turn:0};
  if(rueda)d.zoom=clamp(d.zoom+rueda*.004,1.15,5.9);
  for(let j=1;j<=ticks;j++){
   const mov=a=>Math.round(a*j/ticks)-Math.round(a*(j-1)/ticks);
   d.yaw+=mov(mx)*.004;
   d.pitch=clamp(d.pitch+mov(my)*.003,-.42,1.05);
   w.step(dt,u);
   w.camera(dt,false,false);
   if(!inicial||serie.length%2===0)w.camera(0,false,false);
   paso();
  }
 }
 return serie;
}

export function* trigo(){
 const cfg=JSON.parse(readFileSync(new URL('../../Movimiento/Trigo.json',import.meta.url)));
 if(cfg.hz!==60||cfg.cuadros_s!==30)throw Error('Muestreo cambiado');
 yield ['trigo',ensayar(cfg.pasos,cfg.inicial)];
}
function* calles(){
    const nombres=['paredW','paredS','paredA','paredD','paredSD','paredSA','prisaS',
        'paredMira','esquina','cuarto','giroSuave','giroRapido','deriva','doblar','balanceo',
        'lateral','inversa','toque','avanzarMirando','lateralRaton','recorrer'];
    for(const nombre of nombres)yield [nombre,ensayar(lista[nombre])];
}
export const grupos={recta:varios,desnivel:eje,giroEnCuesta:ladera,
    virajes:()=>pruebasTeclas(10),cambios:()=>zigzags(24),reversiones:piruetas,calles};
if(process.env.TRIGO)grupos.trigo=trigo;
export const identidad=k=>['vecino','vecina','lope'].includes(k)?k:'elvira';

// Trece segundos de entradas comunes a las dos películas de diagnóstico.
export function pelicula(){
    return manual([
        [.5,0,0],[2.5,0,1.65],[2.7,0,4.2],[1.9,PI,4.2],[1.4,PI,0],
        [1.4,PI/2,1.65],[1.5,-PI/2,1.65],[1.1,0,0]
    ]);
}
