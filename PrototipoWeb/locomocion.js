/**
 * Locomoción humana en la calle. Coordenadas de Three.js en metros, +Y arriba.
 * La raíz, el terreno y la colisión son del motor. El calzado conserva el
 * anclaje en coordenadas mundiales aunque cambie la dirección del mando.
 */
import {Vector3,Quaternion} from 'three';
import {wall,wallTramo} from './geo.js';

const {PI,sin,cos,hypot,sqrt,min,max,abs,atan2,exp}=Math;
const TAU=2*PI, g=PI/180, L=.401;
const sat=x=>min(1,max(0,x)), limitar=(x,a)=>min(a,max(-a,x));
const unir=(a,b,u)=>a+(b-a)*u;
const suavizar=u=>(u=sat(u),u*u*(3-2*u));
const entre=(x,a,b)=>suavizar((x-a)/(b-a));
const angulo=a=>atan2(sin(a),cos(a));
const amortiguar=(a,b,dt,k)=>b+(a-b)*exp(-dt*k);
const blando=(a,b,h)=>min(a,b)-.25*h*sat(1-abs(a-b)/h)**2;
const vector=()=>new Vector3();
const vertical=new Vector3(0,1,0),derecha=new Vector3(1,0,0),abajo=new Vector3(0,-1,0);

// Hermite por tramos. Derivadas nulas en extremos y cambios de sentido.
function curva(...nodos) {
 const d=[],n=nodos.length;
 for(let i=0;i<n;i+=2){
    const a=(nodos[i+1]-nodos[i-1])/(nodos[i]-nodos[i-2]);
    const b=(nodos[i+3]-nodos[i+1])/(nodos[i+2]-nodos[i]);
    d[i]=a*b>0?2*a*b/(a+b):0;
 }
 return t=>{
    if(t<=nodos[0])return nodos[1];
    let i=2;while(i<n&&t>nodos[i])i+=2;
    if(i===n)return nodos[n-1];
    const h=nodos[i]-nodos[i-2],u=(t-nodos[i-2])/h;
    return unir(nodos[i-1],nodos[i+1],u*u*(3-2*u))+h*u*(1-u)*((1-u)*d[i-2]-u*d[i]);
 };
}

// Tiempo normalizado desde que se levanta el talón hasta la planta completa.
// El pie libre recoge la caña, pasa junto al de carga y frena antes de posarse.
// El ángulo es el del zapato con el suelo, no la flexión anatómica del tobillo.
const talonMarcha=curva(0,0,.074,-4,.142,-20,.187,-46,.232,-56,.289,-59,.376,-51,.524,-26,.68,-3,.765,11.8,.805,14,.846,16.3,.878,18,.902,15.2,.944,8,.975,3.8,1,0);
const giroPunta=curva(.169,0,.216,.009,.245,.032,.285,.087,.321,.152,.353,.234,.386,.323,.418,.431,.45,.558,.487,.719,.526,.91,.565,1.04,.627,1.09);
const talonCarrera=curva(0,0,.03,-1.7,.068,-9.6,.107,-21.5,.139,-36,.164,-47,.205,-58,.302,-74,.462,-93,.56,-80,.622,-63,.744,-26,.83,0,.902,10,.946,8.5,.972,5,1,0);
const libreMarcha=curva(0,0,.192,0,.303,.019,.405,.032,.5,.021,.62,.009,.67,.009,.766,.009,.835,.006,.899,0,1,0);
const libreCarrera=curva(0,0,.16,0,.19,.018,.223,.051,.307,.13,.433,.237,.531,.247,.61,.189,.707,.103,.779,.065,.858,.041,.905,.025,.942,.009,.97,0,1,0);
const avanceMarcha=curva(0,.346,.165,.486,.19,.508,.204,.512,.238,.507,.279,.485,.324,.450,.39,.353,.46,.25,.574,.035,.678,-.151,.78,-.329,.856,-.378,.895,-.367,.942,-.330,1,-.281);
const avanceCarrera=curva(0,.145,.16,.532,.275,.666,.39,.69,.5,.546,.566,.39,.69,.157,.795,-.105,.878,-.232,.936,-.30,1,-.224);
const perfiles={
 elvira:[1,1,1,-1],vecino:[.946,.83,.88,1],vecina:[1.055,.91,1.08,-1],
 lope:[.972,.72,.74,-1],sancha:[1.038,.78,.88,1],ines:[1.043,.8,.84,1],
 martin:[.96,1.04,.89,-1],domingo:[.935,.88,.84,1],yusuf:[.982,.87,.82,1],sol:[1.017,.76,.98,-1]
};

