/**
 * El peso del agua · Compañía de arrieros
 * Formas provisionales originales para comprobar lectura, escala y movimiento.
 * Metros, Y arriba. Los personajes miran a -Z y el origen cae entre ambos pies.
 * Se agrupa la geometría por hueso con colores de vértice, sin mapas externos.
 */
import * as T from 'three';
import {locomocion} from './locomocion.js';
import {height as cotaMDT,extendida} from './geo.js';
import {bordeApoyo,bordeCells,bordeFaces,bordeVertices} from './borde.js';
import sombras from './oclusionFiguras.json' with {type:'json'};

// Mismas diagonales y misma precisión que PlaneGeometry de paisaje.js.
// Rejilla central de 0,50 m con suelo PNOA LiDAR 2025 y respaldo MDT05.
// La matriz exterior mantiene el paso de 5 m del MDT05.
const centro = new Float32Array(611*611);
for(let f=0;f<=610;f++) for(let c=0;c<=610;c++) centro[f*611+c]=cotaMDT([c/2-152.5,152.5-f/2]);
function nodoMalla(c,f){return Math.fround(cotaMDT([c*5-747.5,747.5-f*5]));}
export function sueloVisual([este,norte]) {
    // Los tramos detallados de Barbacana y El Salvador tienen caras propias.
    const borde=bordeApoyo(este,norte);
    if(borde!==undefined)return borde;
    const cerca= Math.abs(este)<=152.5 && Math.abs(norte)<=152.5;
    if(!cerca&&extendida)return cotaMDT([este,norte]);
    const c=cerca?2*(este+152.5):Math.max(0,Math.min(299,(este+747.5)/5));
    const f=cerca?2*(152.5-norte):Math.max(0,Math.min(299,(747.5-norte)/5));
    const x=Math.min(cerca?609:298,c|0), z=Math.min(cerca?609:298,f|0);
    const u=c-x,v=f-z,i=z*611+x;
    const b=cerca?centro[i+611]:nodoMalla(x,z+1);
    const d=cerca?centro[i+1]:nodoMalla(x+1,z);
    if(u+v<=1) return (cerca?centro[i]:nodoMalla(x,z))*(1-u-v)+b*v+d*u;
    return (cerca?centro[i+612]:nodoMalla(x+1,z+1))*(u+v-1)+b*(1-u)+d*(1-v);
}

const {sin, cos, PI, hypot, min, max, abs, atan2} = Math;
const TAU = 2*PI, sat = x => max(0,min(1,x)), mix = (a,b,t) => a+(b-a)*t;
const idDe = n => String(n).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
const metal = 0xc49447, luz = 0xffda84, cuero = 0x683c29, pespunte = 0xa96033, suela = 0x362621;
const crudo = 0xe7d8b8, tinta = 0x322122, piedra = 0xa69b88, hierro = 0x504843;
const nogal = 0x795036, roble = 0xaa7544, haya = 0xc48e57, albero = 0xce994c;
const mate = new T.MeshStandardMaterial({vertexColors:true, roughness:0.91});
mate.name = 'Ficción · paño, piel, madera y metal mate';
const cubo = new T.BoxGeometry(1,1,1);
const bolas = new Map(), colores = new Map();
const color = c => {
    if(!colores.has(c)) colores.set(c,new T.Color(c));
    return colores.get(c);
};
const v3 = (x=0,y=0,z=0) => new T.Vector3(x,y,z);
function grupo(padre,nombre,x=0,y=0,z=0) {
    const o = new T.Group(); o.name = nombre;
    o.position.set(x,y,z); if(padre) padre.add(o);
    return o;
}
function articulacion(padre,nombre,x,y,z) {
    const o = new T.Object3D(); o.name = nombre;
    o.position.set(x,y,z); padre.add(o);
    return o;
}

// Se conservan las muestras de tintes sólo hasta aplicar el acabado al personaje.
const muestras=new WeakMap();
// Cada lote produce una sola llamada de dibujo. El perfil se traza desde el bajo.
class Lote {
    constructor() {this.xyz=[]; this.rgb=[]; this.tri=[]; this.tintes=[]; this.esferas=[];}
    punto(x,y,z,c,l=1) {
        const col=color(c);
        this.tintes.push(this.codigo||c);
        this.rgb.push(col.r*l,col.g*l,col.b*l);
        return this.xyz.push(x,y,z)/3-1;
    }
    forma(geo,x,y,z,w,h,d,c,rx,ry,rz) {
        const i0=this.xyz.length/3, a=geo.attributes.position, t=v3(), q=new T.Quaternion();
        if(rx||ry||rz) q.setFromEuler(new T.Euler(rx||0,ry||0,rz||0));
        if(geo!==cubo)this.esferas.push([i0,a,q,w,h,d]);
        for(let i=0;i<a.count;i++) {
            t.set(a.getX(i)*w,a.getY(i)*h,a.getZ(i)*d).applyQuaternion(q);
            this.punto(t.x+x,t.y+y,t.z+z,c,1+.11*a.getY(i));
        }
        for(const i of geo.index.array) this.tri.push(i0+i);
    }
    caja(x,y,z,w,h,d,c,rx,ry,rz) {this.forma(cubo,x,y,z,w,h,d,c,rx,ry,rz);}
    bola(x,y,z,w,h,d,c,rx,ry,rz,n=8) {
        if(!bolas.has(n)) bolas.set(n,new T.SphereGeometry(1,n,Math.ceil(n/2)+1));
        this.forma(bolas.get(n),x,y,z,w,h,d,c,rx,ry,rz);
    }
    // A y B son ternas de coordenadas. Las secciones también pueden ser listones.
    barra(A,B,r,c,n=7,R=r) {
        const a=v3(...A), b=v3(...B), u=b.clone().sub(a).normalize();
        const q=new T.Quaternion().setFromUnitVectors(v3(0,1,0),u);
        const t=v3(), ini=this.xyz.length/3;
        for(const p of [a,b]) for(let j=0;j<n;j++){
            const l=p===a?r:R, ang=(j+.5)*TAU/n;
            t.set(l*sin(ang),0,l*cos(ang)).applyQuaternion(q).add(p);
            this.punto(t.x,t.y,t.z,c);
        }
        this.cosido(ini,n);
        this.tapas(ini,ini+n,n);
    }
    cosido(base,n) {
        for(let j=0;j<n;j++) {
            const a=base+j,b=base+(j+1)%n;
            this.tri.push(a,b,b+n,a,b+n,a+n);
        }
    }
    tapas(a,b,n) {
        for(let i=1;i<n-1;i++) this.tri.push(a,a+i+1,a+i,b,b+i,b+i+1);
    }
    // [altura, radioX, radioZ, centroZ, centroX, colorLocal]
    perfil(filas,c,n=14,pliegues=0) {
        const ini=this.xyz.length/3;
        for(let i=0;i<filas.length;i++) {
            const [y,rx,rz,z=0,x=0,tinte=c] = filas[i];
            for(let j=0;j<n;j++){
                const a=j*TAU/n, s=1+pliegues*(j%2?1:-.7);
                this.punto(x+rx*s*sin(a),y,z+rz*s*cos(a),tinte,(.89+.15*i/filas.length)*(j%2?1:1-pliegues*1.7));
            }
            if(i) this.cosido(ini+n*(i-1),n);
        }
        this.tapas(ini,ini+(filas.length-1)*n,n);
    }
    // Anillo orientado. Ejes 0,1,2 corresponden a X, Y, Z.
    aro(x,y,z,rx,ry,r,c,eje=2,n=16) {
        const p=a=>eje===0?[x,y+ry*sin(a),z+rx*cos(a)]:eje===1?[x+rx*cos(a),y,z+ry*sin(a)]:[x+rx*cos(a),y+ry*sin(a),z];
        for(let i=0;i<n;i++) this.barra(p(i*TAU/n),p((i+1)*TAU/n),r,c,5);
    }
    unir(padre,nombre,x=0,y=0,z=0) {
        const g=new T.BufferGeometry();
        g.setAttribute('position',new T.Float32BufferAttribute(this.xyz,3));
        g.setAttribute('color',new T.Float32BufferAttribute(this.rgb,3));
        g.setIndex(this.tri);
        g.computeVertexNormals();
        muestras.set(g,{tintes:this.tintes,esferas:this.esferas});
        const o=new T.Mesh(g,mate);
        o.name=nombre; o.position.set(x,y,z); o.castShadow=true; o.receiveShadow=true;
        padre.add(o);
        return o;
    }
}

// Relleno de una pequeña roseta de hilo. Firma visual de la recua de Martín.
function flor(b,x,y,z,r,c=luz) {
    for(let i=0;i<6;i++) {
        const a=TAU*i/6;
        b.barra([x+r*.23*sin(a),y+r*.23*cos(a),z],[x+r*sin(a),y+r*cos(a),z],r*.14,c,4,r*.08);
    }
    b.bola(x,y,z,r*.21,r*.21,.003,c,0,0,0,6);
}

// Diferencias de talla y tejido, sin atribuciones a personas reales.
const reparto = {
    // altura relativa, anchura, saya, manto, vivo, cabello, tez, tocado, delantal
    elvira: [1,1,0x275360,0x9e3829,0xeca349,0x35211d,0xc8845d,'pañuelo'],
    ines: [.95,1.10,0x884434,0xd39844,0xe8c98e,0x674430,0xd19670,'cofia',crudo],
    domingo: [1.035,1.13,0x637975,0x65533b,0xceb68e,0x91806b,0xc2845f,'gorro',0xc2b190],
    sancha: [.96,.98,0x534947,0x84905b,0xc6b271,0x5c3923,0xad6e4c,'piel'],
    martin: [1.05,1.05,0x7d492c,0x334553,0xd78b3b,0x43251c,0xc0835b,'capirote'],
    yusuf: [1.03,1.03,0x466563,0xb36a31,0xc49b67,0x302427,0xb57350,'gorro',cuero],
    lope: [1.06,1.13,0x582e39,0x412f41,0xc79955,0x8d8170,0xc9916e,'birrete'],
    sol: [1.01,1.06,0x315e51,0x723442,0xd4a55a,0x49332b,0xbe8058,'velo'],
    vecino: [1.02,1.06,0x66614e,0x4d4643,0xaa9163,0x473025,0xad7054,'capirote'],
    vecina: [.975,1,0x52636c,0xa17541,0xc8bc98,0x784c35,0xd9946e,'cofia']
};


// Un solo mapa propio y repetible. R sarga, G mechones, B vellón, A poro.
// Las escalas son locales a cada hueso y viajan con el paño en la flexión.
// El mipmap evita que la trama fina parpadee en la cámara de seguimiento.
const materialesOficio=new Map();
const acabados=new WeakMap(),cambios=new WeakMap();
// Umbral de conmutación recomendado a 6 m horizontales al pivote. A esa
// distancia hasta el morro de la mula ya ha perdido completamente la trama.
export function detalleFiguras(raiz,activo=true) {
    let ficha=cambios.get(raiz);
    if(!ficha){
        ficha={partes:[]};
        raiz.traverse(o=>{if(acabados.has(o))ficha.partes.push(o)});
        cambios.set(raiz,ficha);
    }
    if(ficha.activo===activo)return;
    for(const o of ficha.partes)o.material=activo?acabados.get(o):mate;
    ficha.activo=activo;
}
let tramaComun;
// Combinaciones compartidas por piezas. Cada programa evita las ramas de
// materiales ausentes sin volver a trocear una sola malla.
const familias=[
    [0,1,5,12],                // mano, manga, calzado o carga
    [0,1,2,3,7,15,17],         // prendas, metal y zurrón
    [4,6,7,8,14,16,18],        // rostro, pelo y tocado
    [0,7,9,10,13],             // lana y esquila
    [0,6,7,9,11,13,19,20]      // pelaje, albarda y aparejo
];
function muestrario() {
    const n=256, datos=new Uint8Array(n*n*4);
    let semilla=1300;
    const azar=()=>((semilla=(Math.imul(1664525,semilla)+1013904223)>>>0)/4294967296);
    const celdas=Array.from({length:16*16},()=>[.12+.76*azar(),.12+.76*azar(),azar()]);
    const hilos=Array.from({length:n},()=>azar()-.5);
    for(let j=0;j<n;j++)for(let i=0;i<n;i++) {
        const a=i*TAU/n,b=j*TAU/n;
        const u=(i+1.8*sin(25*b+.83*cos(11*a))+1.3*sin(47*a+8*b))/16;
        const v=(j+1.6*cos(18*a+1.2*sin(9*b))+.94*cos(44*b+11*a))/16;
        let d1=9,d2=9,mecha=0;
        for(let l=(j>>4)-1;l<=(j>>4)+1;l++)for(let k=(i>>4)-1;k<=(i>>4)+1;k++) {
            const [dx,dy,m]=celdas[(l&15)*16+(k&15)];
            const d=(u-k-dx)**2+(v-l-dy)**2;
            if(d<d1){d2=d1;d1=d;mecha=m;}
            else if(d<d2)d2=d;
        }
        const p=4*(i+n*j),grano=azar()-.5;
        const fibra=sin(a*44+sin(b*5)+.4*sin(a*22+b*9));
        const diagonal=cos(27*(a-b)+.75*sin(17*a+21*b));
        datos[p]=255*sat(.5+.21*grano+.103*diagonal+.21*cos(a*64)*sin(b*64)+.16*(hilos[i]+hilos[j]));
        datos[p+1]=255*sat(.5+.22*fibra+.29*hilos[(i+Math.round(3*sin(3*b+sin(7*a))))&255]+.07*sin(8*a+sin(3*b))+.15*grano);
        datos[p+2]=255*sat(.51+.32*(mecha-.5)+.195*sat(4*(d2-d1))-.34*sat(1.7*d1)+.24*grano+.18*sin(16*Math.sqrt(d1)+6*mecha));
        datos[p+3]=255*sat(.5+.55*grano+.19*sin(7*a+cos(6*b))+.083*sin(3*b+sin(11*a)));
    }
    const mapa=new T.DataTexture(datos,n,n,T.RGBAFormat);
    mapa.wrapS=mapa.wrapT=T.RepeatWrapping;
    mapa.magFilter=T.LinearFilter;mapa.minFilter=T.LinearMipmapLinearFilter;
    mapa.generateMipmaps=true;mapa.needsUpdate=true;
    mapa.name='Muestra de sarga, pelo, vellón y poro';
    return mapa;
}

