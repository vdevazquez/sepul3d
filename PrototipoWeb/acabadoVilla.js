// Acabados provisionales a escala métrica. La ortofoto solo aporta color a
// superficies visibles desde arriba. El grano lateral se calcula en el plano
// de la pared o de la roca, sin duplicar ventanas ni proyectar tejados.
import * as T from 'three'
import {density} from './humedad.js'
import {alturasVilla,lado,paso,radio} from './region.js'
import {height,parts,roads} from './geo.js'
let hoja
export function vecindad(){
 if(hoja)return hoja
 const n=lado,bytes=new Uint8Array(n*n*4)
 const c=document.createElement('canvas'),b=document.createElement('canvas')
 c.width=c.height=b.width=b.height=n
 const ctx=c.getContext('2d',{alpha:false}),f=b.getContext('2d',{alpha:false,willReadFrequently:true})
 ctx.fillStyle=ctx.strokeStyle='#fff'
 ctx.setTransform(1/paso,0,0,-1/paso,n/2,n/2)
 ctx.lineJoin=ctx.lineCap='round'
 for(const [,anillos]of parts){
   ctx.beginPath()
   for(const r of anillos){
    ctx.moveTo(...r[0])
    for(const p of r)ctx.lineTo(...p)
    ctx.closePath()
   }
   ctx.fill('evenodd')
 }
 f.filter='blur(1.05px)';f.drawImage(c,0,0)
 const apoyo=f.getImageData(0,0,n,n).data
 // Esta segunda máscara solo modula el material a pie. No crea una
 // anchura transitable ni pinta calzadas donde solo se conoce un eje.
 ctx.strokeStyle='#eee';ctx.lineWidth=7
 for(const [,clase,r,puente,tunel]of roads){
   if(puente||tunel||/^(path|footway|track|bridleway)$/.test(clase))continue
   ctx.beginPath()
   for(const p of r)ctx.lineTo(...p)
   ctx.stroke()
 }
 f.filter='blur(5px)';f.drawImage(c,0,0)
 const entorno=f.getImageData(0,0,n,n).data
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k++){
   const h=i>=476&&i<=720&&j>=476&&j<=720?Math.round(height([i*paso-radio,radio-j*paso])*100):alturasVilla[k]
   const u=h+4096
   bytes[k*4]=u>>8;bytes[k*4+1]=u&255
   bytes[k*4+2]=Math.min(255,entorno[k*4]*1.64)
   bytes[k*4+3]=apoyo[k*4]
 }
 const t=hoja=new T.DataTexture(bytes,n,n)
 t.magFilter=t.minFilter=T.LinearFilter;t.needsUpdate=true
 c.width=b.width=1
 return t
}
export function pintar(obj){
 obj.uniforms.carga=density
 obj.uniforms.calle={value:vecindad()}
}
// Unidades en metros. Las bandas son texturales, sin valor geológico ni
// constructivo. El color de los estratos se aproxima con la referencia hoc.
export const relieve=`
 vec3 n=normalize(cross(dFdx(enVilla),dFdy(enVilla)));
 float d=distance(cameraPosition,enVilla);
 float lejos=smoothstep(12.,57.,d);
 vec4 m=texture2D(calle,enVilla.xz/1496.25+.5)*(1.-smoothstep(744.,747.5,orilla));
 vec3 base=aire*vec3(.75,.78,.81);
 vec3 val=texture2D(carga,en*.165).rgb;
 vec3 micro=texture2D(carga,en*.91+val.rg*.008).rgb;
 float borde=smoothstep(122.,163.,orilla);
 vec3 original=mix(diffuseColor.rgb,base,max(lejos,borde));
 float cal=clamp(dot(aire,vec3(.22,.62,.16)),.04,.66);
 float variacion=(val.r-.5)*.23+(micro.g-.47)*.33+(val.b-.4)*.13;
 vec3 piedra=mix(vec3(.156,.151,.147),vec3(.36,.323,.269),cal*.94+val.g*.18);
 vec3 suelo=mix(base*.88+.019,piedra,.80*m.b);
 suelo*=vec3(1.+variacion)*(.59+2.55*dot(diffuseColor.rgb,vec3(.33)));
 suelo*=1.-.52*smoothstep(.04,.77,m.a);
 diffuseColor.rgb=mix(original,suelo,(1.-lejos)*borde);
 vec3 orientacion=normalize(mix(n,normalize(normalRoca),.56));
 float talud=(1.-smoothstep(.43,.84,abs(orientacion.y)+.185*(val.r-.481)))*smoothstep(122.,161.,orilla);
 if(talud>.001){
   // Mezcla de dos proyecciones en el cortado para evitar bandas al girar.
   float u=smoothstep(.14,.86,abs(orientacion.x));
   vec2 xy=vec2(en.x,enVilla.y);
   vec2 zy=vec2(en.y,enVilla.y);
   vec2 giro=vec2(dot(en,vec2(.672,-.441)),enVilla.y);
   vec3 macro=texture2D(carga,giro*vec2(.0127,.019)+xy*.0035).rgb;
   vec2 bruma=.09*macro.rg;
   vec3 sal=mix(texture2D(carga,xy*vec2(.046,.137)+bruma).rgb,texture2D(carga,zy*vec2(.058,.096)+bruma).rgb,u);
   vec3 grano=mix(texture2D(carga,xy*.217+sal.br*.13).rgb,texture2D(carga,zy*.305+sal.br*.18).rgb,u);
   float paso=dot(en,vec2(.83,-.47));
   float z=enVilla.y+.56*sal.r+.31*grano.r+.024*paso;
   vec2 optica=vec2(paso,z);
   float hueco=texture2D(carga,optica*vec2(.012,.137)).r;
   float falla=texture2D(carga,optica*vec2(.25,.023)).g;
   float veta=texture2D(carga,optica*vec2(.14,.47)).b;
   vec3 roca=mix(vec3(.206,.188,.161),vec3(.53,.399,.274),smoothstep(.19,.8,sal.b*.8+.39*grano.g));
   roca*=.45+.73*grano.g+.38*veta+.22*falla;
   roca*=.51+.49*smoothstep(.10,.36,hueco+.16*grano.r);
   roca*=.55+.45*smoothstep(.03,.25,falla+.12*grano.b);
   vec3 pared=vec3(.26,.225,.173)*(.46+.8*grano.r+.46*sal.g);
   float verde=smoothstep(.02,.18,aire.g-.85*aire.r)*smoothstep(.59,.87,abs(n.y));
   float sector=clamp(.312+.54*macro.b+.46*macro.g-.41*verde,.28,1.);
   vec3 cara=mix(roca,pared,m.b);
   diffuseColor.rgb=mix(diffuseColor.rgb,cara*(.36+.19*sal.b+.36*macro.r),talud*sector);
 }
`
export const paramentos=`
 vec3 n=normalize(cross(dFdx(enVilla),dFdy(enVilla)));
 float distancia=distance(cameraPosition,enVilla);
 float detalle=1.-smoothstep(42.,147.,distancia);
 vec4 m=texture2D(calle,enVilla.xz/1496.25+.5);
 float terreno=dot(m.rg,vec2(652.8,2.55))-40.96;
 float lado=abs(n.x)>abs(n.z)?en.y:en.x;
 vec2 cara=vec2(lado,enVilla.y);
 vec3 v=texture2D(carga,cara*vec2(.153,.087)).rgb;
 vec3 w=texture2D(carga,cara*vec2(.73,.65)).rgb;
 vec3 t=texture2D(carga,cara*vec2(2.4,1.8)).rgb;
 float escurrido=texture2D(carga,cara*vec2(.62,.042)).g;
 float arranque=1.-smoothstep(.0,.32+1.23*v.r+.34*w.g,enVilla.y-terreno);
 float capa=.22*(v.r-.49)+.218*(w.g-.47)+.185*(t.b-.45)+.2*(escurrido-.45);
 float oscurecer=smoothstep(.6,.95,v.r*.62+escurrido*.63-.12*w.g);
 vec3 grano=vec3(.971,.979,.998)*(1.+detalle*(capa-.19*oscurecer));
 vec3 humedad=1.-vec3(.39,.391,.36)*clamp(arranque*(.51+v.g),0.,1.);
 vec3 muro=diffuseColor.rgb*grano*humedad;
 vec3 cubierta=mix(aire*.82,diffuseColor.rgb,.21);
 diffuseColor.rgb=mix(muro,cubierta,smoothstep(.44,.67,n.y));
`