function local(e,f){
 const x=f.X-e.X,z=f.Z-e.Z;
 f.x=e.co*x-e.si*z;f.z=e.si*x+e.co*z;
 f.yaw=angulo(f.a-e.a);
 return f;
}
function mundo(e,f){
 f.X=e.X+e.co*f.x+e.si*f.z;f.Z=e.Z+e.co*f.z-e.si*f.x;f.a=e.a+f.yaw;
 return f;
}
function pieNuevo(p) {
 const d=p.pie.userData;
 return {p,d,marcha:true,s:p.s,ancla:{},antes:{},tobillo:vector(),bisagra:vector(),
  desplazado:vector(),rodamiento:new Quaternion(),talon:0,vuelo:0,yaw:0,prev:[0,0,0]};
}
function situar(e,q,parado) {
 const s=q.s;
 q.x=s*(parado?.096:e.anchoPaso)*e.ancho;
 q.z=(parado?s*.033:-e.frente)*e.alto;q.yaw=-.077*s;
 q.talon=0;q.vuelo=0;q.enAire=false;q.cruzando=false;
 mundo(e,q);
 Object.assign(q.ancla,{X:q.X,Z:q.Z,a:q.a});
}
// Pendiente, ritmo e inercia se filtran en tiempo real. Hay una segunda
// entrada sin mando para transeúntes, escenas dirigidas y pruebas de eje.
function preparar(e,raiz,tiempo,v,suelo) {
 const m=raiz.userData.mando,a=raiz.rotation.y,{x:X,z:Z}=raiz.position;
 const dt=tiempo-e.t;
 const continua=dt>0&&dt<.26&&hypot(X-e.X,Z-e.Z)<1.17;
 const h=continua?dt:0,co=cos(a),si=sin(a);
 let vel=abs(v)/e.alto;
 if(continua)vel=min(vel,e.vel+8*dt);
 let vx=continua?(X-e.X)/dt:-vel*si,vz=continua?(Z-e.Z)/dt:-vel*co;
 const escala=min(1,(vel*e.alto+.015)/(hypot(vx,vz)||1));
 vx*=escala;vz*=escala;
 const giro=continua?limitar(angulo(a-e.a)/dt,8):0;
 const gx=continua?m?.ax??amortiguar(e.gx,limitar((vx-e.vx)/h,15),h,13):0;
 const gz=continua?m?-m.ay:amortiguar(e.gz,limitar((vz-e.vz)/h,15),h,13):0;
 const lateral=co*vx-si*vz,frontal=-si*vx-co*vz;
 e.deriva=continua?amortiguar(e.deriva,lateral,dt,27):lateral;
 e.empuje=continua?amortiguar(e.empuje,frontal,dt,34):frontal;
 const pedido=m?.rumbo==null?0:angulo(-m.rumbo-a);
 const arriba=limitar((suelo(0,-.48)-suelo(0,.48))/.96,.72);
 const pendiente=continua?amortiguar(e.pendiente,arriba,dt,15):arriba;
 const curva=continua?amortiguar(e.curva,giro,dt,19):0;
 const peralte=limitar((suelo(.26,0)-suelo(-.26,0))/.52,.76);
 const ladera=min(.75,hypot(arriba,peralte));
 const inclinado=entre(ladera,.13,.55);
 const diagonal=inclinado*entre(abs(giro),.91,3.4);
 const abajo=max(0,-min(suelo(.095,-.315),suelo(-.095,-.315))-.157*abs(arriba)-.032*abs(peralte));
 e.bajada=continua?amortiguar(e.bajada,min(.072,abajo),dt,23):min(.072,abajo);
 e.peralte=peralte;e.diagonal=diagonal;e.ladera=ladera;
 // La oscilación de la pelvis se suma a la velocidad vertical real.
 // En una ladera no se debe consumir el límite del paso sólo en ascender.
 const Y=raiz.position.y/e.alto;
 e.ascenso=continua?amortiguar(e.ascenso,limitar((Y-e.Y)/h,3.65),h,24):0;
 e.Y=Y;
 // La cápsula del motor limita el centro. Antes de posar la bota hay
 // que reservar además el espacio real de la puntera frente a la pared.
 const lab=raiz.userData.lab;
 const muros=e.muros,costados=e.costados;
 e.lab=lab;
 muros.length=costados.length=0;
 if(lab!==undefined){
   function sondear(x,z,altura,lista){
     const u=X+co*x+si*z,w=Z+co*z-si*x;
     const hit=wall([u,-w],.88,lab,raiz.position.y+altura);
     if(!hit||hit.d<.001)return;
     const nx=(u-hit.c[0])/hit.d,nz=(w+hit.c[1])/hit.d;
     const a=co*nx-si*nz,b=si*nx+co*nz,d=hit.d-a*x-b*z;
     if(d<.18||d<(lista[0]?.d??0)-.004||d>.86||lista.some(m=>a*m.x+b*m.z>.9985&&abs(d-m.d)<.01))return;
     lista.push({x:a,z:b,d,aprox:max(0,-(nx*vx+nz*vz))});
   }
   for(const lista of [muros,costados]){
      const altura=lista===muros?.065:.86;
      sondear(0,0,altura,lista);
      if(!lista.length)continue;
      sondear(-.15,-.17,altura,lista);
      sondear(.15,-.17,altura,lista);
      sondear(0,-.238,altura,lista);
      sondear(-.12,.154,altura,lista);
      sondear(.12,.154,altura,lista);
      // El borde exterior de la saya vuela más allá de la cápsula.
      // Una segunda fachada puede entrar en ese vuelo al doblar la esquina.
      if(lista===costados&&lista[0].d<.57){
        sondear(-.237,-.203,altura,lista);
        sondear(.237,-.203,altura,lista);
        sondear(-.237,.203,altura,lista);
        sondear(.237,.203,altura,lista);
      }
   }
 }
 let evitarX=0,evitarZ=0,choque=0;
 for(const n of costados){
    const cerca=entre(n.d-min(.19,.064*n.aprox),.535,.285);
    evitarX+=n.x*cerca;evitarZ+=n.z*cerca;
 }
 for(const n of muros){
    choque=max(choque,entre(n.d,.61,.296)*entre(n.aprox,.94,2.38));
 }
 e.choque=choque;
 e.apartaX=continua?amortiguar(e.apartaX,limitar(evitarX,1),h,29):limitar(evitarX,1);
 e.apartaZ=continua?amortiguar(e.apartaZ,limitar(evitarZ,1),h,29):limitar(evitarZ,1);
 const r=entre(vel,1.83,2.67),correr=continua?amortiguar(e.correr,r,dt,14):r;
 const pivote=max(entre(abs(curva),.8,4.4),entre(abs(lateral)/max(vel,.52),.28,.78),entre(-frontal,.015,.39));
 const andando=vel>.025||abs(giro)>.29;
 const caminata=min(1.235,.552+.348*vel);
 const normal=unir(caminata,1.121+.09*vel,r)*e.ritmo;
 const frecuencia=max(normal*(1+.87*abs(pendiente)),min(3.43,abs(giro)*.487),1.52*pivote);
 const largo=vel/frecuencia;
 const frenteBase=unir(min(.351,largo*.225),.162+.017*vel,r);
 const desplazamiento=limitar(pendiente*(pendiente>0?.134:.214),.118)*sat(largo/.75);
 const frente=max(0,frenteBase+desplazamiento);
 const apoyo=unir(.50-.061*entre(frontal,.5,1.12)*(1-pivote),.181-.029*(vel-2.5),r);
 const n=entre(vel,.035,1.12);
 const impulso=continua?amortiguar(e.impulso,max(n,.58*pivote),dt,andando?15:9):n;
 const anchoPaso=unir(.084,.062,r)+.027*pivote;
 const ir=sat(vel/.71);
 Object.assign(e,{t:tiempo,a,X,Z,co,si,h,continua,vel,giro,curva,pivote,correr,impulso,ir,n,
    vx,vz,gx,gz,pedido,frontal,lateral,pendiente,largo,apoyo,anchoPaso,desplazamiento,frente,frecuencia,andando});
}