function paños(tipos) {
    const familia=familias.findIndex(lista=>tipos.every(k=>lista.includes(k)));
    if(familia<0)throw Error('Acabado incompleto de un segmento');
    if(materialesOficio.has(familia))return materialesOficio.get(familia);
    const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.88});
    materialesOficio.set(familia,m);
    const trama=tramaComun??=muestrario();
    m.name='Paño, cuero, piel y lana de la recua';
    m.customProgramCacheKey=()=> 'recua_02_'+familia;
    m.onBeforeCompile=s=>{
        s.uniforms.tramas={value:trama};
        s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>
            attribute vec4 hilo;
            varying vec4 vHilo;
            varying vec3 vSuperficie;`).replace('#include <begin_vertex>',`#include <begin_vertex>
            vHilo=hilo;
            vSuperficie=abs(normal);`);
        s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
            varying vec4 vHilo;
            varying vec3 vSuperficie;
            uniform sampler2D tramas;
            float mancha(vec2 a){return exp(-dot(a,a));}
            // Franja de rombos y pasadas de hilo. u en motivos, v en medios anchos.
            vec3 orla(vec3 base, float u, float v, vec3 oro, int oficio) {
                if(oficio==4)return base;
                float w=clamp(fwidth(v),.03,.86);
                float vivo=1.-smoothstep(.06,.085+.62*w,abs(abs(v)-1.21));
                float fase=abs(2.*fract(u)-1.);
                float rombo=fase+abs(v);
                if(oficio==1)rombo=max(2.*fase,abs(v)+.513*fase);
                if(oficio==2)rombo=abs(v)+.13*sin(12.56637*u);
                if(oficio==3)rombo=abs(.89+.63*v+.46*(2.*fase-1.));
                float motivo=1.-smoothstep(.105,.155+w,abs(rombo-.89));
                float centro=1.-smoothstep(.11,.23+w,fase+abs(v));
                if(oficio==2)centro=0.;
                if(oficio==3)centro=0.;
                float fuerza=(1.-smoothstep(.31,1.,w))*(.86+.14*cos(u*50.2655));
                if(oficio==2)oro=mix(base,vec3(.973,.682,.333),.74);
                if(oficio==3)oro=mix(base,vec3(.55,.372,.16),.68);
                return mix(base*(1.-.37*(1.-smoothstep(1.2,1.49,abs(v)))),oro,
                    max(vivo,max(motivo,centro))*fuerza);
            }`).replace('#include <color_fragment>',`#include <color_fragment>
            vec3 p=vHilo.xyz;
            int codigo=int(floor(vHilo.w+.5));
            int k=codigo%32, oficio=codigo/32;
            vec2 uv=vec2(p.x+.716*p.z,p.y+.28*p.z-.137*p.x);
            if(k==9||k==10)uv=vec2(p.z+.616*p.x,p.y-.23*p.x-.21*p.z);
            if(k==6)uv.x+=.014*sin(p.y*58.+7.*p.x);
            float escala=k==6?6.7:k==10?2.54:k==12?4.7:5.7;
            vec4 tex=texture2D(tramas,uv*escala)-.5;
            vec3 c=diffuseColor.rgb;
            float brillo=.019,aspereza=.72,relieve=.019;
            if(k==1||k==2||k==3||k==11||k==16) {
                // Prendas. Las pasadas de ocre y el dibujo son una propuesta de arte.
                float mota=.84*tex.r+.21*tex.a;
                float grano=1.+mota;
                if(k==2||k==3||k==16){
                    float an=atan(p.x,p.z*(k==3?1.53:k==2?1.31:.887));
                    float ondula=cos(an*(k==2?16.:13.)+p.y*2.);
                    float hiloFino=sin(an*(k==2?48.:39.)+p.y*6.);
                    if(k==2||k==3){
                        grano*=1.-.145*ondula+.05*hiloFino;
                        c=orla(c,an*(k==2?4.13803:3.81972),(p.y-(k==2?.051:.057))/(k==2?.014:.0175),
                            k==2?vec3(.257,.188,.09):vec3(.643,.316,.089),oficio);
                    } else {
                        if(oficio<2&&p.y>.06)c=orla(c,an*3.18310,(p.y-.081)/.0067,vec3(.794,.471,.173),oficio);
                        grano*=1.-.085*ondula;
                    }
                } else if(k==11) {
                    c=orla(c,10.*(p.z+p.x*.39),(p.y-1.159)/.023,vec3(.58,.334,.11),0);
                    grano*=1.+.055*cos(p.z*91.+p.x*13.);
                }
                c*=grano;aspereza=.89;brillo=.027;relieve=.31*tex.r;
            } else if(k==4){
                // Pómulo, órbita, alas de la nariz, barbilla y arranque del pelo.
                float x=abs(p.x),y=p.y;
                float frente=1.-smoothstep(-.061,-.028,p.z);
                float pomulo=mancha((vec2(x,y)-vec2(.045,-.012))/vec2(.026,.018));
                float orbita=mancha((vec2(x,y)-vec2(.035,.025))/vec2(.025,.013));
                float ojo=mancha((vec2(x,y)-vec2(.035,.020))/vec2(.020,.0069));
                float nariz=mancha((vec2(x,y)-vec2(.010,-.011))/vec2(.006,.004));
                float surco=mancha((vec2(x,y)-vec2(.011,-.000))/vec2(.008,.015));
                float labio=mancha((vec2(x,y)-vec2(.000,-.035))/vec2(.015,.0056));
                float fleco=smoothstep(.027,.071,y+.32*x);
                c*=1.+frente*(.071-.41*orbita-.29*ojo-.43*nariz-.137*surco-.29*labio-.38*fleco);
                c*=vec3(1.+.084*pomulo,1.-.171*pomulo,1.-.115*pomulo);
                float pecas=mancha((vec2(x,y)-vec2(.039,-.002))/.00113)
                    +mancha((vec2(x,y)-vec2(.046,-.007))/.00127)
                    +mancha((vec2(x,y)-vec2(.052,-.001))/.00106);
                c*=1.+.147*tex.a-.316*pecas*frente;
                aspereza=.56;brillo=.025;
            } else if(k==5){
                // Los surcos acompañan la mano y se funden antes de la distancia de juego.
                float u=(p.z+.05-.21*(p.y+.31))/.020;
                float d=2.*abs(fract(u)-.5);
                float zona=(1.-smoothstep(-.317,-.273,p.y))*smoothstep(-.055,-.042,p.z);
                float surco=smoothstep(.56,1.,d)*(1.-smoothstep(.21,.91,fwidth(u)));
                c*=1.+zona*(.11-.43*surco)-.22*smoothstep(-.27,-.239,p.y)+.106*tex.a;
                aspereza=.62;brillo=.024;
            } else if(k==6) {
                c*=1.24+1.36*tex.g+.12*tex.a;
                brillo=.037;aspereza=.47;relieve=.26*tex.g;
            } else if(k==7) {
                c*=1.13+.23*tex.a;
                brillo=.081;aspereza=.31;
            } else if(k==8) {
                float x=p.x-sign(p.x)*.034;
                vec2 iris=vec2(x,p.y-.021);
                float radio=length(iris);
                c=mix(vec3(.103,.047,.025),vec3(.019,.011,.009),smoothstep(.0041,.0058,radio));
                c=mix(vec3(.008,.006,.005),c,smoothstep(.0022,.0033,radio));
                c+=vec3(.71,.77,.81)*mancha((iris-vec2(.0018,.0023))/.00113);
                aspereza=.17;brillo=.04;
            } else if(k==9||k==19){
                vec4 pelo=texture2D(tramas,vec2(p.x-.35*p.z,p.y+.13*p.z)*escala)-.5;
                tex=mix(tex,pelo,smoothstep(.33,.86,vSuperficie.z));
                if(k==19){
                    float hocico=smoothstep(.315,.41,-p.z-.32*p.y);
                    float belfo=mancha(vec2((abs(p.x)-.078)/.034,(p.y+.219)/.029));
                    c*=1.-.29*hocico+.29*smoothstep(-.12,.01,p.y)-.45*belfo;
                    c*=1.-.31*mancha(vec2((abs(p.x)-.115)/.047,(p.y-.018)/.034));
                }
                c*=1.+.72*tex.g+.12*tex.a;
                brillo=.027;aspereza=.59;relieve=.22*tex.g;
            } else if(k==10){
                // Tres proyecciones en el vellón para que el rizo no se estire en las testas.
                vec3 peso=vSuperficie*vSuperficie;
                peso/=max(.001,dot(peso,vec3(1.)));
                vec4 frente=texture2D(tramas,p.xy*escala)-.5;
                vec4 lomo=texture2D(tramas,p.xz*escala)-.5;
                tex=tex*peso.x+frente*peso.z+lomo*peso.y;
                c*=1.+.736*tex.b+.164*tex.a;
                brillo=.026;aspereza=.94;relieve=.68*tex.b;
            } else if(k==12) {
                c*=1.+1.16*tex.r+.41*tex.a+.085*cos(103.*p.x+p.z*53.);
                aspereza=.94;relieve=.35*tex.r;
            } else if(k==13) {
                vec2 resplandor=vec2(abs(p.x)-.093,p.y-.012);
                c+=vec3(.61,.65,.71)*mancha(resplandor/.0042);
                aspereza=.18;brillo=.057;
            } else if(k==14) {
                float labio=abs(.00108*cos(p.x*153.)+p.y+.029);
                c*=.89+.31*(1.-smoothstep(-.034,-.030,p.y))-.36*(1.-smoothstep(.0003,.0013,labio));
                aspereza=.52;brillo=.026;
            } else if(k==15){
                c*=.94-.29*smoothstep(.535,.607,p.y);
                aspereza=.59;brillo=.017;
            } else if(k==18) {
                c*=1.-.38*smoothstep(.019,.025,p.y);
                aspereza=.239;brillo=.031;
            } else if(k==20){
                // Tela recuperada del saco, remendada y gastada sobre la albarda.
                float costura=abs(abs(p.z+.049*p.x-.074)-.175);
                float puntada=smoothstep(.34,.67,.5+.5*cos(429.*p.x));
                c*=1.-(.23+.23*puntada)*(1.-smoothstep(.0022,.0055,costura));
                c*=1.-.29*smoothstep(.213,.282,abs(p.x));
                float roce=.5+.5*sin(p.z*31.+4.71*sin(13.*p.x));
                c*=1.+tex.r+.41*tex.a+.103*roce-.294*smoothstep(.034,.252,abs(p.z-.074));
                aspereza=.93;relieve=.36*tex.r;
            } else {
                if(k==17){
                    vec2 local=vec2(p.x-.12,p.y-.065-.145*(p.x-.12));
                    float orillo=abs(length(local/vec2(.103,.043))-1.);
                    float paso=.5+.5*cos(31.*atan(local.x,.0175-local.y));
                    float puntada=(1.-smoothstep(.018,.051+fwidth(orillo),orillo))*smoothstep(.23,.44,paso);
                    c=mix(c,vec3(.67,.337,.108),.61*puntada);
                }
                c*=1.084+.26*tex.a+.08*tex.g;
                aspereza=.64;relieve=.22*tex.a;
            }
            if((k==8||k==18)&&vHilo.w>float(codigo)){
                float cerrar=(vHilo.w-float(codigo))/.35;
                float borde=.030-.0174*cerrar-.002*cos((abs(p.x)-.034)*183.);
                float curva=p.y-.0175+.0014*cos((abs(p.x)-.034)*181.);
                vec3 piel=vec3(.439,.148,.072)*(p.z/.234);
                piel*=1.-.86*cerrar*(1.-smoothstep(.00037,.00126,abs(curva)));
                c=mix(c,piel,smoothstep(-.00058,.00042,p.y-borde));
                aspereza=mix(aspereza,.54,cerrar);
            }
            // El color de vértice, la oclusión y las normales se conservan
            // también a distancia. La contribución del tejido baja gradualmente.
            float detalle=1.-smoothstep(3.125,4.53,length(vViewPosition));
            diffuseColor.rgb=mix(diffuseColor.rgb,c,detalle);`).replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
            roughnessFactor=mix(.91,aspereza,detalle);`).replace('#include <metalnessmap_fragment>',`#include <metalnessmap_fragment>
            if(k==7)metalnessFactor=.19*detalle;`).replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
            normal=mix(normal,normalize(normal-vec3(dFdx(relieve),dFdy(relieve),0.)),detalle);`)
            .replace('#include <opaque_fragment>',`
            float borde=1.-abs(dot(normal,normalize(vViewPosition)));
            outgoingLight+=detalle*brillo*borde*borde*sqrt(max(diffuseColor.rgb,vec3(.017)));
            #include <opaque_fragment>`);
        s.fragmentShader=s.fragmentShader.replace(/\bk==(\d+)\b/g,
            (condicion,tipo)=>familias[familia].includes(+tipo)?condicion:'false');
    };
    return m;
}

// Un código por superficie, independiente del orden en que se muevan los huesos.
function tejido(c,id,f,n) {
    if(c===metal||c===luz||c===hierro)return 7;
    if(id==='mula') {
        if(c===0x31231f)return 6;
        if(c===0x211c1c)return 13;
        if(c===0x2d5156||c===0x923727)return 11;
        if(c===0xc0a270)return 20;
        if(n==='Testera y cabezada'&&[0x8c5a40,0xb57b50,0xc9b398].includes(c))return 19;
        return c===cuero||c===roble||c===nogal||c===albero?0:9;
    }
    if(id.startsWith('oveja')){
        if(c===0xb7a385||c===0xe8dec9||c===0xe9d5af)return 10;
        if(c===tinta)return 13;
        return c===cuero?0:9;
    }
    if(id.startsWith('saco')) return c===0xdbc38e||c===0xc9a979?12:1;
    if(n==='Saya y bajos')return 2;
    if(c===3)return 3;
    if(n==='Cabeza y tocado'){
        if(c===f[6]||c===0xb57055)return 4;
        if(c===tinta)return 8;
        if(c===f[5])return 6;
        if(c===0x904635)return 14;
        return c===0xe8c6a1?18:16;
    }
    if(c===f[6])return n==='Antebrazo y mano'?5:15;
    if(c===pespunte&&n==='Jubón, manto y cinto')return 17;
    if(c===f[2]||c===f[3]||c===f[4]||c===f[8]&&c!==cuero)return 1;
    return 0;
}
function acabado(raiz,id,f=reparto[id]) {
    const datos=sombras[id];
    if(!datos)return;
    const oclusion=atob(datos),normal=v3();
    const oficio=id==='lope'||id==='sol'?1:id==='ines'||id==='domingo'?2:
        id==='sancha'||id==='yusuf'?3:id==='vecino'||id==='vecina'?4:0;
    let cursor=0;
    raiz.traverseVisible(o=>{
        if(!o.geometry)return;
        const g=o.geometry, {tintes,esferas}=muestras.get(g);
        const {position:p,color:rgb,normal:n}=g.attributes;
        const hilo=new Float32Array(p.count*4),tipos=[];
        // Normal analítica de un elipsoide. Se unifica la costura y los polos.
        for(const [primero,a,q,w,h,d] of esferas)for(let i=0;i<a.count;i++){
            normal.set(a.getX(i)/w,a.getY(i)/h,a.getZ(i)/d).normalize().applyQuaternion(q);
            n.setXYZ(primero+i,normal.x,normal.y,normal.z);
        }
        for(let i=0;i<p.count;i++){
            const x=p.getX(i),y=p.getY(i),z=p.getZ(i),c=tintes[i];
            const tipo=tejido(c,id,f,o.name);
            if(!tipos.includes(tipo))tipos.push(tipo);
            const bajo=tipo===2?-(f.oficio?.bajo??largoFalda(id)):tipo===3?(f.oficio?.vuelo??(id==='lope'?.169:id==='sancha'?.207:.306)):0;
            hilo[4*i]=x;hilo[4*i+1]=y-bajo;hilo[4*i+2]=tipo===8||tipo===18?color(f[6]).g:z;hilo[4*i+3]=tipo+32*oficio;
            const ao=oclusion.charCodeAt(cursor++)/255;
            const intensidad=tipo===7||tipo===8||c===0xe8c6a1?.36:.74;
            let l=(1.174-intensidad*ao)*(1+.245*n.getY(i)+.079*n.getZ(i)**2);
            if(tipo===2||tipo===3){
                const angulo=atan2(x,z*(tipo===2?1.34:1.55));
                l*=1-.126*cos((tipo===2?16:13)*angulo)+min(.13,y-bajo);
                // Las dos filas del vivo bastan para sugerir el hilo en COLOR_0.
                if((oficio<4||f?.oficio?.orla)&&y-bajo>.007&&y-bajo<.024){
                    l*=1+.23*(y-bajo<.019?1:-1)*cos((tipo===2?16:13)*angulo);
                }
            }
            if(tipo===4){
                l*=.852+min(.28,max(0,-z*2.83));
                if(c===0xb57055){
                    const base=color(f[6]);
                    rgb.setXYZ(i,base.r*.935,base.g*.91,base.b*.93);
                    l=1.079;
                }
            }
            if(tipo===5)l*=1.08-.42*sat((y+.275)*30);
            if(tipo===6)l*=1.12;
            if(tipo===8){
                // El brillo del iris tiene también una versión de vértice para GLB.
                const dx=(x-Math.sign(x)*.034-.002)/.0025,dy=(y-.025)/.0023;
                const reflejo=.47*Math.exp(-dx*dx-dy*dy)*sat((-z-.094)*330);
                rgb.setXYZ(i,.035+reflejo,.013+reflejo,.009+reflejo);
            }
            if(tipo===9||tipo===19){
                l*=1.1;
                if(o.name==='Testera y cabezada'){
                    const u=(abs(x)-.122)/.068,v=(y-.018)/.055;
                    l*=1-.36*Math.exp(-u*u-v*v);
                }
                if(o.name==='Oreja')l*=.76+.38*sat(y*5);
            }
            if(tipo===10)l*=(.92+.19*sat((y-.4)*2.1))*(1+.073*sin(83*x+59*z+cos(y*87)));
            // Las sombras en la lana, la piel y el cuero retienen un tinte cálido.
            const calor=(1-n.getY(i))*.045+ao*.083;
            rgb.setXYZ(i,rgb.getX(i)*l*(1+.47*calor),rgb.getY(i)*l*(1-.35*calor),rgb.getZ(i)*l*(1-.76*calor));
        }
        g.setAttribute('hilo',new T.BufferAttribute(hilo,4));
        o.material=paños(tipos);
        acabados.set(o,o.material);
        muestras.delete(g);
    });
    if(cursor!==oclusion.length)throw Error('Revisar el horneado de '+id);
}

function cabeza(tronco,id,ficha) {
    const [,,saya,manto,vivo,pelo,piel,tocado]=ficha;
    const varon=['birrete','gorro','capirote'].includes(tocado);
    const corte=ficha.oficio, punta=corte?.punta??.15;
    const b=new Lote(), e=varon?.089:.083;
    b.perfil([[-.068,.042,.044,-.040],[-.046,.066,.075,-.018],[.002,e,.088,-.010],
        [.057,e*.99,.095,-.005],[.102,e*.87,.087,.007],[.133,.054,.061,.013],[.14,.015,.025,.02]],piel,14);
    b.bola(0,.012,.023,corte?.085:.091,corte?.112:.121,corte?.087:.092,pelo);
    for(const s of [-1,1]) {
        b.bola(s*.083,0,.001,.012,.025,.013,piel,0,0,0,6);
        b.bola(s*.078,.037,-.031,.013,.046,.026,pelo,-.17);
        b.bola(s*.035,.02,-.09,.016,.0058,.0055,0xe8c6a1,0,-s*.34,0,6);
        b.bola(s*.034,.021,-.095,.006,.0068,.004,tinta,0,0,0,6);
        b.bola(s*.037,.035,-.092,.022,.0042,.004,pelo,0,-s*.3,.095*s,6);
        b.bola(s*.042,-.004,-.077,.019,.008,.004,0xb57055,0,-s*.39,0,6);
        if(id==='sol'||id==='elvira') b.bola(s*.086,-.02,-.004,.006,.009,.006,metal,0,0,0,6);
    }
    b.perfil([[-.012,.013,.009,-.097],[-.004,.011,.014,-.098],[.030,.006,.004,-.093]],piel,6);
    b.bola(0,-.029,-.093,.021,.0045,.004,0x904635,0,0,0,6);
    if(varon) {
        const largo=id==='lope'||id==='yusuf';
        b.perfil([[corte?-corte.barba:largo?-.123:-.081,.023,.032,-.060],[-.061,.059,.067,-.038],[-.032,.073,.072,-.021]],pelo,12,.05);
        for(const s of [-1,1]) {
            b.bola(s*.064,-.027,-.039,.02,.046,.025,pelo,0,0,-s*.28,6);
            b.bola(s*.021,-.023,-.094,.027,.009,.009,pelo,0,-s*.28,-s*.28,6);
        }
    } else {
        for(const s of [-1,1]) {
            b.bola(s*.052,.054,-.070,.045,.016,.018,pelo,.1,-s*.35,-s*.37);
            b.bola(s*(corte?.059:.069),.013,.047,corte?.03:.034,corte?.077:.084,corte?.049:.063,pelo,.19);
        }
        if(id==='elvira') {
            // Recogido de lana y nudo en la nuca
            b.bola(.024,.022,.095,.059,.062,.060,pelo);
            b.bola(.026,.015,.102,.056,.054,.065,manto);
            for(const s of [-1,1]) b.bola(.028+s*.025,.004,.145,.024,.016,.026,manto,0,0,.25*s);
            b.bola(.022,.002,.147,.011,.016,.012,vivo);
        }
    }
    if(tocado==='birrete') {
        b.perfil([[.068,.102,.117],[.09,.103,.119],[.143,.085,.098,-.018],[.16,.061,.071,-.03]],manto);
        b.perfil([[.074,.104,.119],[.082,.104,.12]],vivo);
        flor(b,0,.096,-.118,.015);
    } else if(tocado==='gorro'||tocado==='capirote') {
        b.perfil([[.05,.096,.112,.009],[.092,.098,.109,.011],[.13+.52*(punta-.15),.073,.091,.026],[punta,.024,.042,.04+.52*(punta-.15)]],tocado==='capirote'?manto:saya,14,.025);
        b.perfil([[.049,corte?.indice===4?.154:.101,corte?.indice===4?.151:.117,.009],[.071,.102,.115,.008]],tocado==='gorro'?manto:vivo);
    } else {
        const tela=corte?.velo??(tocado==='velo'||tocado==='cofia'?crudo:manto);
        b.perfil([[.056,.098,.112,.012],[.074,.1,.115,.01],[.115,.084,.096,.018],[.14+.64*(punta-.15),.056,.065,.025],[punta,.02,.023,.025]],tela,16,.012);
        b.perfil([[.063,.1,.116,.01],[.071,.102,.117,.011]],vivo);
        if(id!=='elvira') b.perfil([[corte?-corte.caida:-.115,.125,.061,.083],[-.035,corte?.112:.10,corte?.073:.060,.075],[.069,corte?.11:.098,corte?.084:.072,.054],[.11,corte?.087:.075,corte?.068:.05,.058]],tela,16,.04);
    }
    return b.unir(tronco,'Cabeza y tocado',0,.655,-.024);
}

function troncoDe(p,id,f) {
    const [,,saya,manto,vivo,,,,delantal]=f;
    const b=new Lote();
    b.perfil([[.029,.146,.11],[.049,.158,.115],[.092,.144,.109],[.28,.177,.125,-.009],[.36,.18,.13,-.014],[.43,.197,.11],[.49,.113,.09]],saya,22,.036);
    b.perfil([[.441,.067,.067],[.626,.058,.063,-.012]],f[6],10);
    // Manteleta corta, vista por ambos lados
    const l=f.oficio?.vuelo??(id==='lope'?.169:id==='sancha'?.207:.306);
    b.codigo=3;
    b.perfil([[l,.292,.184],[l+.011,.289,.184,0,0,vivo],[l+.023,.287,.183,0,0,vivo],[l+.028,.281,.183],
        [.41,.259,.161],[.465,.218,.14],[.52,.118,.112],[.545,.092,.10]],manto,26,.036);
    if(f.oficio){
        // Mantener el cuello cerrado y dejar el borde de la capa abierto.
        // Las mangas salen bajo la lana sin cruzar una cara interior.
        const tapas=b.tri.splice(-6*(26-2));
        for(let i=3;i<tapas.length;i+=6)b.tri.push(tapas[i],tapas[i+1],tapas[i+2]);
    }
    b.codigo=0;
    b.perfil([[.459,.188,.161],[.466,.185,.16,0,0,vivo],[.473,.177,.155,0,0,vivo],[.479,.169,.151],[.517,.14,.133,.008],[.536,.124,.12]],manto,20,.02);
    // Capucha de quita y pon, echada hacia la espalda
    if(!['ines','sol','domingo'].includes(id)) {
        b.perfil([[.232,.026,.021,.148],[.329,.097,.045,.147],[.435,.128,.057,.118],[.508,.089,.056,.093]],manto,16,.048);
        b.bola(0,.229,.147,.013,.017,.013,vivo);
        if(id==='elvira') flor(b,0,.348,.198,.029);
    }
    b.bola(-.065,.421,-.158,.022,.022,.011,metal);
    b.bola(-.065,.421,-.168,.013,.013,.005,luz);
    if(id==='sol'||id==='lope') {
        for(const s of [-1,1]) b.barra([s*.079,.44,-.144],[0,.348,-.175],.003,metal);
        b.bola(0,.35,-.17,.029,.03,.008,cuero);
        flor(b,0,.35,-.18,.023);
    }
    if(delantal) {
        b.caja(0,.187,-.129,.216,.204,.016,delantal,-.038);
        for(const s of [-1,1]) b.barra([s*.092,.265,-.129],[s*.113,.327,-.121],.013,delantal,4);
    }
    b.perfil([[.033,.186,.139],[.09,.176,.141]],cuero,18);
    b.caja(.019,.069,-.143,.056,.036,.012,metal);
    b.caja(.02,.068,-.151,.039,.022,.009,cuero);
    b.bola(-.155,.017,-.068,.056,.073,.047,cuero);
    b.bola(-.155,.041,-.084,.055,.037,.04,pespunte);
    b.bola(-.162,.018,-.115,.009,.009,.007,metal);
    if(id==='elvira'||id==='martin') {
        b.barra([-.075,.322,-.129],[.029,.211,-.127],.024,cuero,4);
        b.barra([.029,.211,-.127],[.142,.077,-.087],.023,cuero,4);
        b.barra([-.065,.342,.119],[.14,.052,.143],.024,cuero,4);
        b.barra([.023,.226,.151],[.119,.081,.154],.003,albero,5);
        // Zurrón de cuero con vieiras de latón
        b.bola(.12,.026,.145,.115,.102,.061,cuero,0,0,.15);
        b.bola(.12,.065,.153,.114,.057,.049,pespunte,0,0,.15);
        b.caja(.12,.026,.195,.026,.065,.01,cuero,0,0,.1);
        b.bola(.12,.016,.202,.009,.009,.007,luz);
        b.aro(-.173,-.001,.059,.091,.125,.008,albero,0,12);
        b.aro(-.181,.005,.059,.085,.129,.007,albero,0,12);
        b.barra([-.181,.093,.091],[-.179,.092,.027],.012,cuero);
    } else if(id==='yusuf') {
        b.caja(.13,.135,-.105,.042,.255,.028,haya,0,.1,.38);
        b.caja(.152,.028,-.116,.124,.028,.026,roble,0,.1,.38);
    }
    const medio=b.unir(p,'Jubón, manto y cinto',0,.854,0);
    return medio;
}

