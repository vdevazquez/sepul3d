/**
 * Rodaje del banco a 30 imágenes por segundo. El suelo tiene un desnivel del
 * 12 % en Y del mapa. Una pasada continua, sin cambiar de esqueleto ni bucle.
 */
import {T,V,Q,tau,tope,mezclar,suave,rumbo} from '../../Arte/Montura/taller.mjs'
import {crearCaballo} from '../../Arte/Montura/caballo.mjs'
import {crearArriera,montar,DURACION} from '../../Arte/Montura/arriera.mjs'
import {marco,avanzar,ajuste} from '../../Arte/Montura/apoyo.mjs'
import {Marcha} from '../../Arte/Montura/marcha.mjs'
const {abs,min,max,sin,cos,PI}=Math
const W=1280,H=720,N=636
const pintar=document.createElement('canvas'),d=pintar.getContext('2d',{alpha:false})
pintar.width=W;pintar.height=H
document.body.appendChild(pintar)
const escena=new T.Scene(),render=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
render.setSize(W,H);render.shadowMap.enabled=true;render.shadowMap.type=T.PCFSoftShadowMap
const cam=new T.PerspectiveCamera(31,W/H,.04,90)
const colorCielo=0xd6c4a8
escena.background=new T.Color(colorCielo);escena.fog=new T.Fog(colorCielo,6.6,15)
const ambiente=new T.HemisphereLight(0xffefd7,0xb5cbe4,1.66)
const sol=new T.DirectionalLight(0xfff5df,2.25)
sol.castShadow=true
sol.shadow.mapSize.set(1536,1536)
Object.assign(sol.shadow.camera,{left:-2.5,right:2.5,bottom:-2.6,top:2.6,near:.2,far:16})
sol.shadow.bias=-.00015;sol.shadow.normalBias=.00184;sol.shadow.radius=1.5
const relleno=new T.DirectionalLight(0xffe6c6,.926)
relleno.position.set(1,2,2)
const piso=(x,z)=>-.12*z
const g=new T.PlaneGeometry(90,90,1,1).rotateX(-PI/2)
const coordenadas=g.attributes.position
for(let i=0;i<coordenadas.count;i++)coordenadas.setY(i,piso(coordenadas.getX(i),coordenadas.getZ(i)))
g.computeVertexNormals()
const material=new T.MeshStandardMaterial({color:0xb6a084,roughness:.89})
material.onBeforeCompile=s=>{
 s.vertexShader='varying vec2 plano;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n plano=position.xz;')
 s.fragmentShader='varying vec2 plano;\n'+s.fragmentShader.replace('#include <color_fragment>',`
  #include <color_fragment>
  vec2 cuadra=vec2(plano.x,plano.y*1.0071742649);
  vec2 u=abs(fract(cuadra+.5)-.5)/max(fwidth(cuadra),vec2(.0001));
  float borde=1.-smoothstep(.2,1.14,min(u.x,u.y));
  vec2 m=abs(fract(cuadra*4.+.5)-.5)/max(fwidth(cuadra)*4.,vec2(.0001));
  float fino=1.-smoothstep(.12,1.03,min(m.x,m.y));
  float punto=1.-smoothstep(1.6,2.3,length(u));
  diffuseColor.rgb*=1.-.10*fino-.185*borde-.18*punto;`)
}
const terreno=new T.Mesh(g,material);terreno.receiveShadow=true
const a=crearArriera(),c=crearCaballo()
const grupo=new T.Group();grupo.add(a.objeto,c.objeto)
escena.add(ambiente,sol,sol.target,relleno,terreno,grupo)
let base=marco(0,0,0,piso),m=new Marcha(c,base,piso),tic=-1,v=0,w=0,pose,grados=0
let fase=0
const inicio=.42,bajada=16.48
const dt=1/60
function paso(){
 const t=++tic*dt
 const velocidad=t<4.96?0:t<7.88?1.482:t<11.06?3.12:t<14.56?1.482:0
 const angulo=.664*suave(t,11.67,12.58)*(1-suave(t,13.43,14.23))
 v+=tope(velocidad-v,-3.34*dt,2.16*dt)
 w+=tope(angulo-w,-4.93*dt,4.93*dt)
 base=avanzar(base,v,w,dt,piso)
 m.actualizar(base,dt,v,w)
 fase=t<bajada?tope(t-inicio,0,DURACION):max(0,DURACION-(t-bajada))
 if(fase<DURACION&&!m.quieta)throw Error('Transición sin detener los cascos')
 pose=montar(a,c,m,base,piso,fase)
 grupo.position.copy(base.p);grupo.quaternion.copy(base.q)
 grados=.12*cos(base.a)
}
function encuadrar(t){
 const objetivo=base.p.clone().add(V(-.078,1.14,-.132).applyQuaternion(base.q))
 const angular=1.26+.622*suave(t,.56,4.22)+.415*suave(t,4.74,9.23)-.87*suave(t,10.26,14.36)+.373*suave(t,15.59,19.96)
 const mirar=base.a+angular
 const distancia=5.62+.477*suave(t,4.68,6.58)-.32*suave(t,14.14,16.56)
 const altura=.78+.44*suave(t,4.42,8.35)-.42*suave(t,12.37,16.74)
 cam.position.copy(objetivo).add(V(-sin(mirar)*distancia,altura,cos(mirar)*distancia))
 cam.lookAt(objetivo)
 sol.target.position.copy(base.p).add(V(0,1.04,0))
 sol.position.copy(sol.target.position).add(V(-4,6,-3))
 sol.target.updateMatrixWorld(true)
}
const crema='#faeacd',tinta='#202e30',fondo='#13262ae8',oro='#f1c27e'
const decimal=x=>x.toFixed(1).replace('.',',')
function texto(t,x,y,tipo,color=tinta,alinear='left'){
 d.fillStyle=color;d.font=tipo;d.textAlign=alinear
 d.fillText(t,x,y)
}
function leyenda(t){
 if(t<inicio)return 'Elvira y Castaña'
 if(t<inicio+DURACION)return 'Subir al estribo'
 if(t<4.96)return 'En la silla'
 if(t<7.88)return 'Paso de cuatro tiempos'
 if(t<8.72)return 'Entrada al trote'
 if(t<11.06)return 'Trote en diagonales'
 if(t<11.9)return 'Vuelta al paso'
 if(t<14.56)return 'Giro a la derecha'
 if(t<bajada)return 'Recoger y detenerse'
 if(t<bajada+DURACION)return 'Bajar en pendiente'
 return 'A pie'
}
function placa(t){
 d.drawImage(render.domElement,0,0)
 const grad=d.createLinearGradient(0,0,0,124)
 grad.addColorStop(0,'#f1dfbfda');grad.addColorStop(1,'#f1dfbf00')
 d.fillStyle=grad;d.fillRect(0,0,W,124)
 d.letterSpacing='2.6px'
 texto('SEPÚLVEDA · EL PESO DEL AGUA',44,40,'bold 15px sans-serif')
 d.letterSpacing='0px'
 texto(leyenda(t),42,84,'40px Georgia, serif')
 texto('Banco de animación',W-42,40,'bold 17px sans-serif',tinta,'right')
 texto('Cuadrícula de un metro',W-42,69,'18px Georgia, serif',tinta,'right')
 d.fillStyle=fondo;d.fillRect(0,H-74,W,74)
 d.fillStyle='#b79861';d.fillRect(0,H-74,W,2)
 d.fillStyle=oro;d.fillRect(0,H-74,W*t/(N/30),2)
 const label=(x,s,v)=>{
  texto(s,x,H-44,'600 14px sans-serif',oro)
  texto(v,x,H-16,'23px Georgia, serif',crema)
 }
 label(42,'VELOCIDAD',decimal(v)+' m/s')
 label(203,'PENDIENTE EN MARCHA','+'+decimal(grados*100)+' %')
 label(451,'BOTAS EN ESTRIBOS',pose.botas.filter(p=>p.enHierro).length+' de 2')
 label(663,'RIENDAS EN MANO',pose.manos.filter(p=>p.recoge).length+' de 2')
 texto('CASCOS EN APOYO',916,H-44,'600 14px sans-serif',oro)
 for(const [i,nombre] of ['MI','MD','PI','PD'].entries()){
  const x=924+82*i,y=H-22
  d.beginPath();d.arc(x,y,7.5,0,tau);d.strokeStyle=oro;d.lineWidth=1.5;d.stroke()
  if(!m.cascos[i].vuelo){d.fillStyle=oro;d.fill()}
  texto(nombre,x+16,y+6,'17px sans-serif',crema)
 }
}
function cuadro(k){
 if(tic>k*2)throw Error('Avanzar en orden')
 while(tic<k*2)paso()
 const t=k/30
 encuadrar(t)
 render.render(escena,cam)
 placa(t)
 const r={k,t,estado:leyenda(t),v,w,base:[...base.p,base.a],fase,cascos:m.cascos.map(p=>!p.vuelo),
  riendas:pose.manos.map(p=>p.recoge),estribos:pose.botas.map(p=>p.enHierro),
  error:Math.max(...pose.manos.map(h=>h.rienda||0),...pose.botas.map(p=>p.apoyo||0))}
 return {r,imagen:pintar.toDataURL('image/jpeg',.962).split(',')[1]}
}
window.rodaje={N,cuadro}