// Horquilla de paso. Al arrancar, sale una sola pierna desde la postura de
// reposo. Al frenar, termina primero la que ya estaba en el aire.
function compas(e,pies) {
 const {h,frecuencia,pivote,vel,andando}=e;
 const libre=pies.find(q=>q.cruzando);
 if(!e.continua){
   for(const q of pies)situar(e,q,true);
   e.activo=false;e.fase=0;e.altura=undefined;
 }
 let arranca=false;
 if(andando&&!e.activo){
    const sentido=abs(e.pedido)>.35||abs(e.giro)>.8?-Math.sign(e.giro||e.pedido):e.primero;
    e.fase=(sentido===1?0:.5)+.182;
    e.activo=true;arranca=true;
 }
 let cerrar;
 if(!andando&&!libre&&e.activo){
   let peor=0;
   for(const q of pies){
      const a=local(e,q.ancla);
      const exceso=hypot(a.x-q.s*.096*e.ancho,a.z-q.s*.033*e.alto)+.11*abs(angulo(a.yaw+q.s*.077));
      if(exceso>peor){peor=exceso;cerrar=q;}
   }
   if(peor<.077){e.activo=false;cerrar=null}
   else e.fase=cerrar.s===1?.018:.518;
 }
 // Si el pie quedó demasiado cerca del centro en la salida de una
 // curva, reanudar la alternancia antes de estirar en exceso la rodilla.
 let ritmo=frecuencia;
 if(e.activo&&andando&&!arranca){
   for(const q of pies)if(!q.cruzando){
      const f=(e.fase+(q.s>0?.5:0))%1;
      const a=local(e,q.ancla);
      const hasta=unir(.359,.241,e.correr);
      const prever=(e.apoyo-f-h*frecuencia)*e.frontal/max(.017,hasta*e.alto-a.z);
      if(f<e.apoyo-.002)ritmo=max(ritmo,min(1.68*frecuencia,prever));
      // El pie que sostiene el peso aún apunta en la dirección anterior.
      // Si la cadera empieza a rebasarlo al girar, acortar el siguiente paso.
      const cruce=q.s*(e.lateral+e.giro*a.z);
      const n=e.muros[0];
      if(n&&f<.5&&q.s*a.x<.041&&q.s*n.x>.49&&n.d<.432){
         // Se estrecha el paso al salir de una esquina. Posar la pierna
         // libre y transferir antes el peso deja sitio al pie de apoyo.
         const presion=entre(q.s*a.x,.041,-.015)*entre(q.s*n.x,.49,.79)*entre(n.d,.432,.292);
         ritmo=max(ritmo,3.05*presion);
      }
      if(cruce>.28&&abs(e.giro)>.57&&f<.5){
        const tiempo=max(.068,(q.s*a.x+.086)/cruce);
        ritmo=max(ritmo,min(2.94,(.50-f)/tiempo));
      }
   }
 }
 const paso=e.activo?h*(andando?ritmo:2.27):0;
 e.fase=(e.fase+paso)%1;
 let enAire=0;
 for(const q of pies){
   q.separar=false;q.d.soltarGiro=false;
   q.enAire=q.cruzando;
   const a=local(e,q.ancla);
   q.prev[0]=a.x;q.prev[1]=a.z;q.prev[2]=a.yaw;
   q.fase=(e.fase+(q.s>0?.5:0))%1;
   if(q.cruzando){
      q.progreso+=paso;
      if(q.progreso+1e-8<q.duracion)enAire++;
      else q.llega=true;
   }
 }
 for(const q of pies)if(!q.cruzando){
    // Durante un cambio de dirección ya en carrera, la cadera puede
    // adelantar a la punta antes de que baje el pie opuesto. Iniciar el
    // vuelo antes de que el talón atrasado tire de la pelvis hacia abajo.
    const tardio=vel>1.94&&q.prev[1]/e.alto>.362&&pies.every(o=>!o.cruzando||o.progreso>o.duracion*.56);
    const puede=tardio||vel>1.82&&pivote<.65||enAire===0||e.apoyo<.5&&pivote<.4&&pies.every(o=>!o.cruzando||o.progreso>o.duracion-.098);
    const salir=andando&&q.fase>=e.apoyo&&q.fase<.88||cerrar===q;
    if(puede&&salir){
        q.cruzando=true;
        q.d.soltarGiro=pivote>.36;
        q.progreso=min(paso,max(0,q.fase-e.apoyo));
        q.duracion=1-q.fase+q.progreso;
        q.giro=pivote;
        q.inicial=arranca||q.fase-e.apoyo>.09;
        q.cierre=cerrar===q;
        q.llega=false;
        q.origen=true;q.asienta=false;q.solapa=enAire>0&&vel<1.84;
        enAire++;
    }
 }
}

function retirar(n,s,x,z,exceso){
 let dx=n.x*exceso,dz=n.z*exceso;
 if(s*n.x<0&&abs(n.z)>.30&&s*(x+dx)<.068){
    dx=s*min(0,.068-s*x);
    dz=(exceso-n.x*dx)/n.z;
 }
 return [x+dx,z+dz];
}
function preverPunta(n,q,x,z,yaw){
 const r=n.x*sin(yaw)+n.z*cos(yaw),a=n.x*cos(yaw)-n.z*sin(yaw);
 const radio=.046*r+hypot(.14*r,.069*a);
 const anticipa=.032+min(.049,.018*n.aprox);
 const despeje=n.d+n.x*x+n.z*z-radio-anticipa;
 if(despeje>.048)return [x,z];
 return retirar(n,q.s,x,z,-blando(despeje,0,.048));
}
function comprobarPunta(e,n,q){
 if(q.anclado||!(q.cruzando||q.enAire))return;
 const pie=q.p.pie,p=pie.geometry.attributes.position;
 const v=q.desplazado;
 let espacio=n.d+n.x*pie.position.x+n.z*pie.position.z;
 if(espacio>.23)return;
 let limite=0,vx=0,vz=0;
 for(let j=0;j<p.count;j++){
   v.fromBufferAttribute(p,j).applyQuaternion(pie.quaternion);
   const d=n.x*v.x+n.z*v.z;
   if(d<limite){limite=d;vx=v.x;vz=v.z}
 }
 const correccion=.019-espacio-limite;
 if(correccion>.0001){
    const x=pie.position.x+vx,z=pie.position.z+vz;
    if(!wallTramo([e.X,-e.Z],[e.X+e.co*x+e.si*z,-e.Z+e.si*x-e.co*z],.024,e.lab))return;
    if(q.separar&&q.s*n.x<0&&abs(n.z)>.194){
       q.z+=correccion/n.z;
    }else [q.x,q.z]=retirar(n,q.s,q.x,q.z,correccion);
    q.separar=true;q.colocar();
 }
}