function brazos(tronco,id,f) {
    const brazos=[];
    for(const s of [-1,1]){
        let b=new Lote();
        b.perfil([[-.302,.069,.069],[-.235,.065,.075],[-.126,.067,.072],[-.063,.059,.069],[-.015,.043,.041]],f[2],12,.033);
        b.bola(0,-.284,0,.069,.068,.07,f[2]);
        const superior=b.unir(tronco,'Manga',s*.184,.369,0);
        b=new Lote();
        b.perfil([[-.239,.042,.039],[-.19,.049,.044],[-.105,.054,.059],[-.04,.065,.064],[0,.059,.069]],f[2],12,.028);
        b.perfil([[-.247,.047,.043],[-.23,.047,.044,0,0,f[4]],[-.19,.052,.05]],id==='elvira'?cuero:f[3],12);
        b.bola(0,-.287,-.008,.035,.063,.048,f[6]);
        b.bola(-s*.022,-.275,-.037,.018,.034,.022,f[6],-.3);
        if(id==='sancha'&&s===1) {
            b.barra([-.06,-.972,.014],[.136,.59,-.106],.014,nogal,7,.021);
            b.aro(.136,.59,-.165,.052,.059,.016,nogal,0,12);
        }
        const bajo=b.unir(superior,'Antebrazo y mano',0,-.285,0);
        brazos.push({s,superior,bajo});
    }
    return brazos;
}

const largoFalda=id=>['lope','ines','sol','vecina'].includes(id)?.706:['elvira','sancha'].includes(id)?.526:.308;
const fémur=.401;
function piernas(p,id) {
    const piernas=[], bajo=largoFalda(id);
    for(const s of [-1,1]) {
        let b=new Lote();
        let superior;
        if(bajo<fémur){
            b.perfil([[-.417,.063,.067],[-.355,.067,.074],[-.251,.071,.082]],0x4a4240,10);
            superior=b.unir(p,'Muslo');
        } else superior=articulacion(p,'Muslo cubierto',0,0,0);
        b=new Lote();
        const filas=[[-.408,.053,.065,.006],[-.368,.053,.064],[-.341,.058,.064],[-.221,.068,.078,.008],[-.168,.071,.077,.007],[-.101,.062,.068],[-.053,.066,.067],[.002,.066,.067]];
        b.perfil(filas.filter(([y])=>y<=fémur-bajo+.084),0x524c44,10);
        b.perfil([[-.408,.056,.067],[-.367,.059,.069],[-.336,.067,.075],[-.246,.072,.082]],cuero,12,.031);
        if(bajo<.64) b.perfil([[-.256,.078,.087],[-.216,.079,.086]],pespunte,12);
        b.perfil([[-.374,.064,.073],[-.35,.067,.079]],suela,12);
        if(bajo<fémur) b.bola(0,0,-.003,.064,.061,.066,0x4a4240);
        const inferior=b.unir(p,'Pierna y caña');
        b=new Lote();
        b.perfil([[0,.059,.138,-.046],[.021,.067,.14,-.046]],suela,12);
        b.perfil([[.018,.068,.14,-.046],[.046,.065,.136,-.045],[.075,.06,.085,-.013],[.122,.055,.065,.001]],cuero,12);
        const pie=b.unir(p,'Zapato');
        piernas.push({s,superior,bajo:inferior,pie});
    }
    return piernas;
}

// Cada sección de tela envuelve la trayectoria de ambos muslos y pantorrillas.
// El bajo acompaña la rodilla que sube. La zona cubierta de cada pierna se omite.
function sayaDe(p,id,f) {
    const b=new Lote(), fin=f.oficio?.bajo??largoFalda(id), n=32;
    const cotas=[fin,fin-.014,fin-.032,.74*fin,.52*fin,.27*fin,.09*fin,0,-.063];
    for(let i=0;i<cotas.length;i++) {
        const d=cotas[i], a=sat(d/fin), pliegue=.012+.029*a;
        for(let j=0;j<n;j++){
            const angle=TAU*j/n, s=sin(angle), co=cos(angle), l=1+pliegue*(j%2?1:-1);
            const paño=f.oficio?.frente??f[8];
            const c=paño&&co<-.71&&d<fin-.014?paño:i===1?f[4]:f[2];
            const rx=d<0?.153:.185+.077*Math.sqrt(a);
            const rz=d<0?.116:.137+.059*Math.sqrt(a);
            b.punto(rx*l*s,-d,rz*l*co,c,(.92-a*.12)*(j%2?1:.86));
        }
        if(i) b.cosido((i-1)*n,n);
    }
    b.tapas(0,n*(cotas.length-1),n);
    const saya=b.unir(p,'Saya y bajos');
    const atributo=saya.geometry.attributes.position;
    const inicial = atributo.array.slice();
    saya.geometry.boundingSphere=new T.Sphere(v3(0,-.31,0),1.1);
    const centros=[v3(),v3()];
    return (h,ps,osc,v) => {
        for(let i=0;i<cotas.length;i++){
            const d=cotas[i], a=sat(d/fin);
            for(let k=0;k<2;k++){
                const q=ps[k], c=centros[k], u=q.superior.position, m=q.bajo.position;
                if(d<fémur) c.lerpVectors(u,m,d/fémur);
                else {
                    const r=(d-fémur)/fémur, pie=q.pie.position;
                    c.lerpVectors(m,pie,r); c.y+=.087*r;
                }
                // Omitir la compresión de la rodilla en los primeros centímetros.
                c.y=mix(h-d,c.y,sat(a*1.25));
            }
            const [iz,de]=centros, dz=abs(de.z-iz.z);
            for(let j=3*n*i;j<3*n*(i+1);j+=3){
                const x=inicial[j], z=inicial[j+2], lado=sat(.5+x*4.6);
                atributo.array[j]=x+mix(iz.x+.096,de.x-.096,lado)+osc*(1-a)*.012;
                atributo.array[j+1]=mix(iz.y,de.y,lado);
                atributo.array[j+2]=mix(iz.z,de.z,lado)+z*(1+dz*.23)+a*a*.03*v;
            }
        }
        atributo.needsUpdate=true;
    };
}

// Fase cero al contacto. En apoyo la velocidad tangencial cancela la traslación.
// El vuelo se interpola con derivadas continuas, sin reiniciar el reloj al girar.
function pisada(fase,stride,apoyo,elev) {
    if(fase<apoyo) return [stride*(fase-apoyo*.5),0];
    const t=(fase-apoyo)/(1-apoyo);
    const dz=stride*((t-.5)*(1-apoyo)+.5-t*t*(3-2*t));
    return [dz,elev*sin(PI*t)**2];
}
function reloj() {
    let antes, ciclo=0;
    return (t,v,zancada) => {
        const dt=antes===undefined?0:min(.3,max(0,t-antes));
        antes=t; ciclo=(ciclo+v*dt/zancada)%1;
        return ciclo;
    };
}
const plano=()=>0;
const ejeY=v3(0,1,0), ejeX=v3(1), normal=v3(), giroPie=new T.Quaternion(), vertice=v3();
// Además del retículo regular, los retoques del terreno tienen aristas
// oblicuas de longitud variable. Indexarlas una sola vez por celda vecina.
const celdaSuela=x=>Math.floor(305+2*x);
const aristasSuela=new Map();
let consultaSuela=0;
if(bordeCells.size){
    const unicas=new Set();
    function guardar(i,j){
        if(i>j)[i,j]=[j,i];
        const id=i*bordeVertices.length+j;
        if(unicas.has(id))return;
        unicas.add(id);
        const [x,y]=bordeVertices[i],[u,v]=bordeVertices[j],z=-y,w=-v;
        if(x===u&&z===w)return;
        const a={x,z,u,w,iz:min(x,u),de:max(x,u),at:min(z,w),ab:max(z,w),consulta:0};
        for(let f=celdaSuela(a.at);f<=celdaSuela(a.ab);f++)
            for(let c=celdaSuela(a.iz);c<=celdaSuela(a.de);c++){
                const k=1000*f+c;
                if(!bordeCells.has(k))continue;
                if(!aristasSuela.has(k))aristasSuela.set(k,[]);
                aristasSuela.get(k).push(a);
            }
    }
    for(const [a,b,c] of bordeFaces){guardar(a,b);guardar(b,c);guardar(c,a)}
}
// En una malla lineal por triángulos el máximo desnivel bajo la suela se
// alcanza en una esquina del contorno, en un cruce de aristas o en un nodo
// del terreno dentro del zapato. Fuera de las piezas locales se comprueban
// las familias de aristas X, Z y X+Z a intervalos de medio metro.
function bordesSuela(d,raiz,co,si,x,z,y,ax,az,terreno,pie,alza,ampliar=false) {
    const n=d.n, pol=d.proyeccion;
    const px=raiz.position.x+x*co+z*si,pz=raiz.position.z+z*co-x*si;
    let iz=Infinity,de=-Infinity,at=Infinity,ab=-Infinity;
    for(let i=0;i<n;i++) {
        const p=pol[i].copy(d.contorno[i]).applyQuaternion(pie.quaternion);
        const u=p.x*ax,v=p.z*az;
        p.set(px+u*co+v*si,p.y*az,pz+v*co-u*si);
        iz=min(iz,p.x);de=max(de,p.x);at=min(at,p.z);ab=max(ab,p.z);
    }
    let testigo=null;
    function candidato(xx,zz,yy) {
        const a=xx-px,b=zz-pz,u=a*co-b*si,v=b*co+a*si;
        const altura=terreno(x+u,z+v)-y,necesario=altura-yy;
        if(ampliar&&d.nSondas+3<=d.sondas.length){d.sondas[d.nSondas++]=u;d.sondas[d.nSondas++]=v;d.sondas[d.nSondas++]=altura}
        if(necesario>alza) {alza=necesario;testigo=[u,yy,v];}
    }
    const nx=Math.ceil(2*iz)/2, nz=Math.ceil(2*at)/2;
    let dentro=nx<=de&&nz<=ab, signo=0;
    for(let i=0,j=n-1;i<n;j=i++) {
        const a=pol[j],b=pol[i],dx=b.x-a.x,dz=b.z-a.z;
        if(dentro){
            const s=Math.sign(dx*(nz-a.z)-dz*(nx-a.x));
            if(signo&&s&&s!==signo)dentro=false;
            if(s)signo=s;
        }
        for(let eje=0;eje<3;eje++) {
            const u=eje===0?a.x:eje===1?a.z:a.x+a.z;
            const v=eje===0?b.x:eje===1?b.z:b.x+b.z;
            const corte=Math.ceil(2*min(u,v))/2;
            if(corte>min(u,v)&&corte<max(u,v)){
                const t=(corte-u)/(v-u);
                candidato(a.x+t*dx,a.z+t*dz,mix(a.y,b.y,t));
            }
        }
    }
    const a=pol[0],b=pol[n/2],c=pol[n>>2];
    const bx=b.x-a.x,bz=b.z-a.z,cx=c.x-a.x,cz=c.z-a.z;
    const det=bx*cz-bz*cx;
    function interior(x,z) {
        const u=((x-a.x)*cz-(z-a.z)*cx)/det;
        const v=((z-a.z)*bx-(x-a.x)*bz)/det;
        candidato(x,z,a.y+u*(b.y-a.y)+v*(c.y-a.y));
    }
    if(abs(det)>1e-10){
        if(dentro)interior(nx,nz);
        const sentido=-Math.sign(det),consulta=++consultaSuela;
        for(let f=celdaSuela(at);f<=celdaSuela(ab);f++)
            for(let col=celdaSuela(iz);col<=celdaSuela(de);col++){
                const lista=aristasSuela.get(1000*f+col);
                if(!lista)continue;
                // Recortar cada arista por el contorno convexo. Se conservan
                // los dos extremos, incluidos los que nacen dentro del zapato.
                for(const e of lista){
                    if(e.consulta===consulta||e.iz>de||e.de<iz||e.at>ab||e.ab<at)continue;
                    e.consulta=consulta;
                    let l=0,h=1;
                    for(let i=0,j=n-1;i<n;j=i++){
                        const p=pol[j],q=pol[i],dx=q.x-p.x,dz=q.z-p.z;
                        const u=sentido*(dx*(e.z-p.z)-dz*(e.x-p.x));
                        const v=sentido*(dx*(e.w-p.z)-dz*(e.u-p.x));
                        if(u<0&&v<0){l=2;break}
                        if(u<0)l=max(l,u/(u-v));
                        if(v<0)h=min(h,u/(u-v));
                        if(l>h)break;
                    }
                    if(l<=h){
                        interior(mix(e.x,e.u,l),mix(e.z,e.w,l));
                        if(h>l)interior(mix(e.x,e.u,h),mix(e.z,e.w,h));
                    }
                }
            }
    }
    d.testigo=testigo;
    return alza;
}
// La punta levantada y el talón de la otra bota no pueden perder a la vez el
// contacto durante la marcha. Al invertir las teclas el cuerpo puede cambiar
// de rumbo antes de que termine de recogerse una pierna. Cada paso comienza
// desde su posición mundial real, incluso si se interrumpió el paso anterior.
const angular=a=>atan2(sin(a),cos(a));
const fundir=u=>u*u*(3-2*u);
function ordenarApoyos(raiz,tiempo,vel,objetivos) {
    const a=raiz.rotation.y,c=cos(a),s=sin(a),{x:px,z:pz}=raiz.position;
    const primero=objetivos[0].d,dt=tiempo-primero.instante;
    if(!(dt>0&&dt<.19&&primero.terreno&&hypot(px-primero.px,pz-primero.pz)<.86)){
        if(dt!==0){
            for(const {d} of objetivos)d.transito=null;
            primero.pivoteHasta=primero.cuandoGiro=-Infinity;
        }
        return;
    }
    const quieta=vel<=.09;
    const vx=(px-primero.px)/dt,vz=(pz-primero.pz)/dt;
    const lateral=c*vx-s*vz,longitud=s*vx+c*vz;
    const giro=angular(a-primero.anguloRaiz)/dt;
    // En media vuelta la velocidad del cuerpo aún apunta a través del paso,
    // aunque la vista ya esté orientada en sentido contrario.
    const reorienta=abs(giro)>4.4&&vel<.45||abs(lateral)>.42*max(1,vel)||longitud>.08;
    if(reorienta)primero.pivoteHasta=tiempo+.114;
    const pivote=!quieta&&primero.pivoteHasta>tiempo;
    const local=o=>{
        const u=o.X-px,v=o.Z-pz;
        return [c*u-s*v,s*u+c*v,angular(o.yaw-a)];
    };
    let libres=vel>1.75?2:1;
    for(const q of objetivos){
        const d=q.d;
        const [x,z,g]=local(d);
        q.prev=[x,z,g];
        q.hueco=hypot(q.x-x,q.z-z);
        q.error=Math.abs(angular(q.yaw-g));
        const pedirAjuste=quieta?q.hueco>.004||q.error>.035:
            Math.abs(x-q.x)>.135||Math.abs(z-q.z)>.188||q.error>.54;
        q.prioridad=!quieta&&q.vuelo>.000001?2+q.vuelo:
            pedirAjuste?q.hueco+.15*q.error:0;
        if(pivote){
            // Recoger primero el pie que quedaría cruzado bajo la próxima
            // posición del cuerpo. El otro conserva su apoyo mundial.
            const turno=.17,rot=-giro*turno;
            const prevX=(x-turno*lateral)*cos(rot)+(z-turno*longitud)*sin(rot);
            const prevZ=(z-turno*longitud)*cos(rot)-(x-turno*lateral)*sin(rot);
            q.prioridad=1+hypot(q.x-prevX,prevZ)+1.85*max(0,.108-prevX*q.p.s)+.13*q.error;
            if(primero.ultimoGiro===q.p.s&&primero.cuandoGiro>tiempo-.23)q.prioridad-=.49;
        }
        q.enAire=d.vuelo>.000001;
        if(q.enAire)libres--;
        else d.transito=null;
    }
    const orden=objetivos[1].prioridad>objetivos[0].prioridad?[objetivos[1],objetivos[0]]:objetivos;
    for(const q of orden){
        const d=q.d,[x,z,g]=q.prev;
        d.soltarGiro=false;
        if(!q.enAire&&(!q.prioridad||libres<=0)) {
            q.x=x;q.z=z;q.yaw=g;q.vuelo=0;q.anclado=true;
            continue;
        }
        if(!q.enAire)libres--;
        if(q.enAire&&!d.transito&&!quieta&&!pivote)continue;
        if(pivote&&q.enAire&&d.vuelo<.015&&d.transito?.tipo!=='pivote'&&(!d.transito||tiempo-d.transito.inicio>.074)){
            // El pie que ya iba a tocar suelo sostiene el primer paso del giro.
            q.x=x;q.z=z;q.yaw=g;q.vuelo=0;d.transito=null;
            continue;
        }
        const nueva=quieta?'freno':pivote?'pivote':q.vuelo>.000001?'paso':'giro';
        if(!d.transito||quieta!==(d.transito.tipo==='freno')||pivote&&d.transito.tipo!=='pivote'){
            const duracion=nueva==='freno'?.169+min(.075,.21*q.hueco):nueva==='pivote'?
                (q.enAire?.108:.129):nueva==='giro'?.156:min(.155,.41/max(1,vel));
            d.transito={X:d.X,Z:d.Z,yaw:d.yaw,alza:d.vuelo,inicio:tiempo-dt,duracion,
                dx:x-q.x,dz:z-q.z,da:angular(g-q.yaw),cerca:q.hueco<.182&&q.error<.44&&q.vuelo<.025,
                tipo:nueva,altura:nueva==='paso'?0:nueva==='pivote'?.052:min(.058,.223*q.hueco+.02*q.error)};
            d.soltarGiro=nueva==='giro'||nueva==='pivote';
            if(nueva==='pivote'){primero.ultimoGiro=q.p.s;primero.cuandoGiro=tiempo}
            if(q.enAire&&d.precedente){
                const prec=d.precedente;
                const f=min(.52/max(.0001,hypot(d.X-prec.x,d.Z-prec.z)),duracion/max(.008,d.instante-prec.t));
                d.transito.arranque=[f*(d.X-prec.x),f*(d.Z-prec.z),f*(d.vuelo-prec.vuelo)];
            }
        }
        const u=d.transito;
        const t=sat((tiempo-u.inicio)/u.duracion),w=fundir(t);
        const [x0,z0,yaw0]=local(u);
        if(u.tipo==='pivote'){
            const anticipacion=(1-t)*u.duracion+.057;
            const angulo=giro*anticipacion;
            q.x=q.p.s*.115*cos(angulo)+anticipacion*lateral;
            q.z=-q.p.s*.115*sin(angulo)+anticipacion*longitud;
            q.yaw+=angulo;
            if(u.destino)[q.x,q.z,q.yaw]=local(u.destino);
            else if(t>=.61)u.destino={X:px+q.x*c+q.z*s,Z:pz+q.z*c-q.x*s,yaw:a+q.yaw};
            q.vuelo=0;
        }
        if(u.tipo==='paso'&&u.cerca){
            if(hypot(u.dx,u.dz)>.008||abs(u.da)>.045) {
                q.x+=(1-w)*u.dx;q.z+=(1-w)*u.dz;q.yaw+=(1-w)*u.da;
            }
        }else{
            q.x=mix(x0,q.x,w);q.z=mix(z0,q.z,w);
            q.yaw=yaw0+w*angular(q.yaw-yaw0);
            const alzada=u.tipo==='freno'?0:q.vuelo;
            q.vuelo=max(mix(u.alza,alzada,w),u.altura*sin(PI*t)**2);
            if(t<1)q.vuelo=max(q.vuelo,.011*sin(PI*t)**2);
        }
        if(u.arranque&&t<1){
            const [dx,dz,dh]=u.arranque;
            const f=t*(1-t)**2;
            q.x+=f*(dx*c-dz*s);q.z+=f*(dz*c+dx*s);
            q.vuelo=max(.009*sin(PI*t)**2,q.vuelo+f*dh);
        }
        if(u.tipo==='pivote'){
            const [xApoyo,zApoyo]=objetivos[q.p.s<0?1:0].prev;
            const ancho=.16*sat((.29-abs(q.z-zApoyo))/.16);
            q.x=q.p.s*max(q.p.s*q.x,q.p.s*xApoyo+ancho);
        }
        if(t>=1&&q.vuelo<=.000001)d.transito=null;
        const freno=u.tipo==='pivote'?1-.66*fundir(sat((t-.66)/.34)):1;
        const distancia=hypot(q.x-x,q.z-z),limite=(vel>1.7?2.05+vel*2.99:1.55+vel*2.38)*dt*freno;
        if(distancia>limite){q.x=mix(x,q.x,limite/distancia);q.z=mix(z,q.z,limite/distancia)}
        q.yaw=g+max(-8*dt,min(8*dt,angular(q.yaw-g)));
    }
}

