// Acabados provisionales a escala métrica. La ortofoto solo aporta color a
// superficies visibles desde arriba. El grano lateral se calcula en el plano
// de la pared o de la roca, sin duplicar ventanas ni proyectar tejados.
import * as T from 'three'
import {tejido} from './superficieVilla.js'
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
export function pintar(obj,esSuelo=true){
 if(esSuelo){
    obj.uniforms.cortado={value:tejido('Escarpe').map}
    obj.uniforms.muroCal={value:tejido('Sillería').map}
    obj.fragmentShader='uniform sampler2D cortado,muroCal;\n'+obj.fragmentShader
 }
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
 // Una pared vertical nunca recibe una imagen cenital. En pendientes
 // intermedias, la normal continua suaviza la transición con el suelo.
 float rampa=min(abs(n.y)+.17,abs(orientacion.y));
 float talud=max(1.-smoothstep(.42,.79,rampa+.085*(val.r-.481)),1.-smoothstep(.29,.62,abs(n.y)));
 talud*=1.-smoothstep(1100.,2050.,orilla);
 if(talud>.001){
   // Mezcla de dos proyecciones en el cortado para evitar bandas al girar.
   float u=smoothstep(.32,.95,abs(orientacion.x));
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
   vec2 baseXY=vec2(xy.x,z);
   vec2 baseZY=vec2(zy.x,z);
   vec2 modulo=vec2(5.75,4.52);
   float mezcla=smoothstep(.217,.866,.24*sal.g+.46*macro.r+.42*macro.g+.18*hueco);
   vec3 c1=mix(texture2D(cortado,baseXY/modulo).rgb,texture2D(cortado,baseZY/modulo).rgb,u);
   vec3 c2=mix(texture2D(cortado,xy*vec2(-.0848,.101)+bruma).rgb,texture2D(cortado,zy*vec2(.107,.129)+bruma).rgb,u);
   vec3 roca=mix(c1,c2,.8*mezcla);
   roca*=.565+.325*grano.g+.16*veta+.22*falla+.105*macro.b;
   roca*=.51+.49*smoothstep(.073,.34,hueco+.183*grano.r);
   roca*=.52+.48*smoothstep(.04,.31,falla+.12*grano.b);
   // Matiz distinto en los cortes urbanos. Es un material provisional,
   // independiente de las piezas y remates modelados por referencia.
   vec2 escalaMuro=vec2(.245,.27);
   vec3 mamp=mix(texture2D(muroCal,xy*escalaMuro).rgb,texture2D(muroCal,zy*escalaMuro).rgb,u);
   vec3 pared=vec3(.373,.326,.263)*(.615+.259*grano.r+.386*sal.g)*mamp;
   float verde=smoothstep(.018,.19,aire.g-.85*aire.r)*smoothstep(.42,.84,abs(n.y));
   float sector=1.-.56*verde;
   float barrio=smoothstep(.23,.94,m.b);
   vec3 cara=mix(roca,pared,barrio);
   float grieta=1.-smoothstep(.09,.244,veta+.157*grano.b);
   float matiz=.412+.243*sal.b+.332*macro.r+.097*val.g;
   diffuseColor.rgb=mix(diffuseColor.rgb,cara*matiz*(1.-.31*grieta),talud*sector);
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
 #ifdef USE_BUMPMAP
   // El valor cero conserva la imagen aérea en paños de forma o acabado incierto.
   float peso=canalVilla.z*(1.-smoothstep(41.,123.,distancia));
   vec2 pasoVilla=vec2(0.);
   vec2 uv=canalVilla.xy;
   vec2 dx=dFdx(uv),dy=dFdy(uv);
   if(peso>.001){
     vec3 malla=textureGrad(barroVilla,uv,dx,dy).rgb/.782;
     float brillo=dot(aire,vec3(.276,.655,.069));
     vec3 fondo=mix(vColor.rgb,aire*.94,.24);
     float ocaso=smoothstep(.011,.098,brillo);
     vec3 tinte=fondo*mix(.83,1.055,ocaso);
     cubierta=mix(cubierta,tinte*malla,peso*.964);
     float h=textureGrad(bumpMap,uv,dx,dy).r;
     pasoVilla=vec2(textureGrad(bumpMap,uv+dx,dx,dy).r-h,textureGrad(bumpMap,uv+dy,dx,dy).r-h)*peso*bumpScale;
   }
 #endif
 diffuseColor.rgb=mix(muro,cubierta,smoothstep(.44,.67,n.y));
`