// Pronóstico corto para el pie libre. El rumbo anticipado adelanta la punta
// que abre la curva. Nunca se reescribe el punto de apoyo del otro pie.
function retardo(z,r,pendiente){
 const t=z+.13*pendiente;
 const anterior=min(.686,max(0,(t-.247-.059*r)*2.12)+(1-r)*1.04*max(0,t-.354));
 return unir(giroPunta(t),anterior,max(r,entre(abs(pendiente),.095,.4)));
}
function vuelo(e,q,otro) {
 const {s}=q,{h,ancho,alto,vel,curva,pivote,pendiente}=e;
 const base=local(e,q.ancla);
 q.anclado=!q.cruzando&&e.continua&&!!q.d.rotacion;
 if(!q.cruzando){
   q.x=base.x;q.z=base.z;q.yaw=base.yaw;
   q.talon=-retardo(q.z/alto,e.correr,pendiente);
   q.vuelo=0;
   return;
 }
 const u=sat(q.progreso/q.duracion),r=e.correr;
 const descenso=entre(-pendiente,.16,.54)*r;
 const cerca=(q.duracion-q.progreso)/e.frecuencia;
 const final=e.andando&&!q.cierre;
 const tipo=max(pivote,q.giro*(1-u));
 const orientar=limitar(curva*(min(cerca,.20)+.073),1.02);
 const giro=final&&e.pedido*orientar>0?limitar(orientar,abs(e.pedido)):orientar;
 const sX=(final?e.anchoPaso:.096)*s*ancho;
 const predice=final?min(.38,cerca+min(.335,e.frente*alto/max(.06,vel))):0;
 const metaX=sX*cos(giro)+e.deriva*predice*(1-.64*e.diagonal);
 const metaZ=-sX*sin(giro)-e.empuje*predice*(1-.31*e.diagonal)+(final?0:s*.033*alto);
 const metaA=giro-s*.077;
 const normal=(1-.92*tipo)*entre(e.frontal,.17,1.04)*(q.inicial?.32:q.cierre?0:1);
 const salida=unir(.192,.16-.011*entre(vel,3.65,4.2),r);
 const ritmo=entre(u,salida*normal,1-.065*normal);
 const alza=sin(PI*u)**2;
 let x=unir(base.x,metaX,ritmo)+s*ancho*alza*(.011+.028*tipo);
 let z=unir(base.z,metaZ,ritmo);
 const guia=unir(avanceMarcha(u)*min(1.08,e.largo/1.49),avanceCarrera(u)*min(1.06,e.largo/2.75),r);
 const mezcla=normal*entre(u,salida,unir(.264,.43,r))*entre(u,unir(1.02,.975,r),unir(.94,.908,r));
 const meta=(guia-e.desplazamiento)*alto;
 z=unir(z,meta,mezcla);
 if(u>=salida&&u<.44&&r<1){
    const escala=min(1.08,e.largo/1.49)*alto;
    const paso=avanceMarcha(u)-avanceMarcha(salida)-1.49*q.duracion*(u-salida);
    z=unir(z,base.z+paso*escala,normal*(1-r)*entre(u,.44,salida));
 }
 // Si la cadera ya gira deprisa y el pie libre ha quedado atrás,
 // orientar la puntera desde el despegue para recibir la carga en el
 // nuevo rumbo. Se conserva el tope de velocidad angular del calzado.
 const abrePaso=entre(abs(curva),3.7,4.9)*entre(e.muros[0]?.d??1,.414,.66)*entre(-Math.sign(curva)*base.yaw,.23,.55);
 const yaw=base.yaw+angulo(metaA-base.yaw)*entre(u,salida*(1-.66*abrePaso),.918);
 // En una carrera paralela a la pared la cadera deja atrás una
 // bota todavía en carga. Recuperar la anchura del paso a lo largo
 // del vuelo, sin saltar de costado nada más levantar la punta.
 const abrir=1-r*entre(vel,1.8,2.4)*entre(u,.348,salida*normal);
 x=unir(x,s*max(.063*ancho,s*x),abrir);
 if(u>.3&&u<.95)x+=s*tipo*.014*sin(PI*(u-.3)/.65);
 z=limitar(z,unir(.537,.700,r)*alto);
 if(r>0&&tipo>.03){
    // Acortar la recuperación de la pierna al girar sin tocar el apoyo.
    z=blando(z,(.698-.203*entre(tipo,.03,.43))*alto,.081);
 }
 if(u>.60){
    const extension=unir(.356+.039*normal,.272,r)+e.desplazamiento-.052*tipo-.037*descenso;
    z=-blando(-z,extension*alto,.032);
    // La retirada del pie antes del apoyo iguala su velocidad a la
    // del suelo. Con poco espacio manda el destino de giro o frenada.
    const espacio=entre(e.muros[0]?.d??1,.417,.8)*entre(normal,.74,1);
    const recobro=entre(u,.700+.053*r,.817+.072*r)*espacio*entre(abs(e.giro),1.2,.25);
    const asiento=unir(.264*min(1.08,e.largo/1.49),.218-.012*entre(vel,3.55,4.2),r);
    const libre=max(0,.888+.082*r-u);
    const ajuste=libre*libre*(44-20*r)/(1+(19-8*r)*libre);
    const meta=-asiento+e.largo*q.duracion*(u-1+ajuste)-e.desplazamiento;
    z=unir(z,meta*alto,recobro);
 }
 // La última parte del vuelo amortigua cambios de objetivo por una reversa.
 if(!q.enAire){Object.assign(q.antes,{X:base.X,Z:base.Z,a:base.a});q.vuelo=0}
 for(const n of e.muros)[x,z]=preverPunta(n,q,x,z,yaw);
 const ant=local(e,q.antes);
 // En la recogida de carrera el tobillo ya va alto y la rodilla
 // amplifica un tirón del pie. Reservar la extensión para la llegada.
 const control=r*entre(vel,2.38,3.54)*entre(u,.21,.37)*entre(u,.715,.525)
    *entre(abs(e.giro),.57,2.34)*entre(e.muros[0]?.d??1,.41,.62);
 const tope=(1.87+1.91*vel+.52*tipo+.26*normal*(1-r)-2.36*control)*h;
 const acompana=entre(s*base.x,.073,-.015)*entre(u,.222,0);
 const alcance=tope*(1-max(.46*entre(u,.45,.21)*(1-r),.55*acompana));
 // Al dejar el apoyo se gana velocidad sobre el recorrido libre.
 // El giro redistribuye la carga y necesita otra trayectoria.
 const distanciaLibre=hypot(q.antes.X-q.ancla.X,q.antes.Z-q.ancla.Z);
 const arranque=h*sqrt((1.32+.18*vel)**2+(125+44*vel)*distanciaLibre);
 const recoge=entre(normal,.48,.89)*entre(u,.47,salida);
 const limite=unir(alcance,min(alcance,arranque),recoge);
 const distancia=hypot(x-ant.x,z-ant.z);
 const f=(distancia>limite?limite/distancia:1)*(1-.55*entre(tipo,.15,.65)*entre(u,.84,1));
 q.x=unir(ant.x,x,f);q.z=unir(ant.z,z,f);
 q.yaw=ant.yaw+limitar(angulo(yaw-ant.yaw),h*12.3);
 const arco=min(.071,.018+.24*hypot(base.x-metaX,base.z-metaZ)+.025*abs(giro));
 const terreno=1-.53*entre(abs(pendiente),.09,.55);
 const tono=unir(talonMarcha(u),talonCarrera(u),r)*g*normal*terreno;
 // El firme que queda por detrás en una bajada ya recoge la caña.
 // Recortar el talonazo y preparar antes el apoyo del pie delantero.
 const recogida=1-.71*descenso*entre(u,.78,.50);
 const gap=unir(libreMarcha(u),libreCarrera(u+.009*entre(vel,3.65,4.2)*entre(u,.26,.18))*(.58+.42*entre(vel,2.38,4.2))*recogida,r);
 const sigue=retardo(q.z/alto,r,pendiente)*entre(u,.76,.52);
 const anguloPrevio=q.talon;
 const giroPie=sigue>.14&&tono<-.19?blando(tono,-sigue,.11):sigue>0?min(tono,-sigue):tono;
 q.talon+=limitar(giroPie-q.talon,h*12.7);
 // En vuelo la planta ha de superar el terreno con todo el zapato.
 // Compensar el cambio del punto más bajo al bascular de punta a talón.
 const pasoPlano=.017*sat(1-.276*abs(sin(q.talon))/.068)**2*entre(u,.49,.629)*entre(u,.86+.084*r,.776+.095*r);
 const deseado=unir(arco*alza,gap+pasoPlano,normal)+(.073*max(0,pendiente)+.018*abs(pendiente))*alza*entre(u,salida,.37)*entre(u,.925,.77);
 // La zancada que ya se inició no puede perder su elevación de golpe
 // si el avance de la cápsula queda cortado por un obstáculo.
 const maximo=unir(2.18,3.18,r)*h;
 q.vuelo=u>.31&&u<.79?max(deseado,q.vuelo-maximo):deseado;
 // Durante los dos extremos de una pisada el centro del tobillo se
 // desplaza, pero la punta o el tacón mantienen su coordenada mundial.
 // Si al girar la puntera quedó casi dirigida contra el muro,
 // anticipar el relevo para que la caña no invada ese plano.
 const apurado=abs(base.yaw)>.58&&e.muros.some(n=>
    n.d+n.x*base.x+n.z*base.z-.184*(n.x*sin(base.yaw)+n.z*cos(base.yaw))<.063);
 const descarga=apurado||base.z/alto>.496-.102*pivote||s*base.x<-.008&&(pivote>.12||e.muros[0]?.d<.4);
 const retener=u<=salida&&(!descarga||otro.cruzando&&otro.vuelo>.001)
      &&(normal>.84||q.solapa&&q.progreso<.078);
 const doble=vel<1.78&&otro.cruzando&&otro.vuelo>.001;
 if(q.origen&&(retener||u<.237&&q.vuelo<.0026&&(!descarga||doble))){
   q.x=base.x;q.z=base.z;q.yaw=base.yaw;q.vuelo=0;
   // Una primera muestra aún no dispone de plano de apoyo en la calle.
   q.anclado=e.continua&&!!q.d.rotacion;
 }else q.origen=false;
 // El paso largo de carrera concluye sobre el talón al frenar. Evitar
 // arrastrar una fase de vuelo doble dentro de la marcha lenta.
 if(q.enAire&&u>.58&&e.vel<2.39&&e.andando&&otro.cruzando&&!otro.asienta){
   const recibir=entre(u,.58,.725)*entre(e.vel,2.39,1.71);
   if(r>.08&&e.gx*e.vx+e.gz*e.vz<-.7)q.vuelo*=1-recibir;
 }
 if(e.choque>0&&u>.55){
    q.vuelo*=1-e.choque*entre(u,.55,.69);
    if(q.vuelo<.000001&&u>.65)q.asienta=true;
 }
 if(q.asienta){
   if(anguloPrevio*q.talon<0||abs(anguloPrevio)<abs(q.talon))q.talon=anguloPrevio*.72;
   q.x=ant.x;q.z=ant.z;q.yaw=ant.yaw;q.vuelo=0;q.anclado=true;
 }else if(u>.705&&q.vuelo<.0014){q.asienta=true;q.vuelo=0}
 if(q.llega){
    q.talon=0;q.vuelo=0;q.cruzando=false;q.llega=false;
 }
}