// Antes de plantar una bota durante una media vuelta, comprobar la separación
// entre ambas en varios planos de la cadera. Solo se corrige la que viaja.
const ejesCalzado=[0,-.35,.35,-.73,.73,-1.35,1.35,-3,3];
function separarBotas(raiz,objetivos,tiempo,vel,suelo) {
    const [iz,de]=objetivos, a=iz.p.pie,b=de.p.pie;
    const libre=iz.enAire||iz.vuelo>.000001?iz:de.enAire||de.vuelo>.000001?de:null;
    if(!libre||!libre.prev||abs(a.position.z-b.position.z)>.41||
        abs(a.position.y-b.position.y)>.28)return;
    const muestra=o=>{
        const p=o.geometry.attributes.position;
        const puntos=o.userData.volumen??=new Float32Array(p.count*3);
        for(let i=0;i<p.count;i++){
            vertice.fromBufferAttribute(p,i).applyQuaternion(o.quaternion).add(o.position);
            vertice.toArray(puntos,3*i);
        }
        return puntos;
    };
    const izquierda=muestra(a),derecha=muestra(b);
    let corregir=Infinity;
    for(const j of ejesCalzado)for(const k of ejesCalzado){
        let maxI=-Infinity,minD=Infinity;
        for(let i=0;i<izquierda.length;i+=3){
            maxI=max(maxI,izquierda[i]+j*izquierda[i+1]+k*izquierda[i+2]);
            minD=min(minD,derecha[i]+j*derecha[i+1]+k*derecha[i+2]);
            if(maxI-minD>corregir)break;
        }
        corregir=min(corregir,maxI-minD);
        if(corregir<-.005)return;
    }
    const q=libre;
    q.x+=q.p.s*min(.085,corregir+.005);
    q.separar=true;
    if(q.colocar)q.colocar();
    else soporte(raiz,q.p.pie,tiempo,vel,suelo,q.x,q.z,q.vuelo,q.yaw,1,1,q);
}

// En una arista la media cuadrática puede dejar una punta mucho más alta
// que la otra. Buscar una corrección pequeña que reduzca el hueco extremo.
// La altura definitiva se vuelve a calcular sobre las aristas de la malla.
function equilibrarSuela(muestras,gx,gz) {
    function amplitud(u,v) {
        let bajo=0,alto=0;
        for(let i=0;i<muestras.length;i+=3){
            const r=muestras[i+2]-u*muestras[i]-v*muestras[i+1];
            bajo=min(bajo,r);alto=max(alto,r);
        }
        return alto-bajo+.023*hypot(u-gx,v-gz);
    }
    let costo=amplitud(gx,gz),u=gx,v=gz;
    if(costo>.009)for(let paso=.044;paso>.004;paso*=.5){
        const x=u,z=v;
        for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)if(a||b) {
            const j=x+paso*a,k=z+paso*b,d=amplitud(j,k);
            if(d<costo){u=j;v=k;costo=d}
        }
    }
    return [u,v];
}
function soporte(raiz,pie,tiempo,vel,suelo,x,z,vuelo,yaw,ax=1,az=1,orden,manual=false) {
    // Conserva la referencia del contacto en el plano mundial durante el apoyo,
    // siempre que no haya salto de zona, pausa, giro brusco ni parada completa.
    const orientacion=raiz.rotation.y, co=cos(orientacion), si=sin(orientacion);
    const px=raiz.position.x, pz=raiz.position.z;
    const d=pie.userData, dt=tiempo-d.instante, avanza=hypot(px-d.px,pz-d.pz);
    if(vuelo<1e-6) vuelo=0;
    const fija=vuelo===0&&d.plantado&&dt>0&&dt<.19&&vel>.09&&avanza>.0001;
    if(!manual&&!orden?.separar&&dt===0&&d.anguloRaiz===orientacion&&d.velocidad===vel&&avanza===0&&d.cota===raiz.position.y&&d.terreno===(suelo!==plano)) return;
    const velocidadAnterior=d.velocidad;
    d.terreno=suelo!==plano;d.anguloRaiz=orientacion;d.velocidad=vel;d.cota=raiz.position.y;
    let mismaHuella=!!orden?.anclado;
    if(!orden&&!manual){
        d.soltarGiro=false;
        // Si hay que liberar una huella en curva se inicia un paso corto, levantado
        // desde su posición mundial. Al pasar al vuelo normal se disipa también
        // la diferencia de orientación, en vez de saltar de una posición a otra.
        const continua=dt>0&&dt<.19&&avanza<.86&&suelo!==plano;
        if(!continua) d.enlace=null;
        const dx=d.X-px, dz=d.Z-pz;
        const x0=dx*co-dz*si, z0=dz*co+dx*si;
        const separacion=hypot(x0-x,z0-z);
        // Al detener el controlador puede quedar una pierna adelantada y otra
        // en vuelo. Acabar el paso y recoger la segunda evita teletransportarlas.
        if(!continua||vel>.09) d.parada=null;
        if(continua&&vel<=.09&&velocidadAnterior>.09) {
            const cambio=d.yaw-orientacion-yaw;
            const demora=d.plantado?(x<0?.153:.198):0;
            d.enlace=null;
            d.parada={inicio:tiempo-dt+demora,dx:x0-x,dz:z0-z,alzada:d.vuelo||0,distancia:separacion,
                rumbo:atan2(sin(cambio),cos(cambio)),duracion:.172+min(.063,separacion*.14)};
        }
        if(d.parada) {
            const f=d.parada,u=sat((tiempo-f.inicio)/f.duracion),w=1-u*u*(3-2*u);
            x+=w*f.dx;z+=w*f.dz;
            yaw+=w*f.rumbo;
            vuelo=w*f.alzada+min(.069,f.distancia*.245)*sin(PI*u)**2;
            if(u>=1)d.parada=null;
        } else if(fija&&abs(x0-x)<.157&&abs(z0-z)<.19) {
            mismaHuella=true;
            x=x0;z=z0;
            yaw=d.yaw-orientacion;
        } else if(continua&&d.plantado&&separacion>.008&&!d.enlace) {
            const giro=fija;
            d.soltarGiro=giro;
            const resto=d.yaw-orientacion-yaw;
            const duracion=giro?.156:min(.15,.43/max(vel,1));
            d.enlace={inicio:tiempo-dt,dx:x0-x,dz:z0-z,giro,duracion,rumbo:atan2(sin(resto),cos(resto))};
        } else if(fija&&!continua) d.reinicio=true;
        if(d.enlace) {
            const e=d.enlace, u=sat((tiempo-e.inicio)/e.duracion);
            if(u>=1) d.enlace=null;
            else {
                const w=1-u*u*(3-2*u);
                x+=w*e.dx;z+=w*e.dz;
                yaw+=w*e.rumbo;
                if(e.giro) vuelo=max(vuelo,.052*sin(PI*u)**2);
            }
        }
    }
    const terreno=suelo||plano;
    const y=terreno(x,z);
    if(mismaHuella && ax===az) {
        // El cambio de guiñada cambia los ejes locales, no la huella ya plantada.
        pie.quaternion.setFromAxisAngle(ejeY,d.angulo-orientacion).multiply(d.rotacion);
    } else {
        const u=.082;
        const gx=(terreno(x+u,z)-terreno(x-u,z))/(2*u);
        const gz=(terreno(x,z+u)-terreno(x,z-u))/(2*u);
        normal.set(-gx*ax/az,1,-gz).normalize();
        pie.quaternion.setFromUnitVectors(ejeY,normal);
        pie.quaternion.multiply(giroPie.setFromAxisAngle(ejeY,yaw));
        if(vuelo>0&&!orden?.marcha) pie.quaternion.multiply(giroPie.setFromAxisAngle(ejeX,-vuelo*.68));
        // Al cruzar la unión de celdas del MDT el plano de apoyo puede cambiar
        // dentro de una sola suela. Se comprueba cada vértice de su contorno.
        if(!d.contorno) {
            const a=pie.geometry.attributes.position;
            d.contorno=[];
            for(let i=0;i<a.count;i++) if(abs(a.getY(i))<1e-6) d.contorno.push(v3().fromBufferAttribute(a,i));
            d.n=d.contorno.length;
            d.proyeccion=Array.from({length:d.n},()=>v3());
            // Dos líneas interiores de la suela evitan apoyar únicamente en
            // los extremos al cruzar el vértice de dos triángulos del suelo.
            if(a.getZ(0)>.086) for(const zc of [-.135,-.092,-.045,.045])d.contorno.push(v3(0,0,zc));
            d.rotacion=new T.Quaternion();
        }
        let alza=0;
        if(suelo!==plano) {
            // Otro plano, calculado sobre la huella entera, reduce el cabeceo
            // que provocan diagonales de malla situadas entre talón y punta.
            let sx=0,sz=0,sh=0,xx=0,zz=0,xz=0,xh=0,zh=0;
            const medir=orden&&vuelo<.026;
            if(medir)d.sondas??=new Float64Array(3*(d.contorno.length+3*d.n+97));
            let j=0;
            for(const v of d.contorno) {
                vertice.copy(v).applyQuaternion(pie.quaternion);
                const xx0=vertice.x*ax,zz0=vertice.z*az;
                const h=terreno(x+xx0,z+zz0)-y;
                sx+=xx0;sz+=zz0;sh+=h;
                if(medir){d.sondas[j++]=xx0;d.sondas[j++]=zz0;d.sondas[j++]=h}
                xx+=xx0*xx0;zz+=zz0*zz0;xz+=xx0*zz0;xh+=xx0*h;zh+=zz0*h;
            }
            const n=d.contorno.length+1;
            xx-=sx*sx/n;zz-=sz*sz/n;xz-=sx*sz/n;xh-=sx*sh/n;zh-=sz*sh/n;
            const det=xx*zz-xz*xz;
            if(det>1e-8) {
                let px=(xh*zz-zh*xz)/det, pz=(zh*xx-xh*xz)/det;
                if(medir){
                    d.nSondas=j;
                    bordesSuela(d,raiz,co,si,x,z,y,ax,az,terreno,pie,0,true);
                    [px,pz]=equilibrarSuela(d.sondas.subarray(0,d.nSondas),px,pz);
                }
                normal.set(-px*ax/az,1,-pz).normalize();
                pie.quaternion.setFromUnitVectors(ejeY,normal);
                pie.quaternion.multiply(giroPie.setFromAxisAngle(ejeY,yaw));
                if(vuelo>0&&!orden?.marcha) pie.quaternion.multiply(giroPie.setFromAxisAngle(ejeX,-vuelo*.68));
            }
        }
        if(orden&&vuelo>.004&&dt>0&&dt<.19){
            // En vuelo la suela puede cruzar varias caras en un solo cuadro.
            const anterior=giroPie.setFromAxisAngle(ejeY,d.angulo-orientacion).multiply(d.rotacion);
            const arco=anterior.angleTo(pie.quaternion);
            const limite=orden.marcha?13.5:8.5;
            if(arco>limite*dt){
                const avance=mix(1,limite*dt/arco,sat((vuelo-.004)/.041));
                pie.quaternion.copy(anterior.slerp(pie.quaternion,avance));
            }
        }
        for(const v of d.contorno) {
            vertice.copy(v).applyQuaternion(pie.quaternion);
            const c=terreno(x+vertice.x*ax,z+vertice.z*az);
            alza=max(alza,c-y-vertice.y*az);
        }
        d.testigo=null;
        if(suelo!==plano&&vuelo<.02) alza=bordesSuela(d,raiz,co,si,x,z,y,ax,az,terreno,pie,alza);
        d.angulo=orientacion;
        d.rotacion.copy(pie.quaternion);
        d.alza=alza;
    }
    pie.position.set(x/ax,(y+d.alza)/az+vuelo,z/az);
    if(d.testigo&&!mismaHuella) {
        const [u,h,w]=d.testigo;
        d.testigoMundo=[px+(x+u)*co+(z+w)*si,raiz.position.y+y+d.alza+h,pz+(z+w)*co-(x+u)*si];
    } else if(!d.testigo)d.testigoMundo=null;
    if(orden&&dt>0&&dt<.19){
        const p=d.precedente??={};p.x=d.X;p.z=d.Z;p.t=d.instante;p.vuelo=d.vuelo;
    }else if(orden&&dt!==0)d.precedente=null;
    d.X=px+x*co+z*si; d.Z=pz+z*co-x*si;
    d.yaw=yaw+orientacion;d.instante=tiempo;d.px=px;d.pz=pz;
    d.vuelo=vuelo;
    d.cambioForzado=!!d.reinicio;
    d.plantado=vuelo<=1e-6&&vel>.09&&!d.cambioForzado;
    d.reinicio=false;
}
function articulada(q,x,y,z,L,altoPie,inversa,anclaje) {
    const f=anclaje||q.pie.position;
    const dx=f.x-x,dy=y-f.y-altoPie,dz=f.z-z;
    const yz=hypot(dx,dy), a=atan2(-dz,yz), inclinacion=atan2(dx,dy);
    const b=Math.acos(sat(hypot(yz,dz)/(2*L)))*(inversa?-1:1);
    q.superior.position.set(x,y,z);
    q.superior.rotation.set(a+b,0,inclinacion,'ZXY');
    q.bajo.position.set(x+L*cos(a+b)*sin(inclinacion),y-L*cos(a+b)*cos(inclinacion),z-L*sin(a+b));
    q.bajo.rotation.set(a-b,0,inclinacion,'ZXY');
}

// La carga requiere dos manos libres. La distancia hombro-codo y la distancia
// codo-palma se toman de la propia manga, sin estirar la geometría del brazo.
function aparejoPorte(raiz,torso,cabeza,brazos,piernas,falda) {
    const palma=v3(0,-.287,-.008), ejePalma=palma.clone().normalize(), abajo=v3(0,-1);
    const humero=.285, mano=palma.length(), alcance=humero+mano-.0001;
    const metas=[v3(),v3()], direccion=v3(), codo=v3(), u=v3(), v=v3(), q=new T.Quaternion();
    const base=torso.position.clone(),origen=brazos.map(b=>b.superior.position.clone());
    raiz.userData.palmas=brazos.map(b=>articulacion(b.bajo,'Palma',...palma.toArray()));
    return ({tiempo,suelo,huellas,objetivos,cerrar,flexion,inclina,vaiven,mirada,desdeCarro=false,contrapeso=0})=>{
        // Las huellas proceden del recorrido de porte. Se mantienen independientes
        // de la interpolación del cuerpo para que el pie de apoyo no gire con él.
        let altura=.858-flexion;
        // Al agacharse hacia el carro, retener la cadera mientras se
        // inclina el torso. La saya deja libre la rueda y las manos
        // mantienen la distancia al saco sin recolocar los zapatos.
        const avance=contrapeso-.052*Math.max(0,inclina-.12);
        for(let i=0;i<2;i++) {
            const pierna=piernas[i], pie=pierna.pie,[x,z,alzada,angulo]=huellas[i];
            // El plan del porte ya decide dónde despega y aterriza cada pie.
            // El enlace de la marcha libre alteraría esa huella al cambiar de cadencia.
            soporte(raiz,pie,tiempo,0,suelo,x,z,alzada,angulo,1,1,undefined,true);
            pie.userData.plantado=alzada<1e-6;
            const esp=pie.position;
            altura=min(altura,esp.y+.087+Math.sqrt(max(.05,(2*fémur-.002)**2-(esp.z-avance)**2-(esp.x-pierna.s*.096)**2)));
        }
        for(const lado of piernas)articulada(lado,lado.s*.096,altura,avance,fémur,.087,false);
        falda(altura,piernas,vaiven,.16);
        torso.position.set(.025*vaiven,altura,avance);
        torso.rotation.set(-inclina,0,.026*vaiven);
        cabeza.rotation.set(mirada+.56*inclina,.028*vaiven,.011*vaiven);
        torso.updateWorldMatrix(true,false);
        // Si el carro descansa en un peralte, adelantar también la cintura.
        // La mano conserva el punto de contacto sobre el saco inclinado.
        let extra=0;
        for(let i=0;i<2;i++) {
            torso.worldToLocal(metas[i].copy(objetivos[i]));
            brazos[i].superior.position.copy(origen[i]);
            u.copy(metas[i]).sub(origen[i]);
            extra=max(extra,u.length()-alcance+.009);
        }
        if(extra>0){
            base.set(0,0,-min(.102,extra*1.35)*cerrar);
            torso.position.add(base);
            torso.updateWorldMatrix(true,false);
            for(let i=0;i<2;i++)torso.worldToLocal(metas[i].copy(objetivos[i]));
        }
        for(let i=0;i<2;i++) {
            const {superior,bajo,s}=brazos[i];
            const meta=metas[i],hombro=superior.position;
            u.set(s*.258,-.169,-.116).lerp(meta,cerrar);
            // Al recoger desde el carro las manos pasan sobre la llanta antes
            // de cerrar sobre la tela. La elevación sigue la vertical del mundo.
            const arco=sin(PI*cerrar);
            u.x+=s*(desdeCarro?.043:.096)*arco;
            if(desdeCarro){
                u.y+=.231*arco*cos(inclina);
                u.z+=.231*arco*sin(inclina);
            }
            direccion.subVectors(u,hombro);
            // La clavícula acompaña la presa alta solo si ya se agotó el
            // avance de cintura. Se conserva la longitud de los dos segmentos.
            const falta=min(.052,max(0,direccion.length()-alcance+.003))*cerrar;
            if(falta>0){
                hombro.addScaledVector(direccion,falta/direccion.length());
                direccion.subVectors(u,hombro);
            }
            const d=max(.025,min(alcance,direccion.length()));
            direccion.normalize();
            const ancho=(humero*humero-mano*mano+d*d)/(2*d);
            const radio=Math.sqrt(max(0,humero*humero-ancho*ancho));
            codo.set(.76*s,-.94,.76);
            // Giro continuo en el plano normal a hombro-palma. Al pasar sobre
            // la llanta se eleva el codo sin cambiar el largo de las mangas.
            if(desdeCarro&&inclina>0.09){
                const lateral=v.set(s,0,0).addScaledVector(direccion,-s*direccion.x).normalize();
                const arriba=u.set(0,-direccion.z,direccion.y).normalize();
                const a=atan2(codo.dot(arriba),codo.dot(lateral));
                const giro=sat((inclina-0.09)/0.721);
                const angulo=mix(a,1.535,giro+giro*(1-giro)*(0.65-1.7*giro));
                codo.copy(lateral).multiplyScalar(cos(angulo)).addScaledVector(arriba,sin(angulo));
            }
            codo.addScaledVector(direccion,-codo.dot(direccion)).normalize().multiplyScalar(radio);
            codo.addScaledVector(direccion,ancho);
            superior.quaternion.setFromUnitVectors(abajo,v.copy(codo).normalize());
            v.copy(direccion).multiplyScalar(d).sub(codo).normalize();
            bajo.quaternion.copy(superior.quaternion).invert().multiply(q.setFromUnitVectors(ejePalma,v));
        }
    };
}