// Mantener la suela separada durante un traslado rasante. Para el giro
// se estima el barrido de un punto a 139 mm del centro. Al corregir un
// pie cerca del otro o de un muro, se comprueba de nuevo el recorrido.
function elevarEnTraslado(e,q){
 const ant=q.antes,h=e.h;
 if(q.cruzando&&!q.anclado&&!q.asienta&&q.vuelo<.006){
    const deriva=hypot(q.x-ant.x,q.z-ant.z)+.139*abs(angulo(q.yaw-ant.yaw));
    const margen=min(.006,.010*deriva/max(.004,h))*(.27+.73*entre(q.progreso/q.duracion,0.888,0.801));
    q.vuelo=max(q.vuelo,margen);
 }
}

// Durante un viraje, proteger el espacio ocupado por la huella inmóvil.
// Proyectar ambas elipses de la suela sobre varias normales del plano y
// buscar la menor apertura de piernas que despeja una de ellas.
const normales=[0,.28,-.28,.6,-.6,1,-1,1.35,-1.35];
function rodear(e,pies) {
 const [a,b]=pies;
 const libre=q=>q.enAire&&!q.anclado||q.cruzando&&!q.anclado&&q.vuelo>.001;
 if(!libre(a)&&!libre(b))return;
 const q=libre(a)&&(!libre(b)||a.vuelo>b.vuelo)?a:b;
 const otro=q===a?b:a;
 const s=q.s,ax=e.ancho,az=e.alto;
 const x=s*otro.x/ax;
 if(x<-.145&&s*q.x/ax>.079)return;
 const co=cos(otro.yaw),so=sin(otro.yaw),cq=cos(q.yaw),sq=sin(q.yaw);
 const dx=.046*s*(sq-so);
 const dz=(otro.z-q.z)/az+.046*(cq-co);
 const abre=entre(abs(dz),.52,.245)*entre(abs(dz),.10,.23);
 const acerca=max(0,-s*(e.lateral+e.giro*otro.z));
 const anticipa=abre*min(.083,.121*acerca)*e.pivote;
 const recodo=.177*entre(x+.157*acerca,-.148,.057)*entre(acerca,.12,.43)*
    entre(abs(dz),.54,.29)*entre(e.vel,.78,.18);
 let margen=Infinity;
 for(const k of normales){
    const radioO=hypot(.068*(s*co-k*so),.14*(s*so+k*co));
    const radioQ=hypot(.068*(s*cq-k*sq),.14*(s*sq+k*cq));
    margen=min(margen,radioO+radioQ+dx+k*dz+(.064+.034*e.pivote)*abs(k)+.012);
 }
 // Al invertir la marcha, la diferencia de radios de giro puede
 // cerrar los dos pies más deprisa de lo que abre uno en línea recta.
 const barrido=max(0,s*e.giro*(q.z-otro.z));
 const reserva=entre(barrido,.98,2.12)*entre(abs(dz),.89,.52);
 const minimo=max(recodo,x+max(.041+.055*reserva,margen)+anticipa);
 // La apertura se prepara en el aire. Limitarla a partir de la posición
 // mundial de la bota en el instante anterior evita un salto de costado
 // cuando el pie que carga el peso rebasa la vertical al girar.
 const limite=s*q.antes.x+max(2.08+1.53*e.vel,min(3.35,barrido+.64*reserva))*e.h;
 q.x=s*max(q.x*s,min(.365*ax,minimo*ax,limite));
}

// Rodadura rígida alrededor del extremo de la suela. El anclaje plano y el
// despeje de la punta se conservan por separado durante el despegue del talón.
function rodar(e,raiz,q,suelo,bordesSuela) {
 const pie=q.p.pie,{d,talon,vuelo}=q,ax=e.ancho,az=e.alto;
 d.despeje=vuelo;d.fase=q.fase;d.rodando=abs(talon)>.00001;
 d.bisagra=0;
 if(!q.anclado||ax!==az)q.testigoPlano=d.testigoMundo;
 if(!d.rodando){
   d.testigoMundo=q.testigoPlano;
   return;
 }
 const bisagra=d.bisagra=talon>0?.092:-.184;
 q.bisagra.set(0,0,bisagra).applyQuaternion(pie.quaternion);
 pie.quaternion.multiply(q.rodamiento.setFromAxisAngle(derecha,talon));
 q.desplazado.set(0,0,bisagra).applyQuaternion(pie.quaternion);
 q.bisagra.sub(q.desplazado);
 const x=q.x+ax*q.bisagra.x,z=q.z+az*q.bisagra.z;
 const y=suelo(x,z);
 let alza=0;
 for(const v of d.contorno){
    const p=q.desplazado.copy(v).applyQuaternion(pie.quaternion);
    alza=max(alza,suelo(x+p.x*ax,z+p.z*az)-y-p.y*az);
 }
 d.testigo=d.testigoMundo=null;
 if(vuelo<.025)alza=bordesSuela(d,raiz,e.co,e.si,x,z,y,ax,az,suelo,pie,alza);
 pie.position.set(x/ax,(y+alza)/az+vuelo,z/az);
 if(d.testigo){
   const [u,h,w]=d.testigo;
   d.testigoMundo=[e.X+(x+u)*e.co+(z+w)*e.si,raiz.position.y+y+alza+h,e.Z+(z+w)*e.co-(x+u)*e.si];
 }
 d.vuelo=max(vuelo,abs(talon)*.087);d.plantado=false;
}

// Dos segmentos de 401 mm. El eje de flexión sigue en parte al pie que
// gira, sin retorcer la rótula hacia el lado opuesto del avance.
const eje=vector(),polo=vector(),rodilla=vector(),distal=vector(),orienta=new Quaternion();
const normalPared=vector(),ejeGiro=vector();
function pierna(e,q,x,y,z,rumbo) {
 const {superior,bajo}=q.p;
 superior.position.set(x,y,z);
 eje.subVectors(q.tobillo,superior.position);
 const radio=sqrt(max(0,L*L-eje.lengthSq()*.25));
 rodilla.copy(eje).multiplyScalar(.5);
 eje.normalize();
 polo.set(-sin(rumbo),0,-cos(rumbo));
 const fondo=eje.dot(polo);
 polo.addScaledVector(eje,-fondo);
 // Al recoger el pie en la cuesta, el eje cadera-tobillo puede quedar
 // casi paralelo a la marcha. El plano sagital conserva la dirección de
 // la rótula sin lanzarla hacia el costado al pasar el pie por detrás.
 if(-eje.y<.95){
   ejeGiro.set(cos(rumbo),0,-sin(rumbo)).cross(eje);
   polo.lerp(ejeGiro,entre(-eje.y,.95,.56)*entre(abs(fondo),.18,.54));
 }
 polo.normalize();
 // En un choque lateral el talón puede estar libre y la rodilla
 // alcanzar el muro. Elegir otra dirección de flexión sobre la misma
 // circunferencia de soluciones del fémur y la tibia.
 const previo=e.continua?q.desvio||0:0;
 let ajuste=0;
 for(const n of e.costados){
    const lateral=normalPared.set(n.x*e.ancho,0,n.z*e.alto);
    const centro=n.d+lateral.dot(superior.position)+lateral.dot(rodilla);
    const luz=centro+radio*lateral.dot(polo)-.074*max(e.alto,e.ancho);
    if(luz>.053)continue;
    lateral.addScaledVector(eje,-eje.dot(lateral));
    const brazo=radio*lateral.length();
    if(brazo<.004)continue;
    lateral.normalize();
    const anterior=lateral.dot(polo);
    const giro=min(.995,anterior-blando(luz,0,.053)/brazo);
    if(giro<=anterior)continue;
    // Las dos soluciones se juntan frente a la pared. Mantener el lado
    // elegido en el cuadro anterior hasta que la pierna recupere su arco.
    const centroAngular=atan2(eje.dot(ejeGiro.crossVectors(polo,lateral)),anterior);
    const arco=Math.acos(max(-1,giro));
    const a=angulo(centroAngular-arco),b=angulo(centroAngular+arco);
    // Antes de la primera flexión, prever por dónde quedará la pared.
    // Una vez elegido el lado se conserva la continuidad de la rótula.
    const prevision=limitar(n.x-.16*e.giro*n.z,1);
    const lado=previo+.35*prevision*entre(abs(previo),.52,0);
    const mejor=abs(a-lado)<abs(b-lado)?a:b;
    if(abs(mejor)>abs(ajuste))ajuste=mejor;
 }
 q.desvio=e.continua?previo+limitar(ajuste-previo,e.h*(10.7+3.1*e.vel)):ajuste;
 if(q.desvio)polo.applyAxisAngle(eje,q.desvio);
 rodilla.addScaledVector(polo,radio);
 bajo.position.copy(superior.position).add(rodilla);
 orienta.setFromAxisAngle(vertical,rumbo);
 superior.quaternion.setFromUnitVectors(abajo,rodilla.normalize()).multiply(orienta);
 bajo.quaternion.setFromUnitVectors(abajo,distal.subVectors(q.tobillo,bajo.position).normalize()).multiply(orienta);
}