// Sólo en personajes de diálogo. Usa el reloj de simulación y el atributo ya
// existente de ambos ojos. Al pausar, el material también queda detenido.
function parpado(cabeza,id) {
    const a=cabeza.geometry.attributes.hilo,ojos=[],orden=Object.keys(reparto).indexOf(id);
    if(!a||orden<0||orden>=8)return ()=>{};
    for(let i=0;i<a.count;i++)if([8,18].includes(a.getW(i)%32))ojos.push(i);
    let anterior=0;
    return t=>{
        const f=(t+orden*.519)%(4.37+orden*.153)-1.77;
        const cerrar=sat(min(f/.087,(.243-f)/.12));
        if(cerrar===anterior)return;
        for(const i of ojos)a.setW(i,Math.round(a.getW(i))+.35*cerrar);
        a.clearUpdateRanges();a.addUpdateRange(4*ojos[0],4*(ojos.at(-1)-ojos[0]+1));a.needsUpdate=true;
        anterior=cerrar;
    };
}

export function persona(nombre='vecino',traje) {
    const id=idDe(nombre), f=traje||reparto[id]||reparto.vecino;
    const p=grupo(null,nombre), m=grupo(p,'Escala de cuerpo');
    const alto=f[0], ancho=f[1];
    m.scale.set(ancho,alto,alto);
    const t=troncoDe(m,id,f), h=cabeza(t,id,f), br=brazos(t,id,f), ps=piernas(m,id,f), falda=sayaDe(m,id,f);
    const relojPaso=reloj(), inicio=id.charCodeAt(0)*1.3+(f.oficio?.indice??0)*3.35;
    p.userData.agarre=articulacion(br[0].bajo,'Agarre del ramal',-.008,-.293,-.044);
    const padre=p;
    let tiempoPrevio, rumboPrevio, alturaPrevia=0, factorGiro=0, impulso=0, anterior=0;
    p.userData.apoyos=ps.map(o=>o.pie);
    if(id==='elvira')p.userData.porte=aparejoPorte(p,t,h,br,ps,falda);
    acabado(p,id,f);
    const mirar=parpado(h,id), espera=f.oficio?poseFila(t,h,br,f.oficio):null;
    const marcha=espera?null:locomocion(p,id,t,h,br,ps,falda,alto,ancho,soporte,separarBotas,bordesSuela);
    let sueloFila,recogerPaso=false;
    const animar=(tiempo,v=0,carga=0,ramal=false,suelo=plano,huellas)=>{
        if(espera)sueloFila=suelo;
        mirar(tiempo+(f.oficio?.indice??0)*1.72);
        if(marcha&&suelo!==plano)return marcha(tiempo,v,ramal,suelo,inicio);
        const transcurrido=tiempo-tiempoPrevio, continua=transcurrido>0&&transcurrido<.19;
        // La resolución de contacto contra un muro puede mover la raíz varios
        // centímetros en un solo fotograma. No convertir ese ajuste en carrera.
        let vel=abs(v)/alto;
        if(continua&&suelo!==plano&&vel>.09) vel=min(vel,anterior+7*transcurrido);
        anterior=vel;
        const ir=sat(vel/.71), correr=sat((vel-1.75)/2.13);
        const terreno=suelo!==plano&&vel>.09;
        if(terreno&&continua) {
            const deseado=sat(abs(sin(padre.rotation.y-rumboPrevio))/(transcurrido*3.1));
            factorGiro=mix(factorGiro,deseado,1-Math.exp(-transcurrido*(deseado>factorGiro?16:6)));
        } else if(!terreno||transcurrido!==0) factorGiro=0;
        tiempoPrevio=tiempo;rumboPrevio=padre.rotation.y;
        const pendiente=terreno?max(-.78,min(.78,(suelo(0,-.52)-suelo(0,.52))/1.04)):0;
        const inclinacion=abs(pendiente);
        const largo=(mix(.57,1.31,sat(vel/1.53))+correr*.93)/(1+.86*inclinacion+.22*factorGiro);
        const fase=relojPaso(tiempo,vel,largo);
        const paso=sin(TAU*fase), balanceo=cos(TAU*fase);
        const respira=sin(tiempo*2.35+inicio);
        let y=.874+.003*respira+.017*ir*sin(2*TAU*fase-.7)+.025*correr;
        if(terreno) {
            // Flexión anticipada en pendiente. La altura de la calle no cambia.
            const inferior=.833-.122*inclinacion-.034*correr-.007*factorGiro;
            const oscilacion=.033+.002*correr;
            y=mix(y,inferior-oscilacion*cos(TAU*2*(fase+.002)),ir);
        }
        const apoyo=mix(terreno?.525:.54,terreno?.324:.351,correr), medio = ramal?.81:1;
        const coordinado=id==='elvira'&&suelo!==plano;
        const objetivos=ps.map(p=>{
            const fasePie=(fase+(p.s>0?.5:0))%1;
            const [avanza,up]=pisada(fasePie,largo,apoyo,.12+.17*correr);
            const z=avanza*ir+(f.oficio?.apoyo??.033)*p.s*(1-ir)-.136*pendiente*ir;
            return {p,d:p.pie.userData,x:p.s*.096*ancho,z:z*alto,vuelo:up*ir,yaw:(f.oficio?.giroPie??-.077)*p.s};
        });
        if(coordinado)ordenarApoyos(padre,tiempo,vel,objetivos);
        if(coordinado&&factorGiro>.11){
            // Bajar el centro de gravedad si la pendiente pasa de longitudinal
            // a transversal. El pie exterior necesitará extensión al aterrizar.
            const peralte=Math.abs((suelo(.28,0)-suelo(-.28,0))/.56);
            y-=min(.149,.192*peralte+.026*inclinacion+.014)*sat((factorGiro-.11)/.66)*ir;
        }
        let alcancePiernas=Infinity;
        // Beltrán deja sitio al saco. La raíz y las huellas de ambos pies
        // vienen del porte, en metros locales antes de escalar el vestuario.
        // Recalcular también al acabar, aunque siga detenido el reloj del mundo.
        const manual=!!huellas||recogerPaso;
        recogerPaso=!!huellas;
        for(let i=0;i<2;i++){
            const q=objetivos[i];
            if(huellas){
                const [dx,dz,alza]=huellas[i];
                q.x+=dx;q.z+=dz;q.vuelo=alza/alto;
            }
            soporte(padre,q.p.pie,tiempo,vel,suelo,q.x,q.z,q.vuelo,q.yaw,ancho,alto,coordinado?q:undefined,manual);
            if(huellas)q.d.plantado=q.d.vuelo===0;
        }
        if(coordinado&&factorGiro>.09)separarBotas(padre,objetivos,tiempo,vel,suelo);
        for(const q of objetivos) {
            const {p}=q,x=p.s*.096;
            const pt=coordinado?(p.tobillo??=v3()).set(0,.087,0).applyQuaternion(p.pie.quaternion).add(p.pie.position):p.pie.position;
            const limite=pt.y+(coordinado?0:.087)+Math.sqrt(max(.05,(2*fémur-.001)**2-pt.z**2-(pt.x-x)**2));
            alcancePiernas=min(alcancePiernas,limite);
            if(terreno) {
                const margen=.078,r=sat(1-abs(y-limite)/margen);
                y=min(y,limite)-r*r*margen*.25;
            } else y=min(y,limite);
        }
        // El límite anatómico se respeta al bajar. Al volver a extender la
        // rodilla, la cadera recupera altura de forma progresiva.
        if(!espera&&continua&&suelo!==plano&&abs(y-alturaPrevia)<.39) {
            const delta=y-alturaPrevia;
            if(delta>0) {
                const limite=(.89+.65*correr)*transcurrido;
                y=alturaPrevia+limite*Math.tanh(delta/limite);
            }else if(coordinado){
                const limite=(.913+.83*correr)*transcurrido;
                y=min(alcancePiernas,alturaPrevia+limite*Math.tanh(delta/limite));
            }
        }
        alturaPrevia=y;
        for(const p of ps) articulada(p,p.s*.096,y,0,fémur,coordinado?0:.087,false,coordinado?p.tobillo:null);
        impulso=continua&&suelo!==plano?max(ir,impulso-transcurrido*5.4):ir;
        falda(y,ps,impulso*paso,impulso);
        t.position.set(.02*impulso*paso,y,0);
        t.rotation.set(-.057-.12*correr-.035*impulso-.18*pendiente*impulso,.109*impulso*balanceo*medio,.029*impulso*paso+.01*respira);
        h.rotation.set(.05+.095*correr+.026*respira+.12*pendiente*impulso, .12*sin(tiempo*.72+inicio)*(1-impulso)-.048*impulso*balanceo,.023*respira);
        for(const {s,superior,bajo} of br){
            const toma=ramal&&s===-1, baston=id==='sancha'&&s===1;
            superior.rotation.z=s*(.142+.044*impulso+(toma?.24:0));
            superior.rotation.x=toma?-.28:baston?.09:-.185-.115*correr-s*balanceo*impulso*(.39+.195*correr)+.025*respira;
            bajo.rotation.x=toma?.53:baston?.43:.363+.57*correr+.045*respira;
        }
        if(espera)espera(tiempo);
        p.userData.ciclo=fase;
    };
    // Llamar después de situar y animate. Orden izquierda, derecha. Reaprovechar
    // el gesto y el tiempo mantiene la bolsa en la palma y los dos pies sobre
    // el perfil real de calle. La siguiente pose ordinaria anula el desvío.
    if(f.oficio?.indice===0)p.userData.pasoLateral=huellas=>animar(tiempoPrevio,0,0,false,sueloFila,huellas);
    // El motor simula a 60 Hz. Entre dos dibujos distantes reconstruir
    // las poses intermedias sobre el mismo suelo para no saltarse el apoyo
    // breve de una media vuelta. La raíz final conserva la posición del motor.
    let previo;
    p.userData.animate=(t,v=0,carga=0,ramal=false,suelo=plano)=>{
        if(id!=='elvira'||suelo===plano){
            previo=null;
            return animar(t,v,carga,ramal,suelo);
        }
        const {x,y,z}=p.position,a=p.rotation.y,o=previo;
        if(o){
            const dt=t-o.t;
            if(dt===0&&o.x===x&&o.y===y&&o.z===z&&o.a===a&&o.v===v&&o.ramal===ramal)return;
            if(dt>1/60+.00001&&dt<=.258&&hypot(x-o.x,z-o.z)<1.17){
                const n=Math.ceil(dt*60-.00001),co=cos(a),si=sin(a);
                const da=angular(a-o.a);
                for(let i=1;i<n;i++){
                    const f=i/n,h=da*(f-1),c=cos(h),s=sin(h);
                    const dx=(o.x-x)*(1-f),dz=(o.z-z)*(1-f);
                    const u=co*dx-si*dz,w=co*dz+si*dx,desnivel=suelo(u,w);
                    p.position.set(x+dx,y+desnivel,z+dz);
                    p.rotation.y=a+h;
                    animar(o.t+f*dt,mix(o.v,v,f),carga,ramal,
                        (e,n)=>suelo(u+c*e+s*n,w+c*n-s*e)-desnivel);
                }
                p.position.set(x,y,z);p.rotation.y=a;
            }
        }
        animar(t,v,carga,ramal,suelo);
        previo={t,x,y,z,a,v,ramal};
    };
    p.userData.animate(0);
    return p;
}

// Sello común del horno, de los dos sacos y de la tabla de salida.
function marca(b,x,y,z,r,c=0x9b3b2b) {
    for(const s of [-1,1]) {
        b.barra([x+r*s,y,z],[x,y+r*1.25,z],r*.14,c,5);
        b.barra([x+r*s,y,z],[x,y-r*1.25,z],r*.14,c,5);
        b.barra([x+r*s*1.2,y+r*.07,z],[x,y+r*.07,z],r*.11,c,5);
    }
}
function saco(p,n,x=0,y=0,z=0) {
    const b=new Lote(), hilo=0x966331;
    b.perfil([[.003,.139,.118],[.039,.191,.171],[.15,.202,.176],[.346,.191,.157],[.43,.166,.14],[.502,.056,.055],[.565,.099,.085]],n===1?0xdbc38e:0xc9a979,20,.035);
    b.perfil([[.49,.083,.073],[.509,.074,.068]],hilo,12);
    b.barra([.080,.5,-.025],[.1,.382,-.12],.006,hilo);
    b.barra([.080,.5,-.025],[.14,.42,-.084],.005,hilo);
    for(const s of [-1,1]){
        b.barra([.118*s,.048,-.141],[.118*s,.154,-.148],.005,hilo);
        b.barra([.118*s,.154,-.148],[.118*s,.318,-.136],.005,hilo);
        b.barra([.118*s,.318,-.136],[.116*s,.413,-.112],.005,hilo);
    }
    marca(b,0,.228,-.176,.059);
    const o=b.unir(p,'Saco '+n,x,y,z);
    o.userData.id=n;
    acabado(o,'saco'+n);
    return o;
}