// El giro del hombro mantiene las manos dentro del espacio libre incluso
// si la pared corta el arco habitual del brazo durante un paso.
const palma=vector();
function recoger(e,superior,bajo,s,t){
 for(const n of e.costados){
   if(n.d>.79)continue;
   const co=cos(t.rotation.y),si=sin(t.rotation.y);
   const nx=n.x*co-n.z*si,nz=n.x*si+n.z*co;
   for(let i=0;i<3;i++){
     palma.set(0,-.287,-.008).applyQuaternion(bajo.quaternion).add(bajo.position)
        .applyQuaternion(superior.quaternion).add(superior.position).applyQuaternion(t.quaternion).add(t.position);
     const carencia=.096-(n.d+n.x*palma.x+n.z*palma.z);
     if(carencia<.001)break;
     superior.rotation.z=s*min(.43,max(.036,s*(superior.rotation.z+nx*carencia*1.83)));
     superior.rotation.x+=limitar(-nz*carencia*1.86,.34);
   }
 }
}
function cuerpo(e,pies,t,h,br,falda,respira,inicio,ramal,id) {
 const {fase,correr:r,impulso:ir,pendiente,co,si,curva,pivote,vel,gx,gz}=e;
 const f=TAU*fase,paso=sin(f),onda=cos(f+.17);
 const abertura=pies[1].p.pie.position.z-pies[0].p.pie.position.z;
 const equilibrio=limitar(abertura/(.68+.19*r),1);
 const corregir=max(entre(abs(equilibrio-onda),.13,.77),.74*pivote);
 const objetivo=unir(onda,equilibrio,corregir*(.86+.12*entre(pivote,.015,.45)));
 const brazada=e.brazada=e.continua?e.brazada+limitar(objetivo-e.brazada,e.h*(8.1+2.65*r)):objetivo;
 const tension=max(ir,.51*abs(equilibrio))*(1-.29*pivote);
 const curvaL=limitar((gx*co-gz*si)*.014,.117);
 const lateral=e.inclina=e.continua?amortiguar(e.inclina,curvaL,e.h,26):curvaL;
 const curvaZ=limitar((-gx*si-gz*co)*.022,.123);
 const longitudinal=e.avance=e.continua?amortiguar(e.avance,curvaZ,e.h,30):curvaZ;
 const meta=limitar(e.pedido,.72);
 const mira=e.mirada=e.continua?amortiguar(e.mirada,meta,e.h,16):meta;
 const inclina=limitar(curva*.037,.19);
 const libertad=entre(e.costados[0]?.d??1,.335,.642);
 const cadera=unir(.098*cos(f-.203),.078*cos(f+2.648),r);
 const naturalCadera=-tension*unir((.098+.012*r)*cos(f+.13),cadera,entre(vel,.74,1.3)*(1-pivote)*libertad)-inclina*.74;
 // Acompañar el apoyo que aún apunta hacia el tramo anterior. La
 // pelvis cede primero y se libera cuando sale la punta de la bota.
 let carga=0;
 for(const q of pies){
   const relativo=angulo(q.yaw-naturalCadera);
   carga+=Math.sign(relativo)*max(0,abs(relativo)-.70)*entre(q.vuelo,.042,0);
 }
 const inclinacion=limitar(.63*carga,.332);
 const cede=e.cede=e.continua?amortiguar(e.cede,inclinacion,e.h,32):0;
 const giroCadera=naturalCadera+cede;
 const desnivel=-.007*tension*sin(f-.11);
 const x=-tension*e.balance*(.027-.013*r)*sin(f-.05-.19*r)+.106*lateral+.028*e.apartaX;
 const z=-.011*ir-.095*longitudinal+.005*tension*sin(2*f-.85)+.022*e.apartaZ;
 const inferior=unir(.849-.020*cos(2*f+.12),.864-.036*cos(2*f-1.42)-.016*entre(vel,3.54,4.2),r);
 let y=unir(.88+.002*respira,inferior,ir)-.105*abs(pendiente)-.024*pivote-.079*abs(longitudinal);
 // Preparar el cambio de cota antes de que agote la extensión de rodilla.
 // Al girar sobre una cuesta el desnivel pasa de un pie al otro.
 y-=(.49+.30*cos(2*f+.83))*e.bajada*ir;
 y-=min(.149,.175*abs(e.peralte)+.029*e.ladera)*max(e.diagonal,.38*ir);
 let limite=Infinity;
 for(const q of pies){
    const pie=q.p.pie,s=q.s;
    const a=q.tobillo.set(0,.087,0).applyQuaternion(pie.quaternion).add(pie.position);
    q.cx=x+.096*s*cos(giroCadera);q.cz=z-.096*s*sin(giroCadera);q.cy=s*desnivel;
    limite=min(limite,a.y-q.cy+sqrt(max(.025,(2*L-.001)**2-(a.x-q.cx)**2-(a.z-q.cz)**2)));
 }
 y=blando(e.alturaRecta??y,limite,.033+.014*r+.017*pivote);
 if(e.continua&&e.altura!==undefined){
    const subida=(.78+.54*r-.21*e.ladera)*e.h,bajada=(.91+.54*r-.32*e.ladera)*e.h;
    const deseo=e.Y+e.altura+max(-bajada,min(subida,y-e.altura));
    const objetivo=(deseo-e.mundoY)/e.h;
    // Acelerar en altura absoluta para que la entrada de una curva de
    // nivel o el despegue de la punta no sacudan la mirada.
    const delta=limitar((objetivo-e.velY)*(1-exp(-85*e.h)),e.h*(18+11*r));
    y=min(limite,e.mundoY+(e.velY+delta)*e.h-e.Y);
    e.velY=limitar((y+e.Y-e.mundoY)/e.h,1.52+max(0,abs(e.ascenso)-1.05));
 }else e.velY=0;
 e.altura=y;e.mundoY=y+e.Y;
 for(const q of pies){
    pierna(e,q,q.cx,y+q.cy,q.cz,.43*limitar(angulo(q.yaw),.88)+.19*giroCadera-q.s*.023);
 }
 falda(y,pies.map(q=>q.p),tension*paso*.24,ir);
 t.position.set(x,y,z);
 const pitch=-.048-.033*ir-.125*r-.23*pendiente*ir-longitudinal+.102*e.apartaZ;
 // Un brazo libre tarda en seguir al hombro. Durante el giro prevalecen
 // las huellas efectivas, que pueden interrumpir el ciclo de una recta.
 const impulso=entre(vel,.46,1.29)*(1-pivote)*(1-entre(abs(e.curva),.8,2.4));
 const acompasa=libertad*(e.acompasa=e.continua?amortiguar(e.acompasa,impulso,e.h,impulso>e.acompasa?9.8:15):impulso);
 const torso=.67*brazada+.33*cos(f-.03);
 const torsion=(ramal?.78:1)*tension*unir((.113+.038*r)*torso,(.052+.099*r)*cos(f+.523),acompasa);
 const abierto=entre(abs(abertura),.17,.392)*entre(vel,.91,.05);
 const pecho=torsion+(inclina*.8+.105*mira)*(1-.68*abierto);
 // El tórax compensa con cierto retraso la traslación de pelvis. Al correr
 // aumentan el balance de hombros y la estabilización voluntaria de la mirada.
 const roll=tension*(.024+.016*r)*cos(f+.70-.76*r)-lateral+.004*respira-.086*e.apartaX;
 t.rotation.set(pitch,pecho,roll);
 h.rotation.set(-pitch*.73+.018*respira+.013*ir*cos(2*f+.22),
    -.69*torsion+.36*mira+.51*inclina+.095*sin(e.t*.72+inicio)*(1-ir),
    -.76*roll+.008*respira);
 for(const {s,superior,bajo} of br){
    const toma=ramal&&s===-1,baston=id==='sancha'&&s===1;
    const b=s*brazada*tension*e.brazo;
    const natural=acompasa*(!toma&&!baston?1:0);
    const lateral=s*tension*e.brazo;
    // Al cambiar de dirección, se frena la mano
    // mientras la pierna del mismo lado aún soporta el peso.
    const frenada=.255*r*entre(-cos(f+1.305*r)*brazada,-.205,.110);
    const libre=lateral*cos(f-.016+1.341*r-frenada);
    const codo=lateral*cos(f-.358+1.825*r-1.42*frenada);
    const hombro=unir(b*(.008+.004*r),lateral*(.004+.005*r)*cos(f+.49),natural);
    superior.position.set(s*.184,.369+.007*abs(b),-hombro);
    const flexion=.019*respira+unir(.376+.177*b+1.17*r,.515+(.201+.152*r)*codo+1.286*r+(.027+.055*r)*cos(2*f+1.16),natural);
    const a=.013*respira+unir(-.154-.42*r+(.313+.125*r)*b-.77*pitch,-.066-.315*r+(.174+.27*r)*libre-.88*pitch,natural);
    const az=unir(.142+.044*ir+(toma?.24:0)+.054*r*(1-b),.125+.056*libre+.011*r,natural);
    superior.rotation.set(toma?-.28:baston?.09:a,0,s*az);
    bajo.rotation.set(toma?.53:baston?.43:flexion,toma?0:.34*s*r,0);
    if(!toma&&!baston&&e.costados.length)recoger(e,superior,bajo,s,t);
 }
 Object.assign(e.publico,{fase,ir:e.ir,correr:r,impulso:ir,giro:-curva,lateral:e.lateral,pendiente,
    paso,balanceo:brazada,rotacionPelvis:giroCadera,cargaLateral:desnivel,aceleracion:longitudinal});
}

export function locomocion(raiz,id,t,h,br,ps,falda,alto,ancho,soporte,separarBotas,bordesSuela) {
 const [ritmo,brazo,balance,primero]=perfiles[id]||perfiles.vecino;
 const publico=raiz.userData.movimiento={fase:0,ir:0,correr:0,impulso:0,pendiente:0,lateral:0,giro:0};
 const muros=[],costados=[];
 Object.assign(publico,{muros,costados});
 const e={alto,ancho,ritmo,brazo,balance,primero,publico,muros,costados};
 const pies=ps.map(pieNuevo);
 for(const q of pies)q.colocar=()=>{
    const suelo=q.recta??e.suelo;
    if(q.separar&&!q.recta)elevarEnTraslado(e,q);
    if(q.recta){q.anclado=false;q.talon=0}
    soporte(raiz,q.p.pie,e.t,e.vel,suelo,q.x,q.z,q.vuelo,q.yaw,ancho,alto,q);
    rodar(e,raiz,q,suelo,bordesSuela);
 };
 return (tiempo,v,ramal,suelo,inicio)=>{
    // Tomar o soltar el ramal puede producir un nuevo dibujo en el
    // mismo instante. La interpolación del brazo vive en ramal.js.
    if(tiempo===e.t&&e.X===raiz.position.x&&e.Z===raiz.position.z&&
       e.Y===raiz.position.y/alto&&e.a===raiz.rotation.y)return;
    preparar(e,raiz,tiempo,v,suelo);
    e.suelo=suelo;
    compas(e,pies);
    e.alturaRecta=undefined;
    for(const q of pies){q.recta=null;vuelo(e,q,q===pies[0]?pies[1]:pies[0])}
    const cerca=abs(pies[0].z-pies[1].z)<.53&&abs(pies[0].x-pies[1].x)<.27;
    if(cerca||abs(e.giro)>.08||e.pivote>.02)rodear(e,pies);
    for(const q of pies)elevarEnTraslado(e,q);
    suelo.escalera?.(e,raiz,pies);
    for(const q of pies){
       // El pie que ha recibido el peso deja de participar como pie
       // libre en la separación de botas, aunque siga rodando.
       q.traslada=q.enAire||q.cruzando;
       if(q.anclado)q.enAire=false;
       q.colocar();
       for(const n of e.muros)comprobarPunta(e,n,q);
    }
    if(cerca||abs(e.giro)>.08||e.pivote>.02)separarBotas(raiz,pies,tiempo,e.vel,suelo);
    for(const q of pies)if(q.traslada){
        if(q.separar)for(const n of e.muros)comprobarPunta(e,n,q);
        mundo(e,q);
        const b=q.cruzando?q.antes:q.ancla;
        b.X=q.X;b.Z=q.Z;b.a=q.a;
    }
    cuerpo(e,pies,t,h,br,falda,sin(tiempo*2.35+inicio),inicio,ramal,id);
    raiz.userData.ciclo=e.fase;
 };
}