function pata(p,delante,s,pelo,oveja) {
    const x=(oveja?.121:.149)*s, z=(oveja?.268:.428)*(delante?-1:1);
    let b=new Lote();
    const l=oveja?.212:.434;
    if(oveja) {
        b.perfil([[-l,.031,.034],[-.13,.052,.054],[0,.089,.092]],pelo,8);
    } else if(delante) {
        b.perfil([[-l,.046,.054],[-.39,.056,.06],[-.28,.056,.072,.012],[-.17,.084,.093,.017],[-.052,.101,.125],[.14,.113,.171]],pelo,10);
    } else {
        b.perfil([[-l,.051,.056],[-.38,.066,.071],[-.24,.084,.12,-.043],[-.124,.13,.159,-.066],[.014,.134,.18],[.16,.125,.186]],pelo,10);
    }
    const a=b.unir(p,delante?'Brazuelo':'Muslo trasero');
    b=new Lote();
    b.perfil([[-l,.04,.043],[-l*.86,.047,.049],[-l*.68,.032,.039],[-l*.27,.038,.045],[-.032,.053,.057],[.044,.049,.051]],oveja?0x4c3b2d:0x49332b,9);
    if(oveja) for(let j=0;j<b.xyz.length;j+=3){b.xyz[j]*=.64;b.xyz[j+2]*=.64;}
    else {
        b.perfil([[-l,.047,.048],[-l*.91,.052,.058],[-l*.78,.048,.052]],s<0&&delante?crudo:0x392724,10);
    }
    const bota=b.unir(p,'Caña y menudillo');
    b=new Lote();
    b.perfil([[0,.062,.083,-.022],[.044,.059,.078,-.01],[.074,.042,.057,.003]],0x322827,10);
    b.perfil([[.064,.043,.057,.003],[.119,.043,.048]],0x4b352d,9);
    if(oveja) for(let j=0;j<b.xyz.length;j++) b.xyz[j]*=.59;
    const pie=b.unir(p,oveja?'Pezuña':'Casco');
    return {superior:a,bajo:bota,pie,x,z,s,delante,l};
}
// Con el centro detenido el reloj de marcha no avanza. Alternar los dos
// apoyos diagonales en el giro y aterrizar antes de volver a la zancada.
function giroDeCascos(p,patas,t,vel,suelo) {
    const a=p.rotation.y,c=cos(a),s=sin(a),px=p.position.x,pz=p.position.z;
    const r=patas[0].pie.userData,dt=t-r.instante;
    if(!(r.terreno&&dt>0&&dt<.19&&hypot(px-r.px,pz-r.pz)<.4)){
        if(dt!==0)for(const q of patas)q.pasoGiro=null;
        return;
    }
    if(vel>.09&&!patas.some(q=>q.pasoGiro))return;
    const omega=angular(a-r.anguloRaiz)/dt;
    let grupo=0,urgente=.052,enAire=false;
    for(const q of patas){
        const d=q.pie.userData;
        const dx=d.X-px,dz=d.Z-pz;
        q.u=dx*c-dz*s;q.v=dz*c+dx*s;
        const paso=hypot(q.u-q.x,q.v-q.z);
        if(q.pasoGiro||d.vuelo)enAire=true;
        const prioridad=paso+(q.x*q.z*omega>0?.048:0);
        if(paso>.041&&prioridad>urgente){
            urgente=prioridad;
            grupo=q.x*q.z>0?1:-1;
        }
    }
    for(const q of patas){
        const {pie,x,z,u,v}=q,d=pie.userData;
        const vuelta=x*z>0?1:-1;
        q.enGiro=false;
        if(!q.pasoGiro&&vel<=.09&&(d.vuelo||(!enAire&&vuelta===grupo&&hypot(u-x,v-z)>.032))){
            const largo=hypot(u-x,v-z);
            q.pasoGiro={inicio:t-dt,x:d.X,z:d.Z,a:d.yaw,y:d.vuelo,
                alza:min(.074,.022+largo*.19),duracion:.191-min(.059,abs(omega)*.021),
                adelanto:q.s*min(.095,max(0,vuelta*omega*.033))};
        }
        if(!q.pasoGiro&&vel>.09)continue;
        q.enGiro=true;
        d.parada=d.enlace=d.recoger=null;
        const f=q.pasoGiro;
        if(f){
            const u=sat((t-f.inicio)/f.duracion),parte=u>.992?1:u,w=1-fundir(parte);
            const dx=f.x-px,dz=f.z-pz;
            const objetivo=q.s*min(.095,max(0,vuelta*omega*.033))*(1-sat(vel/.45));
            f.adelanto+=min(dt*.85,max(-dt*.85,objetivo-f.adelanto));
            const altura=f.y*w+f.alza*sin(PI*parte)**2;
            soporte(p,pie,t,vel,suelo,mix(x+f.adelanto,dx*c-dz*s,w),mix(z,dz*c+dx*s,w),altura,w*angular(f.a-a),1,1,{});
            if(parte===1)q.pasoGiro=null;
        }else soporte(p,pie,t,vel,suelo,u,v,0,d.yaw-a,1,1,{anclado:true});
        d.reposo=!q.pasoGiro;
    }
    return true;
}
// Al arrancar, la amplitud de la zancada crece más rápido que el avance.
// Mantener la huella de reposo y disipar el desfase durante el primer vuelo.
function arranqueCasco(raiz,pie,t,vel,suelo,x,z,destino,alza,fase) {
    const d=pie.userData,dt=t-d.instante;
    const continua=d.terreno&&dt>0&&dt<.19&&hypot(raiz.position.x-d.px,raiz.position.z-d.pz)<.4;
    // Si la curva obliga a cambiar de huella, esperar un apoyo de relevo.
    if(continua&&vel<1.91&&!d.vuelo&&alza<=.000001&&!d.enlace&&!d.parada&&
        raiz.userData.apoyos.every(o=>o===pie||o.userData.vuelo>.000001)) {
        const a=raiz.rotation.y,c=cos(a),s=sin(a);
        const dx=d.X-raiz.position.x,dz=d.Z-raiz.position.z;
        const u=dx*c-dz*s,v=dz*c+dx*s;
        if(abs(u-x)<.245&&abs(v-z)<.612){
            soporte(raiz,pie,t,vel,suelo,u,v,0,d.yaw-a,1,1,{anclado:true});
            return;
        }
    }
    if(continua&&!d.parada&&!d.enlace&&!d.vuelo&&(d.reposo||d.velocidad<=.09)) {
        const a=raiz.rotation.y,c=cos(a),s=sin(a);
        const dx=d.X-raiz.position.x,dz=d.Z-raiz.position.z;
        const u=dx*c-dz*s,v=dz*c+dx*s;
        if((alza<=.000001||fase>.85)&&abs(u-x)<.220&&abs(v-z)<.451) {
            d.reposo=true;
            soporte(raiz,pie,t,vel,suelo,u,v,0,d.yaw-a,1,1,{anclado:true});
            return;
        }
        if(alza>.000001){
            d.recoger={fase,x:u-x,z:v-destino,rumbo:angular(d.yaw-a)};
            d.plantado=false;
        }else d.plantado=true;
    }
    if(dt!==0)d.reposo=false;
    const f=d.recoger;
    let angulo=0;
    if(f&&continua&&alza>.000001&&fase>=f.fase) {
        const inicio=(fase-f.fase)/(1-f.fase),peso=1-fundir(inicio);
        x+=peso*f.x;destino+=peso*f.z;angulo=peso*f.rumbo;
        alza*=.01+.99*fundir(sat(inicio/.46));
    }else if(dt!==0)d.recoger=null;
    soporte(raiz,pie,t,vel,suelo,x,destino,alza,angulo);
}
// La raíz ya se desplazó la fracción u del recorrido total x,z en ejes
// locales. La posición de cada casco depende de esa misma fracción, también
// al rebobinar o si el reloj de la partida no avanza durante el porte.
function abrirCostado({x,z,u},cuerpo,cabeza){
    const distancia=hypot(x,z);
    if(distancia<1e-8)return null;
    const trancos=max(1,Math.ceil(distancia/.42-1e-8));
    const progreso=trancos*sat(u),fase=progreso-Math.floor(progreso);
    // Los recorridos sobre un solo eje pueden dejar un residuo al convertir
    // desde las coordenadas del mundo. No debe decidir qué pata sale primero.
    const lado=x< -1e-8?-1:1,empuje=z>1e-8?-1:1;
    const amplitud=sat(distancia/(.29*trancos));
    const oscilacion=sin(TAU*fase),balance=oscilacion*amplitud;
    cuerpo.position.y-=.012*balance*oscilacion;
    cuerpo.rotation.x+=.012*empuje*balance;
    cuerpo.rotation.z+=.018*lado*balance;
    cabeza.rotation.x+=.025*balance*oscilacion;
    cabeza.rotation.y-=.035*lado*balance;
    const flexion=amplitud*fundir(sat(2*min(progreso,trancos-progreso)));
    return {x,z,lado,empuje,trancos,fase,amplitud,flexion};
}
function cascoCostado(p,q,t,suelo,paso){
    // Abre el costado, sigue la diagonal intermedia y se recoge la última
    // extremidad. Queda siempre un apoyo por costado y por eje.
    const {x,z,s,pie,delante}=q;
    const primera=delante===(paso.empuje>0);
    const inicio=s===paso.lado?(primera?0:.33):(primera?.34:.67);
    let vuelo=sat((paso.fase-inicio)/.33);
    const alza=.06*paso.amplitud*sin(PI*vuelo)**2;
    if(alza<1e-6)vuelo=vuelo<.5?0:1;
    const f=fundir(vuelo);
    const avance=(f+.35*f*(1-f)*(1-2*f)-paso.fase)/paso.trancos;
    const d=pie.userData;
    d.enlace=d.recoger=d.parada=q.pasoGiro=null;
    soporte(p,pie,t,0,suelo,x+paso.x*avance,z+paso.z*avance,alza,0,1,1,undefined,true);
    d.plantado=d.vuelo===0;
}
function caminarBestia(p,cuerpo,cabeza,orejas,cola,patas,sacos,oveja) {
    const relojPaso=reloj();
    const offset=cabeza.position.y;
    let ultimoTrote=0,instante;
    p.userData.apoyos=patas.map(o=>o.pie);
    p.userData.animate=(t,v=0,carga=0,ramal=false,suelo=plano,ubicacion,pesos,paso)=>{
        const vel=abs(v), ir=sat(vel/.68), trote=sat((vel-1.9)/1.44);
        const peso=oveja?0:pesos?(pesos[0]+pesos[1])*.5:sat(carga*.5);
        const largo=(oveja?.93:1.6)+trote*(oveja?.21:.7);
        const fase=relojPaso(t,vel,largo);
        const b=sin(TAU*fase), a=cos(2*TAU*fase);
        const nivelM=suelo(0,.35), nivelD=suelo(0,-.35);
        const pendiente=atan2(nivelD-nivelM,.7);
        cuerpo.position.y=(nivelM+nivelD)*.5+(.006*sin(t*2.7)+ir*(a*.015+b*.009)-peso*.036)*(oveja?.61:1);
        cuerpo.rotation.x=pendiente+.021*b*ir;
        const lado=pesos?pesos[0]-pesos[1]:carga!==1?0:ubicacion?.S2==='mula'?-1:1;
        cuerpo.rotation.z=b*.025*ir+lado*.0255;
        cabeza.position.y=offset+.012*sin(t*1.43)+b*.039*ir-.016*peso;
        cabeza.rotation.x=.06*a*ir-.032*cos(t*1.85)+(oveja?-.52*sat(2*sin(t*.9)-.65)*(1-ir):0);
        cabeza.rotation.y=ramal?.091:.145*sin(t*.872)*(1-ir*.78);
        cola.rotation.z=.05+.17*sin(t*3.4)*(.57+.43*ir)+.35*sat(sin(t*1.02)*3-2.1);
        cola.rotation.x=-.118-ir*.184+.07*cos(t*3.2);
        for(let i=0;i<orejas.length;i++) {
            const s=i?1:-1;
            orejas[i].rotation.z=-s*((oveja?1.32:.29)+.074*ir*b+.32*sat(sin(t*2.11+s*3.72)*4-3.1));
            orejas[i].rotation.x=-.13+.084*cos(t*2.02+s);
        }
        const costado=!oveja&&paso&&abrirCostado(paso,cuerpo,cabeza);
        const enSuelo=!oveja&&suelo!==plano,guiada=enSuelo&&!pesos&&!costado;
        const girando=guiada&&giroDeCascos(p,patas,t,vel,suelo);
        // El reloj sigue a la raíz. Amortiguar solo la entrada en la cadencia
        // rápida de las patas cuando Elvira vuelve a tomar el ramal.
        const intervalo=t-instante,limite=1.24*intervalo;
        const ritmo=guiada&&intervalo>=0&&intervalo<.19?ultimoTrote+max(-limite,min(limite,trote-ultimoTrote)):trote;
        ultimoTrote=ritmo;instante=t;
        const zancada=guiada?1.6+.7*ritmo:largo;
        for(const q of patas) {
            const {x,z,delante,s,l,pie}=q;
            const fasePie=(fase+(s<0?.5:0)+(delante?0:mix(.24,guiada?.27:.5,ritmo)))%1;
            const [dz,up]=pisada(fasePie,zancada,mix(.55,.35,ritmo),oveja?.084:.143-.023*peso);
            // Separar la mano y el pie del mismo costado en vuelo. La
            // corrección se anula al tocar el suelo en ambos extremos.
            const signo=delante?-1:1;
            const viaje=guiada?signo*up*((delante?1.04:1.49)-.83*signo*dz):0;
            const posZ=z+(dz+viaje)*ir;
            if(costado)cascoCostado(p,q,t,suelo,costado);
            else if(guiada){
                if(!girando||!q.enGiro)arranqueCasco(p,pie,t,vel,suelo,x,z,posZ,up*ir,fasePie);
            }else soporte(p,pie,t,vel,suelo,x,posZ,up*ir,0);
            const hPie=oveja?.059:.104;
            const yMax=pie.position.y+hPie+Math.sqrt(max(.05,(2*l)**2-(pie.position.z-z)**2-(pie.position.x-x)**2));
            // Reserva de longitud para no bloquear la articulación. El
            // perfil del carpo conserva la carga gradual al mover cada saco.
            const carpo=enSuelo&&delante;
            const u=carpo?sat((pie.userData.vuelo||0)/.119):0;
            const referencia=oveja?.464:carpo?.968+.033*peso-.038*u:.891;
            const reserva=carpo?.0048+.056*u*u:enSuelo?.020:0;
            const altura=referencia+cuerpo.position.y-z*sin(cuerpo.rotation.x);
            let anclaje=min(yMax-reserva,altura);
            if(costado){
                // Al abrir las patas, ceder bajo el peso sin bloquear la
                // rodilla. Suavizar el paso de un límite de extensión al otro.
                const limite=yMax-reserva-.025*costado.flexion;
                const ajuste=max(0,.095-abs(altura-limite));
                anclaje=min(limite,altura)-ajuste*ajuste*costado.flexion/(4*.095);
            }
            articulada(q,x,anclaje,z,l,hPie,!delante);
        }
        for(let i=0;i<sacos.length;i++) sacos[i].visible=ubicacion?ubicacion['S'+(i+1)]==='mula':i<carga;
        p.userData.ciclo=fase;
    };
    p.userData.animate(0);
}

// Costura abierta en el faldón derecho de la cubierta. La solapa continúa
// por el borde hasta el punto de salida del grano, en el espacio del lomo.
function remiendo(cuerpo){
    const b=new Lote(),vino=0x623a26,ocre=0xac7a46,lino=0xead094;
    const q=new T.Quaternion().setFromEuler(new T.Euler(0,.04,.156));
    const panel=(u,v,r)=>{
        const p=v3(.023+r,.038-.706*u+.708*v,.002+.708*u+.706*v).applyQuaternion(q);
        return [.324+p.x,1.264+p.y,.086+p.z];
    };
    const banda=(base,n)=>{
        for(let j=base;j<base+n-1;j++)b.tri.push(j,j+1,j+n+1,j,j+n+1,j+n);
    };
    // La orilla recogida pasa de seis puntadas a una abertura en V.
    const tajos=[[0,.0002,.002],[.013,.0007,.004],[.032,.0016,.001],[.058,.0012,.004],
        [.074,.002,-.0003],[.091,.0008,-.004],[.121,.0018,-.006],[.147,.001,-.002],
        [.162,.002,-.004],[.181,.006,.001],[.196,.007,.002]];
    for(const [u,w,d]of tajos){
        const k=b.punto(...panel(u,d-w-.004,.0008),0xc39966);
        b.punto(...panel(u,d-w,.0032),vino);
        b.punto(...panel(u,d+w,.003),0x493327);
        b.punto(...panel(u,d+w+.005,.001),0xb4844e);
        if(k)banda(k-4,4);
    }
    for(const [u,d,v]of [[.015,.004,.001],[.034,-.003,.002],[.056,.001,.004],[.088,-.004,-.004],[.108,.004,-.005],[.137,.002,-.002]]){
        const k=b.punto(...panel(u,v-.009,.001),ocre);
        b.punto(...panel(u+.003,v-.009,.001),lino);
        b.punto(...panel(u+d/2,v,.0048),lino);
        b.punto(...panel(u+.003+d/2,v,.0048),lino);
        b.punto(...panel(u+d,v+.008,.001),lino);
        b.punto(...panel(u+.003+d,v+.008,.001),ocre);
        b.tri.push(k,k+2,k+3,k,k+3,k+1,k+2,k+4,k+5,k+2,k+5,k+3);
    }
    const k=b.punto(...panel(.195,-.005,.0033),vino);
    b.punto(...panel(.195,.009,.0033),0x432a21);
    b.punto(.374,1.154,.228,vino);
    b.punto(.374,1.154,.248,0x482c1b);
    b.punto(.353,1.130,.248,0x6a4728);
    b.punto(.353,1.130,.260,0x4f2b1c);
    banda(k,2);banda(k+2,2);
    for(const s of [-1,1]){
        const a=[.355,1.132,.254+s*.007],medio=[.362,1.114+s*.003,.253+s*.016];
        b.barra(a,medio,.0022,lino,4,.0018);
        b.barra(medio,[.357,1.093+s*.007,.256+s*.013],.0018,lino,4,.0007);
    }
    const o=b.unir(cuerpo,'Rotura y cabos del remiendo');
    muestras.delete(o.geometry);
}

export function mula() {
    const p=grupo(null,'Mula · cubierta vieja'), pelo=0x8c5a40, claro=0xb57b50, negro=0x3b2923;
    const crin=0x31231f, azul=0x2d5156, encarnado=0x923727;
    let b=new Lote();
    b.bola(0,1.026,0,.312,.329,.644,pelo,0,0,0,14);
    b.bola(0,1.064,.451,.297,.345,.33,pelo,0,0,0,12);
    b.bola(0,1.048,-.408,.282,.312,.292,pelo,0,0,0,12);
    for(const s of [-1,1]) {
        b.bola(s*.178,1.005,.452,.128,.339,.232,pelo,.1);
        b.bola(s*.166,1.036,-.407,.113,.276,.19,pelo,-.28);
    }
    b.perfil([[1.013,.216,.204,-.496],[1.235,.19,.207,-.556],[1.455,.132,.18,-.71],[1.513,.109,.13,-.78]],pelo,14);
    b.bola(0,1.421,-.517,.072,.065,.296,crin,.62);
    for(let i=0;i<8;i++){
        b.bola(0,1.36+.027*i,-.352-.044*i,.049,.067,.041,crin,-.98,0,0,6);
    }
    // Pechera, cincha y esquila
    b.aro(0,1.05,-.13,.315,.342,.021,cuero,2,20);
    for(const s of [-1,1]) b.barra([s*.3,1.145,-.232],[s*.105,1.028,-.715],.022,cuero,6);
    b.barra([-.123,1.026,-.713],[.123,1.026,-.713],.025,cuero);
    b.barra([0,1.033,-.73],[0,.986,-.73],.008,metal);
    b.perfil([[.9,.05,.046,-.73],[.927,.039,.037,-.73],[.986,.024,.021,-.73]],metal,8);
    b.bola(0,.902,-.73,.014,.025,.014,hierro);
    // Manta de lana sobre el lomo. La tela gastada de encima es la pista del saco.
    b.bola(0,1.324,.032,.328,.078,.426,azul,.009,0,0,12);
    for(const s of [-1,1]) {
        b.caja(s*.307,1.186,.035,.063,.321,.742,azul,0,0,s*.113);
        b.caja(s*.336,1.08,.035,.024,.048,.743,encarnado,0,0,s*.113);
        for(const h of [1.052,1.119]) b.caja(s*.343,h,.035,.012,.013,.743,albero,0,0,s*.113);
        for(let j=0;j<10;j++) b.barra([s*.34,1.05,-.28+j*.07],[s*.347,1.008,-.273+j*.07],.006,crudo,5);
        b.caja(s*.324,1.264,.086,.046,.225,.408,0xc0a270,0,.04,s*.156);
        for(let j=0;j<6;j++){
            b.caja(s*.337,1.137+(j%3)*.008,-.074+j*.066,.017,.089-.021*(j%3),.062,0xc0a270,-.03*j,0,s*.107);
        }
        b.barra([s*.299,1.366,-.221],[s*.355,1.382,.295],.023,roble);
        b.barra([s*.25,1.219,-.29],[-s*.107,1.507,-.29],.026,nogal);
        b.barra([s*.25,1.219,.307],[-s*.107,1.507,.307],.026,nogal);
    }
    b.caja(0,1.381,.074,.606,.077,.423,0xc0a270,0,.048);
    const cuerpo=b.unir(p,'Lomo, cinchas, aparejo y esquila');
    // Colgar cada saco en el exterior del aparejo. La presión lateral
    // redistribuye su volumen hacia arriba y a lo largo del flanco.
    const sacos=[saco(cuerpo,1,-.447,1.006,-.057),saco(cuerpo,2,.447,1.006,-.057)];
    for(const [i,o] of sacos.entries()){
        o.rotation.set(.041,i?-PI/2:PI/2,i?-.13:.13);
        o.scale.set(1.5,1.229,.42);
    }
    b=new Lote();
    b.bola(0,.017,-.068,.15,.187,.219,pelo,-.34,0,0,12);
    b.bola(0,-.103,-.211,.113,.152,.251,claro,-.637,0,0,12);
    b.bola(0,-.222,-.365,.116,.107,.144,0xc9b398,-.415,0,0,12);
    b.bola(0,-.281,-.367,.099,.061,.118,negro,-.37);
    b.bola(0,-.019,-.268,.038,.041,.197,crudo,-.667);
    b.bola(0,.137,-.143,.085,.081,.094,crin,-.67);
    for(const s of [-1,1]) {
        b.bola(s*.123,.014,-.183,.029,.026,.037,negro,.24);
        b.bola(s*.137,.017,-.195,.021,.021,.027,0x211c1c);
        b.bola(s*.149,.024,-.203,.006,.007,.008,crudo,0,0,0,6);
        b.bola(s*.079,-.219,-.455,.023,.021,.037,negro,-.32,-s*.44);
        b.barra([s*.134,.15,-.06],[s*.16,-.06,-.124],.014,cuero);
        b.barra([s*.16,-.06,-.124],[s*.124,-.221,-.325],.014,cuero);
        b.barra([s*.12,-.22,-.322],[s*.089,-.119,-.401],.014,cuero);
        b.barra([s*.12,-.22,-.322],[0,-.331,-.358],.012,cuero);
        b.bola(s*.123,-.223,-.321,.017,.018,.018,metal);
    }
    b.barra([-.089,-.119,-.401],[.089,-.119,-.401],.016,cuero);
    b.aro(0,-.341,-.35,.032,.034,.007,metal);
    const cabeza=b.unir(cuerpo,'Testera y cabezada',0,1.481,-.83);
    p.userData.agarre=articulacion(cabeza,'Anilla del ramal',0,-.358,-.376);
    const orejas=[], patas=[];
    for(const s of [-1,1]) {
        b=new Lote();
        b.perfil([[0,.036,.034],[.093,.052,.042],[.202,.04,.035,-.011],[.267,.012,.012,-.018,0,negro]],pelo,9);
        b.bola(0,.141,-.032,.034,.103,.015,0x613a31,-.09);
        orejas.push(b.unir(cabeza,'Oreja',s*.076,.141,-.047));
        for(const delante of [true,false]) patas.push(pata(p,delante,s,pelo,false));
    }
    b=new Lote();
    b.perfil([[-.87,.031,.04,.083],[-.756,.073,.065,.043],[-.45,.048,.039,.013],[-.16,.027,.032],[.015,.064,.043]],crin,10,.065);
    const cola=b.unir(cuerpo,'Cola',0,1.276,.71);
    caminarBestia(p,cuerpo,cabeza,orejas,cola,patas,sacos,false);
    acabado(p,'mula');
    remiendo(cuerpo);
    return p;
}

function oveja(id) {
    const p=grupo(null,id), pelaje=id.endsWith('2')?0xb7a385:id.endsWith('3')?0xe8dec9:0xe9d5af;
    const gris=id.endsWith('3')?0x655447:0x49392e;
    let b=new Lote();
    b.bola(0,.574,0,.225,.254,.434,pelaje,0,0,0,10);
    for(let i=-1;i<=1;i++) for(let j=-1;j<=1;j++){
        b.bola(i*.113,.638-i*i*.032,j*.217,.134,.182,.194,pelaje,0,0,0,7);
    }
    b.bola(0,.66,-.294,.188,.243,.212,pelaje,.27);
    b.aro(0,.705,-.378,.148,.157,.014,cuero,1,13);
    b.barra([0,.71,-.531],[0,.593,-.521],.008,cuero);
    b.bola(0,.589,-.517,.04,.053,.034,metal);
    const cuerpo=b.unir(p,'Vellón y esquila');
    b=new Lote();
    b.bola(0,0,-.059,.118,.128,.142,gris);
    b.bola(0,-.073,-.167,.085,.079,.13,gris,-.48);
    b.bola(0,.071,-.081,.119,.084,.123,pelaje);
    b.bola(0,-.139,-.255,.064,.04,.043,tinta);
    for(const s of [-1,1]) b.bola(.093*s,.008,-.145,.021,.018,.024,tinta);
    const cabeza=b.unir(cuerpo,'Morro',0,.803,-.369);
    const orejas=[],patas=[];
    for(const s of [-1,1]){
        b=new Lote(); b.bola(0,.063,0,.042,.081,.028,gris);
        orejas.push(b.unir(cabeza,'Oreja',s*.077,.026,-.039));
        for(const delante of [true,false]) patas.push(pata(p,delante,s,gris,true));
    }
    b=new Lote(); b.bola(0,-.049,0,.042,.082,.041,pelaje);
    const cola=b.unir(cuerpo,'Rabo',0,.667,.425);
    caminarBestia(p,cuerpo,cabeza,orejas,cola,patas,[],true);
    acabado(p,id);
    return p;
}

// Objetos de la ficción, siempre móviles. Los interiores se generan aparte.
function rueda(b,x,y,z,r,escala=1) {
    b.aro(x,y,z,r,r,.055*escala,nogal,2,20);
    b.aro(x,y,z,r+.039*escala,r+.039*escala,.018*escala,hierro,2,20);
    for(let i=0;i<10;i++) {
        const a=i/10*TAU;
        b.barra([x,y,z],[x+r*cos(a),y+r*sin(a),z],.024*escala,roble,7);
    }
    b.barra([x,y,z-.085*escala],[x,y,z+.085*escala],.079*escala,roble,10);
    b.barra([x,y,z-.11*escala],[x,y,z+.11*escala],.049*escala,hierro,8);
}
function carro(p,esCorral) {
    let b=new Lote();
    for(let i=0;i<9;i++) b.caja(-.648+i*.162,.639,0,.159,.079,1.015,i%3===0?roble:nogal);
    for(const s of [-1,1]) {
        rueda(b,0,.416,s*.566,.361,.97);
        b.caja(0,.558,s*.321,1.617,.097,.097,nogal);
        b.caja(0,.715,s*.486,1.492,.108,.055,roble);
        b.caja(0,.756,s*.507,1.505,.03,.044,nogal);
        for(const z of [-.47,.47]){
            b.caja(.687*s,1.053,z,.069,.839,.067,nogal);
            b.caja(.687*s,1.386,z,.078,.042,.078,hierro);
        }
        b.caja(.705*s,.4365,0,.081,.873,.078,cuero);
        for(let i=0;i<3;i++) b.caja(.68*s,.739+i*.117,0,.055,.11,.909,i===1?haya:roble);
        b.caja(.689*s,1.393,0,.078,.072,1.098,roble);
        for(const z of [-.54,.54]) b.barra([.689*s,1.387,z],[.689*s,1.579,0],.035,roble,4);
    }
    b.barra([0,.414,-.611],[0,.414,.611],.043,hierro);
    b.caja(0,1.581,0,1.437,.049,.048,roble);
    b.unir(p,'Carro y pértigas');
    // En el corral se descarga por el costado sur. Se conserva la cara
    // superior del tablero y el carro de paso mantiene su reparto original.
    const ancho=esCorral?.257:.28, fondo=esCorral?-.26:0;
    const sacos=[saco(p,1,-ancho,.679,fondo),saco(p,2,ancho,.679,fondo)];
    b=new Lote();
    for(const s of [-1,1]) {
        for(let i=0;i<13;i++) {
            const x=(i-6)*.115;
            const tela=i===2||i===10?0xbd8038:i%3===1?0x5a746e:0x516e69;
            b.caja(x,1.504+.006*sin(i*2),.277*s,.121,.043,.625,tela,.36*s,0,.065*sin(i));
            b.caja(x,1.098+.018*cos(i*2),.567*s,.122,.625,.034,tela,-.022*s,.107*sin(i),.004*cos(i));
            b.caja(x,.824+.018*cos(i*2),.579*s,.122,.036,.035,0xccab6e,-.022*s,.107*sin(i));
        }
    }
    for(const x of [-.635,.635]) {
        for(const s of [-1,1]) {
            b.barra([x,1.616,0],[x,1.401,s*.595],.008,crudo);
            b.barra([x,1.401,s*.595],[x,.767,s*.608],.008,crudo);
            b.barra([x,.767,s*.608],[x,.725,s*.508],.008,crudo);
        }
    }
    const lona=b.unir(p,'Lona móvil');
    p.userData.animate=(t,v,n=2,abierta=false,ubicacion)=>{
        if(esCorral&&abierta){
            // Recogida sobre la pértiga posterior, libre de ambos sacos.
            lona.scale.set(.843,.16,.108);
            lona.position.set(0,1.17,.478);
        }else{
            lona.scale.set(abierta?.17:1,1,1);
            lona.position.set(abierta?.607:0,0,0);
        }
        sacos.forEach((s,i)=>s.visible=ubicacion&&esCorral?ubicacion['S'+(i+1)]==='corral':i<n);
    };
}
function pan(b,x,y,z,tipo) {
    b.bola(x,y+.059,z,.139,.074,.104,tipo%2?0xc27a32:0xda9849,0,0,0,10);
    for(let i=-1;i<2;i++) b.bola(x+i*.038,y+.127-.006*abs(i),z,.011,.007,.048,0xf4c475,0,.38,0,6);
}
function mesa(b,x,y,z,w,d) {
    for(const i of [-1,1]) {
        const u=x+i*w*.397;
        for(const s of [-1,1]){
            const ang=atan2(d*.805,y-.04);
            b.caja(u,(y-.064)*.5,z,.066,(y-.064-.065*sin(ang))/cos(ang),.065,roble,s*ang);
            b.caja(x,y-.088,z+d*.408*s,w*.989,.090,.061,nogal);
        }
        b.caja(u,y-.086,z,.107,.099,d,nogal);
    }
    for(let i=-2;i<=2;i++) b.caja(x,y-.028,z+i*d/5,w,.056,d*.197,i%2?roble:haya);
}
function tablilla(b,x,y,z,n) {
    b.caja(x,y,z,.519,.136,.047,roble,-.18);
    b.caja(x+.043,y,z-.027,.404,.119,.021,haya,-.18);
    for(let i=0;i<n;i++) {
        const xx=x+.043+(i-(n-1)*.5)*.045;
        b.caja(xx,y,z-.041,.014,.101,.008,suela,-.18,0,i%3===1?.06:-.04);
        b.caja(xx-.008,y,z-.04,.005,.105,.006,0xdfb57b,-.18);
    }
    marca(b,x-.204,y,z-.037,.031);
}
function puesto(p) {
    let b=new Lote();
    // Los dos pies del toldo se fijan al dorso del tablero. Los extremos
    // quedan despejados para que se pueda trabajar desde ambos costados.
    mesa(b,0,.877,0,1.64,.908);
    for(const s of [-1,1]) {
        b.caja(0.3*s,1.058,.451,.079,2.116,.079,nogal);
        b.caja(0.3*s,1.652,.136,.057,.96,.058,roble,-.727);
        b.caja(0.3*s,2.024,.036,.058,.066,.949,roble,-.152);
        b.caja(0.3*s,.212,0,.095,.073,.907,nogal);
    }
    b.caja(0,1.954,-.478,1.876,.052,.061,nogal);
    b.caja(0,2.107,.419,1.862,.082,.068,nogal);
    for(let i=-5;i<=5;i++) {
        const x=i*.168, tela=i%2?0xb15a37:crudo;
        b.caja(x,2.079+.004*(i%2),-.013,.169,.049,1.009,tela,-.161);
        b.caja(x,1.952,-.503,.169,.14,.037,tela,-.017);
        b.bola(x,1.884,-.5,.084,.057,.023,tela);
        b.caja(x,1.9,-.523,.169,.012,.007,metal);
    }
    b.caja(0,.895,0,1.61,.034,.886,crudo);
    b.caja(0,.686,-.461,1.603,.435,.032,crudo);
    for(const s of [-1,1]) b.caja(.616*s,.684,-.481,.071,.438,.019,0x86412e);
    b.caja(0,.495,-.482,1.616,.016,.019,0x86412e);
    for(const s of [-1,1]) b.barra([.19*s,.895,-.465],[.19*s,.797,-.519],.006,nogal);
    tablilla(b,0,.774,-.501,8);
    b.unir(p,'Puesto de Inés · ocho muescas');
    const panes=[];
    for(let i=0;i<14;i++){
        b=new Lote();
        const fila=Math.floor(i/5), columna=[2,1,3,0,4][i%5];
        pan(b,(columna-2)*.318+(fila===2?.138:0),.927,fila===0?-0.308:(fila-1)*.262,i);
        panes.push(b.unir(p,'Hogaza '+(i+1)));
    }
    // Los dos extremos quedan disponibles para entregar los sacos de la jornada.
    // Al alba se despeja la mesa para la siguiente hornada.
    const recibidos=[saco(p,1,-.612,.910,.159),saco(p,2,.612,.910,.159)];
    p.userData.animate=(t,v,n=8,abierta,ubicacion)=>{
        panes.forEach((o,i)=>o.visible=i<n);
        recibidos.forEach((o,i)=>o.visible=n<=8&&ubicacion?.['S'+(i+1)]==='horno');
    };
}
function cuenta(p) {
    const b=new Lote();
    mesa(b,0,.85,0,.862,.608);
    b.aro(0,1.109,.143,.247,.257,.017,hierro,2,24);
    b.caja(0,1,.225,.053,.364,.057,nogal,.24);
    b.caja(0,.893,-.116,.543,.061,.118,nogal);
    tablilla(b,0,.969,-.186,6);
    b.unir(p,'Cuenta de recepción y aro retirado · forma pendiente');
}
function decorado(p,horno) {
    const b=new Lote();
    const sillares=[0xa88d6f,0x907b69,0xb6a28e,0x877363,0xb0987c];
    b.caja(0,-.076,0,3.575,.15,2.337,nogal);
    for(let i=0;i<9;i++) b.caja(0,.004,-1.033+i*.258,3.579,.025,.253,i%3===0?0x74503a:0x835b40);
    for(let j=0;j<10;j++) {
        for(let i=0;i<7;i++) b.caja(-1.47+.488*i,j*.203+.117,1.014,.482,.198,.227,sillares[(13*i+17*j)%5]);
    }
    for(const s of [-1,1]){
        b.caja(s*1.632,1.099,.85,.138,2.178,.143,nogal);
        b.caja(s*1.348,1.817,.786,.118,.854,.122,nogal,0,0,s*.728);
    }
    b.caja(0,2.118,.855,3.6,.147,.211,roble);
    if(horno){
        // Horno apagado. El grano confiado a Martín salió del horno.
        b.caja(.658,.372,.291,1.538,.704,1.192,0xa48d76);
        b.bola(.647,.813,.351,.739,.954,.705,0xc79969,0,0,0,18);
        b.caja(.651,.732,.222,1.598,.11,1.45,piedra);
        b.caja(.651,.927,-.383,.741,.305,.066,0x382723);
        b.bola(.651,1.072,-.383,.373,.334,.036,0x382723);
        for(let j=0;j<10;j++){
            const a=(j+.5)*PI/10;
            b.caja(.651+cos(a)*.441,1.05+sin(a)*.426,-.381,.172,.131,.163,j%2?0xa05e3f:0xbf8050,0,0,a);
        }
        for(const s of [-1,1]) b.caja(.651+s*.424,.924,-.386,.153,.29,.145,0xa05e3f);
        b.caja(1.165,1.71,.558,.344,.819,.352,0xa77455);
        b.barra([1.52,.022,-.851],[1.317,1.665,-.391],.025,haya);
        b.bola(1.465,.388,-.74,.158,.262,.031,haya,.262,0,.113);
        mesa(b,-.81,.764,-.267,1.21,.78);
        b.caja(-.815,.785,-.267,1.069,.029,.691,crudo);
        for(let i=-1;i<=1;i++) pan(b,-.81+.324*i,.818,-.167,i);
        tablilla(b,-.82,.886,-.521,8);
    } else {
        // Molino escenográfico. El aro ausente se muestra retirado, sin fijar tipología.
        b.caja(.588,.34,.062,1.657,.618,1.24,roble);
        for(const s of [-1,1]) {
            b.caja(.588+s*.716,.483,.064,.123,.943,1.34,nogal);
            b.caja(.588+s*.712,.651,-.536,.151,.137,.144,hierro);
        }
        for(const y of [.611,.795]) b.perfil([[y,.58,.58,.05,.588],[y+.034,.625,.625,.05,.588],[y+.15,.626,.626,.05,.588],[y+.183,.593,.593,.05,.588]],piedra,32);
        b.perfil([[.96,.104,.104,.05,.588],[1.19,.104,.104,.05,.588]],suela,12);
        b.perfil([[1.176,.119,.119,.05,.588],[1.683,.582,.582,.05,.588]],roble,4);
        b.perfil([[1.613,.549,.549,.05,.588],[1.68,.591,.591,.05,.588]],nogal,4);
        b.perfil([[1.679,.51,.51,.05,.588],[1.685,.51,.51,.05,.588]],suela,4);
        b.caja(.58,.858,.743,.195,1.729,.121,nogal);
        for(let i=0;i<4;i++) b.caja(-1.485+i*.259,.329,.461,.241,.614,.186,i%2?roble:nogal);
        b.aro(-1.024,.568,.099,.492,.53,.031,hierro,2,28);
        mesa(b,-.782,.598,-.628,.937,.489);
        tablilla(b,-.806,.695,-.664,6);
    }
    b.unir(p,horno?'Interior del relato · horno':'Interior del relato · molino');
}
// Grano suelto y tres hebras que se desprenden del remiendo del saco.
// El surco de cada semilla se forma con las dos caras de la cresta.
function trigoYCanamo(b) {
    b.marcas=[];
    let seed=217;
    function azar(){seed=seed*16807%2147483647;return seed/2147483647}
    for(let i=0;i<12;i++) {
        const x=.119*cos(i*1.271)*sin(i*.247),z=.148*sin(i*2.519);
        const a=i*1.74,c=cos(a),s=sin(a),r=.95+.13*sin(i*7.9);
        const inicio=b.xyz.length/3,tono=i%3?0xffba43:0xffdd83;
        for(const lado of [-1,1]){
            for(const [u,h,v,l] of [[-1,.37,.45,.73],[-.49,1,.76,1],[.02,.66,1,.59],[.55,.93,.8,1],[1,.38,.53,.76],[0,0,.68,.44]]){
                b.marcas.push(0,0,0);
                const X=u*r*(lado===1?.0019:.00225),Z=v*r*lado*.0045;
                b.punto(x+c*X-s*Z,(h===0&&lado===1?.00013:.00325*h*r),z+s*X+c*Z,tono,l);
            }
        }
        for(let j=0;j<6;j++){
            const p=inicio+j,q=inicio+(j+1)%6;
            b.tri.push(p,p+6,q,q,p+6,q+6);
        }
        for(let j=0;j<4;j++)b.tri.push(inicio+5,inicio+j,inicio+j+1,inicio+11,inicio+7+j,inicio+6+j);
        // A la distancia de lectura sigue viéndose el hilo de trigo.
        // Las semillas pequeñas se agrupan y llevan dos caras cada una.
        for(let j=0;j<10;j++){
            const l=j*2.402+azar()*.45,r=.0069+.0074*Math.sqrt(j);
            const px=x+r*cos(l),pz=z+r*sin(l),a=azar()*PI,c=cos(a),s=sin(a);
            const w=.00197+.00058*azar(),d=.00341+azar()*.0012;
            const ini=b.xyz.length/3,tono=azar()<.3?0xffbe53:0xffe491;
            for(const [u,v,h] of [[-.94,-.77,0],[-.76,.94,.0021],[.85,.72,.0016],[.76,-.87,.0013]]){
                b.marcas.push(u,v,1);
                b.punto(px+c*u*w-s*v*d,h,pz+s*u*w+c*v*d,tono,.74+.5*azar());
            }
            b.tri.push(ini,ini+1,ini+2,ini,ini+2,ini+3);
        }
    }
    for(let j=0;j<3;j++){
        const inicio=b.xyz.length/3;
        for(let i=0;i<=8;i++){
            const t=i/8,x=(j-1)*.053+.008*sin(6*t+j*4)-t*.014;
            const z=.075*(1-j)-.062+t*(.069+.033*cos(j*3.1));
            const r=.00089*(1-.63*t*t);
            b.marcas.push(0,0,0,0,0,0,0,0,0);
            b.punto(x-r,i%2?.00026:0,z,0x96612f);
            b.punto(x,.00131*(1-.5*t),z,0xf6d68d,i%2?1:.86);
            b.punto(x+r,.00031,z,0xaf7944);
            if(i)franja(b,inicio+(i-1)*3,3);
        }
    }
}
function franja(b,f,n) {
    for(let j=f;j<f+n-1;j++)b.tri.push(j,j+n,j+1,j+1,j+n,j+n+1);
}

// Dos sacos han raspado el barro húmedo. La rodada corta la punta de una
// sola marca. El barro conserva los surcos y los bordes levantados.
function rodadura(b) {
    b.marcas=[];
    let seed=365;
    function azar(){seed=seed*16807%2147483647;return seed/2147483647}
    for(const lado of [-1,1]) {
        const inicio=b.xyz.length/3;
        for(let i=0;i<=29;i++) {
            const t=i/29;
            const x=lado*.133+.014*sin(7*t+lado)+.012*t;
            const z=(lado===1?-.483:-.403)+t*(lado===1?.894:.947);
            const w=(.087+.007*sin(23*t)+.009*azar())*(.45+.55*sat(min(t,1-t)*8));
            for(const [u,h,c] of [[-1,0,0x92613c],[-.88,.0041,0x956235],[-.76,.0017,0x523018],[-.37,.0015,0x674225],[-.26,.0021,0x8e623e],[.16,.0016,0x5c361b],[.52,.0013,0x71482c],[.76,.0015,0x402414],[.91,.0043,0xb28455],[1,0,0x855837]]) {
                b.marcas.push(u,t,0);
                const borde=i===0||i===29;
                const altura=abs(u)===1?(i%2?.0012:0):h*(.78+.42*azar());
                b.punto(x+w*u+(azar()-.5)*.002,altura,z+(azar()-.5)*(borde?.012:.007),c,.47+.83*azar());
            }
            if(i)franja(b,inicio+(i-1)*10,10);
        }
    }
    const inicio=b.xyz.length/3;
    for(let i=0;i<=18;i++) {
        const t=i/18,x=.037+.266*t+.004*sin(8*t),z=-.603+.537*t;
        const w=(.028+.003*azar())*(.32+.68*sat(min(t,1-t)*6)),paso=.0057*sat(min(t-.06,.82-t)*10);
        for(const [u,h,c] of [[-1,0,0x7d5231],[-.85,.0036,0xb88a59],[-.72,.0018,0x442619],[-.47,.0014,0x422718],[.5,.0014,0x563119],[.77,.0019,0x392012],[.89,.0039,0x9f7150],[1,0,0x71482b]]) {
            b.marcas.push(u,t,1);
            b.punto(x+w*u,paso+(abs(u)===1&&i%2?.00065:h),z-.5*w*u+(azar()-.5)*.0015,c,.59+.7*azar());
        }
        if(i)franja(b,inicio+(i-1)*8,8);
    }
}

// El firme ya lleva un sesgo de profundidad. Reservar un paso más evita
// que tape las hebras o las marcas del barro en la vista de seguimiento.
const pista=new T.MeshStandardMaterial({vertexColors:true,roughness:.89,
    polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4});
const lodo=pista.clone();
lodo.roughness=.65;
function coordenadasPista(shader){
    shader.vertexShader='attribute vec3 marca; varying vec3 uvMarca; varying vec2 roce;\n'+
        shader.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\nroce=position.xz;uvMarca=marca;');
    shader.fragmentShader='varying vec3 uvMarca; varying vec2 roce;\n'+shader.fragmentShader;
}
pista.onBeforeCompile=shader=>{
    coordenadasPista(shader);
    shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
        if (uvMarca.z>.5) {
            vec2 p=uvMarca.xy;
            float v=dot(p,p*vec2(.98,.85));
            if(v>1.) discard;
            diffuseColor.rgb*=1.24-.41*v-.3*exp(-53.*p.x*p.x);
        }`);
};
lodo.onBeforeCompile=shader=>{
    coordenadasPista(shader);
    shader.fragmentShader=`
    float part(vec2 p){
        vec3 a=fract(vec3(p.xyx)*.1031);
        a+=dot(a,a.yzx+33.33);
        return fract((a.x+a.y)*a.z);
    }
    float surco(vec2 p){
        vec2 i=floor(p),u=fract(p);
        u=u*u*(3.-2.*u);
        return mix(mix(part(i),part(i+vec2(1.,0.)),u.x),
            mix(part(i+vec2(0.,1.)),part(i+vec2(1.,1.)),u.x),u.y);
    }
    `+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
        vec2 a=roce*vec2(273.,26.);
        float d=1.-smoothstep(.6,2.,fwidth(a.x));
        float f=surco(roce*67.)-.5;
        float v=surco(vec2(a.x+1.6*f,a.y))-.5;
        float brizna=surco(roce*vec2(135.,8.)+.7*f);
        float extremo=1.-abs(uvMarca.y*2.-1.);
        float margen=min(extremo*2.9,1.-abs(uvMarca.x));
        float peso=mix(.3,.57,uvMarca.z)+.48*margen+.69*v+.49*f+.38*(brizna-.5);
        if(peso<.39)discard;
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.276,.241,.205),.51*(1.-smoothstep(.4,.86,peso)));
        diffuseColor.rgb*=max(.39,1.+d*(.8*f+1.12*v));`);
};

export function objeto(nombre) {
    const id=idDe(nombre);
    if(id.startsWith('oveja')) return oveja(id);
    const p=grupo(null,nombre), b=new Lote();
    p.userData.animate=()=>{};
    if(id==='puesto') puesto(p);
    else if(id==='carro'||id==='corral') carro(p,id==='corral');
    else if(id==='cuenta') cuenta(p);
    else if(id==='saco'||id==='saco1'||id==='saco2') saco(p,id.endsWith('2')?2:1);
    else if(id==='molino'||id==='horno') decorado(p,id==='horno');
    else if(id==='grano') trigoYCanamo(b);
    else if(id==='huellas') rodadura(b);
    else if(id==='pan') pan(b,0,.014,0,1);
    else if(id==='aro') b.aro(0,.269,0,.246,.253,.016,hierro,2,24);
    else if(id==='orden') {
        b.caja(0,.017,0,.297,.028,.382,crudo);
        b.bola(-.053,.038,-.121,.034,.011,.031,0x902d2b);
        for(let i=0;i<5;i++) b.caja(0,.033,.131-i*.036,.181+.018*sin(i),.002,.006,nogal);
    } else if(id==='banco') mesa(b,0,.432,0,1.39,.369);
    else throw new Error('Objeto de escena desconocido · '+nombre);
    if(b.xyz.length) b.unir(p,nombre);
    if(id==='grano'||id==='huellas') {
        // En una arista cada surco y cada grano tienen su propia cota.
        // Mantener el rumbo y proyectar el relieve local una vez por sitio.
        p.children[0].material=id==='huellas'?lodo:pista;
        const geo=p.children[0].geometry,m=geo.attributes.position;
        geo.setAttribute('marca',new T.Float32BufferAttribute(b.marcas,3));
        const origen=Float32Array.from({length:m.count},(_,i)=>m.getY(i));
        let x,z,rumbo;
        p.userData.animate=(t,v,n,abierta,suelo=plano)=>{
            const calle=suelo!==plano;
            if(calle&&(p.rotation.x||p.rotation.z))p.rotation.x=p.rotation.z=0;
            if(calle?x===p.position.x&&z===p.position.z&&rumbo===p.rotation.y:x===undefined)return;
            x=calle?p.position.x:undefined;z=p.position.z;rumbo=p.rotation.y;
            for(let i=0;i<m.count;i++)m.setY(i,origen[i]+(calle?suelo(m.getX(i),m.getZ(i)):0));
            m.needsUpdate=true;
            geo.computeVertexNormals();
            geo.boundingSphere=geo.boundingBox=null;
        };
    }
    if(['corral','carro','cuenta','puesto'].includes(id)) {
        const dibujar=p.userData.animate;
        const carro=id==='corral'||id==='carro';
        // La mesa se nivela con patas de distinta longitud. El carro entero
        // sigue la inclinación del terreno. No se toca la malla de la calle.
        const m=p.children[0].geometry.attributes.position;
        const base=m.array.slice();
        let previo=NaN;
        p.userData.animate=(t,v,n,abierta,suelo=plano,ubicacion)=>{
            dibujar(t,v,n,abierta,ubicacion);
            const muestreo=suelo(.61,.22)+2*suelo(-.56,.31);
            if(muestreo===previo) return;
            previo=muestreo;
            if(carro) {
                p.rotation.order='YXZ';
                p.rotation.x=-atan2(suelo(0,.51)-suelo(0,-.51),1.02);
                p.rotation.z=atan2(suelo(.712,0)-suelo(-.712,0),1.424);
            } else {
                for(let i=0;i<base.length;i+=3) if(base[i+1]<.35) {
                    const d=suelo(base[i],base[i+2]);
                    m.array[i+1]=base[i+1]+d*sat(1-base[i+1]/.47);
                }
                m.needsUpdate=true;
            }
        };
    }
    p.userData.animate(0,0);
    return p;
}

// Siete vecinos ficticios para la fila ante Inés. El orden es estable entre
// jornadas. Al variar la consecuencia de la misión solo cambia cuántos llegan.
// La ropa usa los mismos cortes y la misma oclusión de los dos caminantes.
const espera=[
    // Talla, anchura, saya, manto, vivo, cabello, piel y tocado.
    {paño:[.982,.939,0x745335,0x903e2b,0xd7a25d,0x4e2d1d,0xbd7955,'gorro'],
        gesto:'bolsa',apoyo:.024,giroPie:-.17,bajo:.345,direccion:.19,mirada:-.12,menton:.075,vuelo:.279,punta:.156,barba:.071},
    {paño:[.953,1.031,0x526454,0x395150,0xc6a572,0x675340,0xc78661,'velo'],
        gesto:'cesta',frente:0xd8b88b,orla:true,apoyo:-.039,giroPie:-.13,bajo:.671,direccion:.78,mirada:-.39,menton:.14,vuelo:.217,velo:0xa4b4ae,caida:.188,punta:.159},
    {paño:[1.024,.965,0x5f3945,0xc07c37,0xf3c980,0x312225,0xab6a4e,'cofia'],
        gesto:'paño',orla:true,apoyo:.022,giroPie:-.057,bajo:.727,direccion:-.39,mirada:.27,menton:.05,vuelo:.315,velo:0x9b492d,caida:.079,punta:.155},
    {paño:[1.068,1.01,0x4c595c,0x604238,0xc09b71,0x998568,0xca895d,'capirote'],
        gesto:'brazos',orla:true,apoyo:.078,giroPie:-.198,bajo:.381,direccion:.42,mirada:.09,menton:-.016,vuelo:.318,punta:.191,barba:.126},
    {paño:[.94,.989,0x82412e,0x61653c,0xdaa351,0x382423,0xb67d55,'gorro'],
        gesto:'cinto',orla:true,apoyo:-.066,giroPie:-.106,bajo:.309,direccion:-.51,mirada:.46,menton:.103,vuelo:.296,punta:.206,barba:.078},
    {paño:[.984,.989,0x354958,0x743642,0xd29352,0x7f6448,0xc78761,'velo'],
        gesto:'cesto',frente:0x68664d,apoyo:-.019,giroPie:-.07,bajo:.702,direccion:1.014,mirada:-.52,menton:.038,vuelo:.272,velo:0xe4d2ae,caida:.217,punta:.178},
    {paño:[1.023,.921,0x6a5b43,0x424437,0xab8662,0x63554a,0xb8815c,'capirote'],
        gesto:'espalda',apoyo:.075,giroPie:-.072,bajo:.418,direccion:-.17,mirada:.17,menton:.203,vuelo:.246,punta:.156,barba:.104}
];

export function rumboFila(i,pt,siguiente){
    return atan2(siguiente[0]-pt[0],siguiente[1]-pt[1])+espera[i].direccion;
}

// Una sola pieza con el borde de la cesta, el fondo y las varas. Las manos
// siguen las dos asas. Las cestas quedan vacías en todas las ramas del relato.
function cestaDeFila(b,cerrada){
    const n=20;
    const fila=(k,y,rx,rz,c)=>{
        const ini=b.xyz.length/3;
        for(let i=0;i<n;i++){
            const a=i*TAU/n, d=((i+k)%2?1:-1),m=1+d*.014;
            b.punto(rx*sin(a)*m,y,rz*cos(a)*m,c,1+.112*d+.15*cos(a*3));
        }
        if(ini)b.cosido(ini-n,n);
    };
    fila(0,-.141,.105,.068,0x865738);
    for(let i=0;i<=6;i++){
        const t=i/6;
        fila(i,-.137+.112*t,.111+.034*t,.074+.033*t,i%2?0xac7442:0xbd9159);
    }
    fila(1,-.022,.152,.113,0x815336);fila(0,-.009,.15,.113,0xce995b);
    fila(1,-.006,.137,.098,0xe3ba74);fila(0,-.023,.135,.097,0x8c5d36);
    fila(1,-.12,.101,.064,0x66402d);fila(0,-.12,.001,.001,0x6a422c);
    b.tapas(0,b.xyz.length/3-n,n);
    const trenza=(a,b2)=>b.barra(a,b2,.0058,0x93643a,5,.0066);
    if(cerrada){
        const asa=t=>[.145*cos(t),-.019+.126*sin(t),0];
        for(let j=0;j<10;j++)trenza(asa(PI*j/10),asa(PI*(j+1)/10));
    }else{
        for(const s of [-1,1]){
            const asa=t=>[s*(.137+.019*sin(t)),-.018+.054*sin(t),.045*cos(t)];
            for(let j=0;j<5;j++)trenza(asa(PI*j/5),asa(PI*(j+1)/5));
        }
    }
}

function bultoDeFila(t,gesto){
    const b=new Lote();
    if(gesto==='cesta'||gesto==='cesto'){
        cestaDeFila(b,gesto==='cesto');
    }else if(gesto==='paño'){
        // Pliegues de lienzo crudo atados con una tira de lana.
        for(let j=0;j<3;j++)b.bola(0,.025*(j-1),.006*sin(j),.136,.023,.076,0xbda883+j*0x0a0804,0,.02,j*.023);
        for(const x of [-.066,.064]){
            b.caja(x,.044,0,.017,.01,.105,0x894938);
            b.caja(x,.036,-.055,.017,.03,.012,0x824431,.45);
            b.caja(x,0,-.067,.017,.055,.009,0x7d402c);
            b.caja(x,-.036,-.055,.017,.03,.012,0x824431,-.45);
            b.caja(x,-.044,0,.017,.01,.105,0x894938);
        }
    }else if(gesto==='bolsa'){
        b.perfil([[-.117,.019,.019],[-.102,.04,.038],[-.067,.046,.041],[-.033,.018,.016],[-.017,.023,.022]],0x79452a,10,.057);
        b.perfil([[-.043,.032,.026],[-.037,.027,.022]],albero,10);
        b.barra([-.021,-.042,0],[.027,.009,0],.003,0xb28a56,4);
        b.barra([.021,-.042,0],[.027,.009,0],.003,0x986434,4);
    }else return null;
    const o=b.unir(t,'Puesto · '+gesto);
    if(gesto==='cesta'||gesto==='cesto')o.scale.setScalar(.89);
    muestras.delete(o.geometry);
    return o;
}

// La misma longitud hombro-codo y codo-palma que al cargar un saco.
// La articulación inferior conserva su orientación local al girar la manga.
function poseFila(t,h,br,perfil) {
    const {gesto,mirada,menton,indice}=perfil;
    const bulto=bultoDeFila(t,gesto);
    const u=v3(),v=v3(),e=v3(),q=new T.Quaternion();
    const abajo=v3(0,-1),palma=v3(0,-.287,-.008),a=.285,b=palma.length();
    palma.normalize();
    function brazo(i,x,y,z,ancho=.44,fondo=.47){
        const {superior,bajo,s}=br[i];
        u.set(x,y,z).sub(superior.position);
        const d=max(.025,min(a+b-.0001,u.length()));
        u.normalize();
        const avance=(a*a-b*b+d*d)/(2*d);
        const radio=Math.sqrt(max(0,a*a-avance*avance));
        e.set(s*ancho,-1,fondo);
        e.addScaledVector(u,-e.dot(u)).normalize().multiplyScalar(radio).addScaledVector(u,avance);
        superior.quaternion.setFromUnitVectors(abajo,v.copy(e).normalize());
        v.copy(u).multiplyScalar(d).sub(e).normalize();
        bajo.quaternion.copy(superior.quaternion).invert().multiply(q.setFromUnitVectors(palma,v));
    }
    let ajustado=false;
    return tiempo=>{
        const semilla=indice*5.7736+.34;
        const respira=sin(tiempo*(1.77+.08*indice)+semilla);
        const cambia=cos(tiempo*(.63+.03*indice)-semilla);
        const ciclo=(tiempo+2.47*indice)%(9.32+indice*.57);
        const mira=sat(min((ciclo-1.3)/.67,(4.4-ciclo)/.65));
        const giro=mira*mira*(3-2*mira);
        // Pequeños cambios de atención. Los dos pies siguen en el terreno.
        const consulta=indice%2?.61:-.52;
        const peso=sin(.57*tiempo+semilla);
        t.rotation.set(-.052+.011*respira-(indice===6?.115:0),-.23*mirada-.091*consulta*giro,.02*peso);
        t.position.x=.009*peso;
        h.rotation.set(-menton+.023*respira+.063*giro,-.77*mirada-.55*consulta*giro+.043*cambia,.029*peso);
        const y=.005*respira,z=.006*cambia;
        if(gesto==='cesta'){
            bulto.position.set(0,.093+y,-.255+z);
            brazo(0,-.136,.114+y,-.255+z);brazo(1,.136,.114+y,-.255+z);
        }else if(gesto==='cesto'){
            bulto.position.set(.055,-.018+y,-.258+z);
            brazo(0,-.252,-.169+y,-.097+z,.26);
            brazo(1,.055,.079+y,-.258+z);
        }else if(gesto==='paño'){
            bulto.position.set(-.013,.132+y,-.227+z);
            brazo(0,-.107,.072+y,-.246+z);brazo(1,.065,.189+y,-.257+z);
        }else if(gesto==='bolsa'){
            const alza=.035*giro;
            bulto.position.set(-.081,.143+y+alza,-.25+z);
            brazo(0,-.081,.143+y+alza,-.25+z);
            brazo(1,.157,.05+y,-.168,.31,.63);
        }else if(gesto==='brazos'){
            brazo(0,.047,.219+y,-.227+z,.57,-.27);
            brazo(1,-.031,.084+y,-.219+z,.67,-.27);
        }else if(gesto==='cinto'){
            brazo(0,-.16,.086+y,-.165,.34,.65);
            brazo(1,.231,-.182+y,-.087,.27);
        }else{
            brazo(0,.025,-.044+y,.229,.76,-.16);brazo(1,-.023,.102+y,.213,.79,-.04);
        }
        if(!ajustado){envolverFila(t,br,perfil.indice);ajustado=true;}
    };
}

export function personaFila(indice){
    const oficio={...espera[indice],indice};
    const nombre=oficio.paño[7]==='velo'||oficio.paño[7]==='cofia'?'vecina':'vecino';
    const f=oficio.paño.slice();
    f.oficio=oficio;
    const p=persona(nombre,f);
    p.name='Fila de Inés · '+(indice+1);
    return p;
}
// Ajustar una vez el paño a los dos brazos según el gesto de espera.
// Se usan planos de apoyo en cada sección. Las mangas no abren un agujero
// al cruzar los antebrazos y se mantiene el número de vértices original.
function envolverFila(t,br,indice){
    const g=t.geometry,{position:p,hilo}=g.attributes;
    const puntos=[];
    for(let k=0;k<p.count;k++)if(hilo.getW(k)%32===3)puntos.push(k);
    const extremos=br.map(({superior:a,bajo:b})=>{
        const e=b.position.clone().applyQuaternion(a.quaternion).add(a.position);
        return [a.position,e];
    });
    const original=g.attributes.normal.array.slice();
    const n=26;
    // En el mismo corte de lana, una orilla algo más larga en un hombro,
    // una punta hacia el pecho o una caída más recta rompen la simetría.
    const cruce=[0,-.047,.047,-.012,-.033,.038,.021][indice];
    const pico=[.043,.014,.011,.014,.014,.063,.063][indice];
    for(let u=0;u<puntos.length;u+=n){
        const altura=p.getY(puntos[u]);
        const y=u<4*n ? altura-max(abs(cruce),pico)*.71 : altura;
        if(y>.413)continue;
        const apoyo=extremos.map(([a,b])=>{
            const subida=max(.012,a.y-b.y);
            const f=sat((a.y-y)/subida);
            const lado=mix(a.x,b.x,f),largo=mix(a.z,b.z,f);
            const r=.074+.013*f;
            return {lado,largo,r,dx:(b.x-a.x)/subida,dz:(b.z-a.z)/subida};
        });
        const brazo=sat((.43-altura)/.12);
        const filas=puntos.slice(u,u+n);
        // Una envolvente convexa retiene los pliegues del bajo. La amplitud
        // de la manga se ajusta a su inclinación, también en el perfil.
        const guias=[];
        for(let j=0;j<n*2;j++){
            const a=j*PI/n,x=sin(a),z=cos(a);
            let tela=0;
            for(let i=0;i<n;i++){
                const k=filas[i],escala=i%2?1.036:1-.7*.036;
                tela=max(tela,(x*p.getX(k)+z*p.getZ(k))/escala);
            }
            let borde=tela;
            for(const c of apoyo){
                const alcance=c.r*hypot(1,x*c.dx+z*c.dz);
                borde=max(borde,c.lado*x+c.largo*z+alcance+.009);
            }
            guias.push([x,z,mix(tela,borde,brazo)]);
        }
        for(const [i,k]of filas.entries()){
            const x=p.getX(k),z=p.getZ(k),escala=i%2?1.036:1-.7*.036;
            let limite=1.66;
            for(const [a,b,d]of guias){
                const l=x*a+z*b;
                if(l>1e-7)limite=min(limite,d*escala/l);
            }
            if(u<4*n){
                const a=i*TAU/n;
                const alturaBajo=altura+cruce*sin(a)-pico*max(0,1-abs(a-PI));
                p.setY(k,alturaBajo);
            }
            if(limite>1.0001){
                p.setX(k,x*limite);p.setZ(k,z*limite);
                hilo.setX(k,x*limite);hilo.setZ(k,z*limite);
            }
        }
    }
    g.computeVertexNormals();
    const nn=g.attributes.normal;
    for(const k of puntos){
        const i=k*3;
        original[i]=nn.getX(k);original[i+1]=nn.getY(k);original[i+2]=nn.getZ(k);
    }
    nn.array.set(original);
}
