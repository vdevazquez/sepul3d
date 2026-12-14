import {arboleda} from './arboleda.js'
// Posición y silueta horizontal de referencia PNOA MA julio de 2023.
// Alzados de vegetación contrastados con LiDAR de 2025 en Pruebas/Figuras/Alzado.
// Los turismos son modelos interpretativos sin matrícula, fabricante ni ocupantes.
import * as T from 'three';
import {copasLadera} from '../Arte/Subida/Ladera/ramaje.js';
import {copasCierre} from '../Arte/Subida/Frentes/Bordes/Copas/Curva/ramaje.js';
import lecturas from '../Arte/Geometria/objetos_pnoa.json' with {type:'json'};
import alzados from './cotasVuelo.json' with {type:'json'};
import {sueloVisual} from './figuras.js';

const {PI,abs,min,max,sin,cos,hypot,sqrt}=Math,tau=PI*2;
const mezclar=(a,b,f)=>a+(b-a)*f,limite=(a,b,c)=>min(c,max(b,a));
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),Q=()=>new T.Quaternion(),Y=V(0,1,0);
const semilla=n=>()=>{n=n*16807%2147483647;return n/2147483647};
const colores=new Map();
function tono(c){
    if(c.isColor)return c;
    if(!colores.has(c))colores.set(c,new T.Color(c));
    return colores.get(c);
}
function parte(objeto,nombre,padre){
    objeto.name=nombre;padre.add(objeto);
    if(objeto.isMesh)objeto.castShadow=objeto.receiveShadow=true;
    return objeto;
}

// Las piezas opacas de cada subconjunto se dibujan en una llamada.
class Pieza {
    xyz=[];rgb=[];tri=[];
    vert(p,c,luz=1){
        const {r,g,b}=tono(c);
        this.rgb.push(r*luz,g*luz,b*luz);
        return this.xyz.push(p.x,p.y,p.z)/3-1;
    }
    cara(a,b,c,d,color,l=1){
        const i=this.vert(a,color,l);
        this.vert(b,color,l);this.vert(c,color,l);this.vert(d,color,l);
        this.tri.push(i,i+1,i+2,i,i+2,i+3);
    }
    banda(j,n){
        for(let i=0;i<n;i++){
            const a=j+i,b=j+(i+1)%n;
            this.tri.push(a,a+n,b,b,a+n,b+n);
        }
    }
    cerrar(j,n,arriba){
        for(let i=1;i<n-1;i++){
            if(arriba)this.tri.push(j,j+i+1,j+i);
            else this.tri.push(j,j+i,j+i+1);
        }
    }
    varilla(p,q,r,s,c,n=6){
        const v=q.clone().sub(p).normalize();
        const u=(abs(v.x)>.85?V(0,0,1):V(1)).cross(v).normalize();
        const w=u.clone().cross(v).normalize();
        const j=this.xyz.length/3,aux=V();
        for(const [a,radio] of [[p,r],[q,s]])for(let i=0;i<n;i++){
            const t=tau*(i+.5)/n;
            this.vert(aux.copy(a).addScaledVector(u,radio*cos(t)).addScaledVector(w,radio*sin(t)),c,.89+.18*(i%2));
        }
        this.banda(j,n);this.cerrar(j,n,false);this.cerrar(j+n,n,true);
    }
    // Secciones con esquinas redondeadas. Altura, anchura, largo, centro Z, radio.
    chapa(x,secciones,c){
        const j=this.xyz.length/3,n=16;
        for(const [y,b,l,z,r=0,brillo=1] of secciones){
            for(let i=0;i<4;i++)for(let k=0;k<4;k++){
                const a=(i+k/3)*PI/2;
                const f=(i===0||i===3)?1:-1,d=i<2?1:-1;
                this.vert(V(x+(b*.5-r)*f+r*cos(a),y,z+(l*.5-r)*d+r*sin(a)),c,brillo);
            }
        }
        for(let i=1;i<secciones.length;i++)this.banda(j+(i-1)*n,n);
        this.cerrar(j,n,false);this.cerrar(j+(secciones.length-1)*n,n,true);
    }
    bloque(c,x,y,z,w,h,d){
        const a=x-w/2,b=x+w/2,i=y-h/2,j=y+h/2,u=z-d/2,v=z+d/2;
        const A=V(a,i,u),B=V(b,i,u),C=V(b,i,v),D=V(a,i,v),E=V(a,j,u),F=V(b,j,u),G=V(b,j,v),H=V(a,j,v);
        this.cara(A,B,C,D,c,.66);this.cara(E,H,G,F,c);
        this.cara(A,E,F,B,c);this.cara(B,F,G,C,c);this.cara(C,G,H,D,c);this.cara(D,H,E,A,c);
    }
    geo(){
        const g=new T.BufferGeometry();
        g.setAttribute('position',new T.Float32BufferAttribute(this.xyz,3));
        g.setAttribute('color',new T.Float32BufferAttribute(this.rgb,3));
        g.setIndex(this.tri);
        g.computeVertexNormals();
        return g;
    }
}

function colocar(o,padre){
    const g=parte(new T.Group(),o.id,padre);
    const a=o.azimut*PI/180,c=cos(a),s=sin(a),z0=sueloVisual([o.x,o.y]);
    g.position.set(o.x,z0,-o.y);g.rotation.y=-a;
    const suelo=(x,z)=>sueloVisual([o.x+c*x-s*z,o.y-s*x-c*z])-z0;
    g.userData.centro=[o.x+437250,o.y+4572050,z0+900];
    g.userData.largo=o.largo;g.userData.ancho=o.ancho;g.userData.alto=alzados[o.id].alto;
    return [g,suelo];
}

// La llanta se construye una vez para las doce instancias. El origen coincide
// con el centro de la superficie de rodadura, y +X mira hacia fuera.
const pasos=32,r0=.302,anchoNeumatico=.184;
function rueda(){
    const b=new Pieza(),negro=0x202327,metal=0xa9aba8,acero=0x68706e;
    const polar=(x,r,t)=>V(x,r0-cos(t)*r,sin(t)*r);
    const perfil=[[-.09,.17],[-.094,.25],[-.081,.288],[-.065,r0],[.065,r0],[.081,.288],[.094,.25],[.09,.171]];
    for(let i=0;i<pasos;i++){
        const a=tau*i/pasos,v=tau*(i+1)/pasos;
        for(let j=1;j<perfil.length;j++){
            const [x,r]=perfil[j-1],[u,q]=perfil[j];
            b.cara(polar(x,r,a),polar(u,q,a),polar(u,q,v),polar(x,r,v),negro,j===4?.76:1);
        }
    }
    b.varilla(V(-.078,r0),V(.082,r0),.18,.18,0x43484a,22);
    b.varilla(V(.08,r0),V(.095,r0),.057,.046,metal,12);
    for(let i=0;i<12;i++){
        const a=tau*i/12;
        b.cara(polar(.092,.042,a-.19),polar(.092,.042,a+.19),polar(.088,.17,a+.129),polar(.088,.17,a-.17),i%2?acero:metal);
        const t=tau*(i+1)/12;
        b.cara(polar(.09,.158,a),polar(.09,.158,t),polar(.09,.18,t),polar(.09,.18,a),metal);
    }
    return b.geo();
}
function carroceria(o,r,e,alto){
    const b=new Pieza(),cristal=new Pieza();
    const l=o.largo,w=o.ancho,H=alto,pintura=tono(o.color),negro=0x242c2e;
    const base=2*r+.019,ancho=w*.952;
    const frente=-l*.286,cola=l*(l>4.18?.378:.415),cintura=.884+(r-.3)*.65;
    b.chapa(0,[[base-.069,w*.90,l*.984,0,.191,.55],[base+.023,ancho,l,0,.207,.89],
        [cintura-.098,ancho,l*.99,.003,.195],[cintura-.017,w*.91,l*.939,.016,.147,1.04]],pintura);
    b.bloque(negro,0,.205,0,w*.77,.098,l*.846);
    const dist=e-r-.024;
    b.chapa(0,[[.215,w*.858,dist*2,0,.061,.55],[.31,w*.921,dist*2,0,.042,.85],
        [base+.05,ancho,dist*2,0,.024]],pintura);
    // Faldones, paragolpes, ópticas y embocaduras de los pasos de rueda.
    for(const j of [-1,1]){
        const cap=l*.5-e-r-.028,cz=j*(l*.493-cap*.5);
        b.chapa(0,[[.219,w*.841,cap*.95,cz,.081,.65],[.394,w*.937,cap,cz,.086,.92],
            [base+.043,w*.947,cap,cz,.077]],pintura);
        b.bloque(negro,0,.334,j*l*.491,w*.715,.095,.026);
        if(j<0){
            b.bloque(negro,0,.666,-l*.5+.002,w*.486,.128,.021);
            for(let k=0;k<3;k++)b.bloque(0x656765,0,.617+k*.044,-l*.5-.007,w*.457,.006,.003);
        }else{
            b.bloque(0x4d5659,0,.584,j*l*.492,w*.254,.086,.019);
            b.bloque(negro,0,.775,j*l*.488,.154,.018,.036);
        }
        for(const s of [-1,1]){
            // Moldura, reflector y luz de giro siguen la curvatura del frontal.
            const optica=(x,y,d)=>V(s*w*x,y,j*(l*.5+d));
            const focos=(a,y0,c,d,e,f,g,h,q,alza=.011)=>{
                const F=(x,y)=>optica(x,y,alza-.14*max(0,x-.36)-abs(y-.661)*.05);
                b.cara(F(a,y0),F(c,d),F(e,f),F(g,h),q);
            };
            focos(.228,.625,.445,.661,.438,.798,.236,.751,negro);
            focos(.245,.642,.402,.674,.401,.776,.245,.744,j<0?0xb5c6cb:0x8e2a20,.015);
            focos(.404,.675,.437,.676,.431,.783,.404,.778,j<0?0xc69343:0xd54d2d,.016);
            b.bloque(j<0?0xb6c4cc:0x992d21,s*w*.302,.395,j*l*.493,w*.098,.029,.019);
            for(let i=0;i<14;i++){
                const f=k=>PI*(k/14-.5);
                const v=(t,q)=>V(s*(ancho*.5+.005),r+cos(t)*q,j*e+sin(t)*q);
                const a=f(i),d=f(i+1),u=v(a,r+.052),q=v(d,r+.052);
                b.cara(v(a,r+.019),u,q,v(d,r+.019),negro,.84);
                const tope=p=>V(s*(ancho*.5+.002),.709,p.z);
                const aa=u.clone().setX(s*(ancho*.5+.002)),dd=q.clone().setX(s*(ancho*.5+.002));
                b.cara(aa,tope(aa),tope(dd),dd,pintura,.921);
                b.cara(v(a,r+.019),v(d,r+.019),v(d,r+.019).setX(s*w*.306),v(a,r+.019).setX(s*w*.306),negro,.38);
            }
        }
    }
    const techoI=frente+l*.186,techoF=cola-l*(l>4.18?.123:.081);
    const nivel=H-.073;
    cristal.chapa(0,[[cintura-.037,w*.918,cola-frente,(cola+frente)/2,.118,.63],
        [cintura+.024,w*.886,cola-frente-.034,(cola+frente)/2,.097],
        [nivel,w*.773,techoF-techoI,(techoI+techoF)/2,.129,1.46]],0x38494d);
    b.chapa(0,[[nivel-.013,w*.797,techoF-techoI+.044,(techoI+techoF)/2,.123],
        [H-.022,w*.755,techoF-techoI-.028,(techoI+techoF)/2,.139,1.04],
        [H,w*.68,techoF-techoI-.125,(techoI+techoF)/2,.133]],pintura);
    for(const s of [-1,1]){
        const a=x=>s*w*x;
        // Montantes, junturas y retrovisores dentro de la anchura registrada.
        for(const [z,d,grosor,c] of [[frente+.084,techoI+.067,.041,pintura],[.078,.092,.047,negro],[cola-.085,techoF-.062,.061,pintura]])
            b.varilla(V(a(.441),cintura-.018,z),V(a(.389),nivel,d),grosor,grosor*.93,c);
        b.bloque(negro,a(.456),cintura-.027,(cola+frente)*.5,.024,.033,cola-frente-.022);
        // Las juntas siguen el ancho de cada sección para no cortar la chapa.
        const perfil=[[.266,.448],[.315,.464],[base+.009,.478],[cintura-.098,.478],[cintura-.029,.46]];
        for(const z of [-dist+.082,.078,dist-.082]){
            const tira=(k,dz,acercar=0)=>V(a(perfil[k][1]),perfil[k][0],z+dz+acercar);
            for(let k=1;k<perfil.length;k++){
                const sesgo=i=>z<-.15?-.071*i/4:z>.15?.15*i/4:0;
                b.cara(tira(k-1,-.004,sesgo(k-1)),tira(k-1,.004,sesgo(k-1)),
                    tira(k,.004,sesgo(k)),tira(k,-.004,sesgo(k)),0x4c5556);
            }
        }
        b.bloque(0x343938,a(.437),.236,0,.022,.032,dist*1.98);
        for(const z of [-.04,l*.204]){
            b.bloque(0x535553,a(.477),.772,z,.019,.032,.141);
            b.bloque(pintura,a(.483),.779,z,.015,.029,.127);
        }
        b.varilla(V(a(.431),.925,-l*.183),V(a(.47),.953,-l*.172),.022,.024,negro);
        b.chapa(a(.46),[[.934,.128,.099,-l*.173,.041,.65],[1.004,.13,.115,-l*.174,.041],[1.03,.099,.085,-l*.176,.03]],pintura);
        b.bloque(0x354144,a(.46),.979,-l*.173+.054,.119,.052,.009);
    }
    return [b.geo(),cristal.geo()];
}
function turismo(o,padre,ruedas,material,vidrio){
    const [g,suelo]=colocar(o,padre);
    const r=o.largo<3.6?.281:o.largo>4.3?.314:.302;
    const t=o.ancho*.5-anchoNeumatico*.5-.015,e=o.largo*.308;
    const gx=(suelo(t,e)+suelo(t,-e)-suelo(-t,e)-suelo(-t,-e))/(4*t);
    const gz=(suelo(t,e)+suelo(-t,e)-suelo(t,-e)-suelo(-t,-e))/(4*e);
    const q=Q().setFromUnitVectors(Y,V(-gx,1,-gz).normalize());
    const apoyos=[],a=V(),b=V(),v=V(),escala=V(1,r/r0,r/r0);
    for(const i of [-1,1])for(const j of [-1,1]){
        const centro=V(i*t,0,j*e);
        let y=-Infinity,contacto;
        // Intersección de las bandas inferiores del neumático con el mismo
        // suelo triangulado que usa el personaje. Cada rueda tiene su calce.
        for(const x of [-.065,-.0325,0,.0325,.065])for(let n=-2;n<=1;n++){
            const arco=(u,k)=>u.set(x,r-r*cos(tau*k/pasos),r*sin(tau*k/pasos)).add(centro).applyQuaternion(q);
            arco(a,n);arco(b,n+1);
            for(let k=0;k<=8;k++){
                v.lerpVectors(a,b,k/8);
                const alza=suelo(v.x,v.z)-v.y;
                if(alza>y){y=alza;contacto=[v.x,v.z]}
            }
        }
        const giro=q.clone().multiply(Q().setFromAxisAngle(Y,i<0?PI:0));
        const M=new T.Matrix4().compose(centro.clone().applyQuaternion(q).addScaledVector(Y,y),giro,escala);
        apoyos.push({y,contacto});
        ruedas.push({o:g,local:M,id:o.id,contacto});
    }
    const media=apoyos.reduce((s,v)=>s+v.y*.25,0);
    const [paneles,ventanas]=carroceria(o,r,e,alzados[o.id].alto);
    for(const [geo,mat,n] of [[paneles,material,'Carrocería'],[ventanas,vidrio,'Cristales']]){
        const m=parte(new T.Mesh(geo,mat),n,g);
        m.quaternion.copy(q);m.position.y=media;
    }
    g.userData.pendientes=[gx,gz];g.userData.suspension=apoyos.map(({y})=>y-media);
}

// Oclusión de contacto para la vista web. Una pasada calada sobre los mismos
// triángulos del terreno, con mayor densidad bajo las doce bandas de rodadura.
function apoyoVisual(coches){
    const xyz=[],uv=[],idx=[],n=112,pixeles=new Uint8Array(n*n*4);
    for(let i=0;i<n;i++)for(let j=0;j<n;j++){
        const X=abs((j+.5)/n-.5)*1.8,Z=abs((i+.5)/n-.5)*1.8;
        const cuerpo=.58*Math.exp(-((X/.465)**4+(Z/.472)**6));
        const pie=.73*Math.exp(-(((X-.439)/.091)**2+((Z-.308)/.048)**2));
        const k=(i*n+j)*4;
        pixeles[k]=pixeles[k+1]=pixeles[k+2]=255;pixeles[k+3]=min(209,255*(cuerpo+pie));
    }
    const tx=new T.DataTexture(pixeles,n,n);
    tx.magFilter=T.LinearFilter;tx.minFilter=T.LinearMipmapLinearFilter;tx.generateMipmaps=true;tx.needsUpdate=true;
    for(const g of coches.children){
        if(!g.isGroup)continue;
        const L=g.userData.largo,W=g.userData.ancho,alfa=g.rotation.y;
        const x0=g.position.x,z0=g.position.z,c=cos(alfa),s=sin(alfa);
        const cols=16,mitad=cols/2,ini=xyz.length/3;
        const a=Math.round(2*x0)*.5,b=Math.round(2*z0)*.5;
        for(let i=0;i<=cols;i++)for(let j=0;j<=cols;j++){
            const x=a+(j-mitad)*.5,z=b+(i-mitad)*.5;
            const X=(x-x0)*c-(z-z0)*s,Z=(x-x0)*s+(z-z0)*c;
            xyz.push(x,sueloVisual([x,-z]),z);
            uv.push(.5+X/(W*1.8),.5+Z/(L*1.8));
            if(i<cols&&j<cols){
                const k=ini+i*(cols+1)+j;
                idx.push(k,k+cols+1,k+1,k+1,k+cols+1,k+cols+2);
            }
        }
    }
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
    geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    geo.setIndex(idx);
    const mat=new T.MeshBasicMaterial({transparent:true,map:tx,color:0x17191b,depthWrite:false,
        polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-5});
    const apoyo=parte(new T.Mesh(geo,mat),'Sombra bajo la carrocería',coches);
    apoyo.castShadow=apoyo.receiveShadow=false;apoyo.userData.soloWeb=true;
}

// Ramilla calada, generada aquí sin imágenes externas. Las hojas se dibujan en
// una textura común con nervio central, bordes y variación de luz en el limbo.
function textura(){
    const n=256,rgba=new Uint8Array(n*n*4),azar=semilla(321877);
    // El color bajo alfa cero evita filetes negros al reducir la textura.
    for(let i=0;i<rgba.length;i+=4){rgba[i]=182;rgba[i+1]=202;rgba[i+2]=148;}
    function pinta(x,y,dir,r,w,l,rama){
        const c=cos(dir),s=sin(dir),an=abs(r*c)+abs(w*s),al=abs(r*s)+abs(w*c);
        const inicioX=max(0,Math.floor(x-an)),finX=min(n-1,Math.ceil(x+an));
        const inicioY=max(0,Math.floor(y-al)),finY=min(n-1,Math.ceil(y+al));
        for(let j=inicioY;j<=finY;j++)for(let i=inicioX;i<=finX;i++){
            const u=((i-x)*c+(j-y)*s)/r,v=(-(i-x)*s+(j-y)*c)/w;
            const borde=rama?1:1-u*u-.046*sin(27*u+4*v);
            if(abs(v)>borde||abs(u)>1)continue;
            const k=(j*n+i)*4;
            const luz=rama?.59:.84+.108*u+.054*v+.17*(abs(v)<.068)+.047*abs(sin(v*6-u*18));
            rgba[k]=min(255,l*luz*(rama?316:238));
            rgba[k+1]=min(255,l*luz*(rama?198:251));
            rgba[k+2]=min(255,l*luz*(rama?126:192));
            rgba[k+3]=255;
        }
    }
    function palo(x,y,u,v,r){
        pinta((x+u)*.5,(y+v)*.5,Math.atan2(v-y,u-x),hypot(x-u,y-v)*.5+1,r,.92,true);
    }
    palo(n*.50,n*.025,n*.48,n*.85,2.1);
    for(let i=0;i<13;i++){
        const s=i%2?1:-1,f=i/13;
        const x=n*(.5-f*.02),y=n*(.08+.67*f);
        const a=PI*.5+s*(.64+.65*azar())*(1-.37*f);
        const r=n*(.21+.215*sqrt(1-abs(2*f-1)))*(.81+.19*azar());
        const dx=r*cos(a),dy=r*sin(a);
        palo(x,y,x+dx,y+dy,1.24);
        for(let j=1;j<=10;j++) {
            const t=j/10;
            const ang=a+(j===10?0:(j%2?1:-1)*(.49+.69*azar()));
            const largo=(.056+.031*azar())*n;
            pinta(x+dx*t+cos(ang)*largo*.87,y+dy*t+sin(ang)*largo*.87,ang,largo,largo*(.32+.17*azar()),.74+.48*azar(),false);
        }
    }
    const tx=new T.DataTexture(rgba,n,n);
    tx.magFilter=T.LinearFilter;tx.minFilter=T.LinearMipmapLinearFilter;
    tx.generateMipmaps=true;tx.needsUpdate=true;
    return tx;
}
function superficieHojas(){
    // Dos pliegues cruzados evitan una silueta plana en un giro de cámara.
    const g=new T.PlaneGeometry(1,1,2,2);
    const p=g.attributes.position;
    for(let i=0;i<p.count;i++){
        const u=p.getX(i),v=p.getY(i);
        p.setZ(i,.125-.43*u*u-.26*v*v+.09*sin(u*4+v*2));
    }
    g.computeVertexNormals();
    return g;
}
function arbol(o,padre,hoja,hojas,corteza){
    const [g,suelo]=colocar(o,padre);
    const {alto,base,sectores,apoyo}=alzados[o.id],b=new Pieza();
    const rng=semilla(21371+15707*Number(o.id.slice(-2))),azar=()=>rng()-.5;
    const rx=o.ancho*.5,rz=o.largo*.5,espesor=alto-base;
    const raiz=min(1,max(.74,(alto+rx+rz)/14));
    const madera=0x5e4937,ramas=0x63503e;
    const punto=(a,r,y)=>V(cos(a)*r*rx,y,sin(a)*r*rz);
    // El pie del tronco sigue la pendiente bajo cada punto de su perímetro.
    const N=15;let alturaRaiz=0;
    const contorno=[];
    for(let i=0;i<N;i++) {
        const a=tau*i/N,r=raiz*(.216+(i%3===0?.077:.011)*rng()),x=r*cos(a),z=r*sin(a);
        const y=suelo(x,z);
        alturaRaiz=max(y,alturaRaiz);
        contorno.push([x,y,z]);
    }
    const cuello=alturaRaiz+.22,horquilla=max(cuello+.23,base*.672);
    const extremos=[V(),V(azar()*.084,cuello,azar()*.114),V(azar()*.184,horquilla,azar()*.18),
        V(azar()*.235,base+.24*espesor,azar()*.21),V(azar()*.408,base+.61*espesor,azar()*.36)];
    const grosores=[1,.775,.617,.426,.21];
    for(let j=0;j<extremos.length;j++){
        for(let i=0;i<N;i++){
            const [x,y,z]=contorno[i],t=grosores[j];
            const q=extremos[j].clone().add(V(x*t,j===0?y-.014:0,z*t));
            b.vert(q,madera,(.64+.38*rng())*(j===0?.64:1));
        }
        if(j)b.banda(N*(j-1),N);
    }
    b.cerrar(0,N,false);b.cerrar((extremos.length-1)*N,N,true);
    // La altura sectorial se suaviza entre las ocho bandas del vuelo.
    function altura(a) {
        if(!sectores)return alto;
        const u=((a%tau+tau)%tau)*8/tau;
        const i=Math.floor(u),j=(i+1)%8;
        const h=mezclar(sectores[i]??alto,sectores[j]??alto,u-i);
        return limite(h,base+.33*espesor,alto);
    }
    const puntas=[];
    const cantidad=max(15,min(27,Math.round(rx*rz+10)));
    for(let i=0;i<cantidad;i++){
        const a=i*2.39996+.24*azar(),k=i/(cantidad-1);
        const f=.13+.79*k,radial=(.66+.23*rng())*sqrt(1-(2*k-1)**2*.52);
        const tope=altura(a);
        const h=mezclar(base,tope,f);
        const punta=punto(a,radial,h);
        // Cada brazo arranca a otra cota del fuste. El desplazamiento
        // angular evita que todas las ramas inferiores dibujen una corona.
        const tramo=limite(1.84+2.06*k+.148*sin(i*1.713),1.6,3.98);
        const j=Math.floor(tramo);
        const origen=V().lerpVectors(extremos[j],extremos[j+1],tramo-j);
        const p=V().lerpVectors(origen,punta,.39+.117*sin(i*4.884));
        p.y-=min(.258,(h-origen.y)*(.24+.08*sin(i*1.42)));
        p.x+=.194*sin(i*6.192);p.z+=.255*cos(i*7.155);
        const c=V().lerpVectors(p,punta,.57).add(V(azar()*.22,-.134,azar()*.2));
        const grueso=(.076-k*.021)*raiz;
        b.varilla(origen,p,grueso,grueso*.78,madera,6);
        b.varilla(p,c,grueso*.86,grueso*.52,madera,5);
        b.varilla(c,punta,grueso*.59,.012,ramas,5);
        puntas.push(punta);
        for(const lado of [-1,1]){
            const ang=a+lado*(.184+rng()*.255);
            const d=punto(ang,radial*(.75+.32*rng()),mezclar(base,altura(ang),limite(f+.23*azar(),.094,.891)));
            b.varilla(lado===1?p:c,d,.027,.009,ramas,4);
            puntas.push(d);
        }
    }
    parte(new T.Mesh(b.geo(),corteza),'Tronco, raíces y ramificación',g);
    const hojasBase=tono(o.color),otonal=tono(0xb6893e);
    const l=parte(new T.LOD(),'Ramillas por distancia',g);
    const puntos=hoja.attributes.position;
    const total=Math.round(limite(rx*rz*57,314,886));
    for(const [distancia,proporcion,tam] of [[0,1,1],[24,.34,1.50],[56,.125,2.22]]){
        const n=Math.ceil(total*proporcion);
        // En primer plano basta con seis de cada diez brotes. Conservar
        // la secuencia pseudoaleatoria deja estables los niveles más lejanos.
        const activos=distancia===0?Math.ceil(n*.61):n;
        const brotes=new T.InstancedMesh(hoja,hojas,activos);
        brotes.name='Hojas a '+distancia+' m';
        const escala=V(),medio=V(),giro=Q(),m=new T.Matrix4(),v=V(),color=new T.Color();
        for(let i=0;i<n;i++){
            const p=puntas[i%puntas.length];
            const a=i*2.39996+.92*azar(),f=azar()*1.95;
            const radial=sqrt(1-f*f)*(.31+.695*sqrt(rng()));
            const y=mezclar(base,altura(a),.5+.5*f);
            medio.copy(p).add(V(azar()*rx*.47,azar()*espesor*.3,azar()*rz*.43));
            if(i%4===0)medio.copy(punto(a,radial,y));
            if(i===1)medio.set(-.05,alto,.21);
            const largo=tam*(.78+.584*rng())*limite(espesor*.30,.77,1.115);
            escala.set(largo*(.79+.356*rng()),largo,largo*(.81+.4*rng()));
            giro.setFromEuler(new T.Euler(azar()*2.2,a,azar()*2.55,'YXZ'));
            m.makeRotationFromQuaternion(giro).scale(escala);
            let ex=0,ez=0,abajo=0,arriba=0;
            for(let j=0;j<puntos.count;j++){
                v.fromBufferAttribute(puntos,j).applyMatrix4(m);
                ex=max(ex,abs(v.x));ez=max(ez,abs(v.z));abajo=max(abajo,-v.y);arriba=max(arriba,v.y);
            }
            // En el último nivel un recorte estrecho puede ser menor que
            // una ramilla inclinada. Reducir el plano conserva la envolvente.
            const factor=min(1,(rx-.15)/ex,(rz-.15)/ez);
            if(factor<1){
                m.scale(V(factor,factor,factor));
                ex*=factor;ez*=factor;arriba*=factor;abajo*=factor;
            }
            const ladoX=max(.15,rx-ex),ladoZ=max(.15,rz-ez);
            const fuera=max(1,hypot(medio.x/ladoX,medio.z/ladoZ));
            medio.x/=fuera;medio.z/=fuera;
            const radialLocal=hypot(medio.x/rx,medio.z/rz);
            const objetivo=mezclar(alto,altura(Math.atan2(medio.z/rz,medio.x/rx)),min(1,radialLocal*1.5));
            const h=objetivo-.16*(objetivo-base)*radialLocal**2;
            medio.y=min(max(medio.y,base+abajo*.68),h-arriba);
            if(i===1)medio.y=alto-arriba;
            const k=limite((medio.y-base)/espesor,0,1);
            const dorado=rng()>.866;
            color.copy(hojasBase).lerp(otonal,dorado?.3+.52*rng():.02+.061*rng());
            color.multiplyScalar((.858+1.09*k)*(.72+.674*rng()));
            if(i<activos){m.setPosition(medio);brotes.setMatrixAt(i,m);brotes.setColorAt(i,color);}
        }
        brotes.castShadow=brotes.receiveShadow=true;
        brotes.computeBoundingSphere();
        l.addLevel(brotes,distancia,.12);
    }
    g.userData.apoyo=apoyo;
    g.userData.cuello=contorno;
}

export function flight(scene){
    const coches=parte(new T.Group(),'Aparcados · julio de 2023',scene);
    const copas=parte(new T.Group(),'Copas · julio de 2023',scene);
    const chapa=new T.MeshStandardMaterial({vertexColors:true,roughness:.43,metalness:.18,side:T.DoubleSide});
    const cristal=new T.MeshStandardMaterial({vertexColors:true,roughness:.19,metalness:.22});
    const corteza=new T.MeshStandardMaterial({vertexColors:true,roughness:.96});
    const hojas=new T.MeshLambertMaterial({map:textura(),alphaTest:.34,side:T.DoubleSide});
    hojas.shadowSide=T.DoubleSide;
    const hoja=superficieHojas(),ruedas=[];
    const seto=parte(new T.Group(),'Vegetación · cierre de El Salvador · 2025',scene);
    copasCierre(T,seto,hoja,hojas,Pieza,corteza);
    copasLadera(T,seto,hoja,hojas,Pieza,corteza);
    for(const o of lecturas) {
        if(o.conflicto)continue;
        if(o.tipo==='vehiculo')turismo(o,coches,ruedas,chapa,cristal);
        else arbol(o,copas,hoja,hojas,corteza);
    }
    const conjunto=parte(new T.InstancedMesh(rueda(),new T.MeshStandardMaterial({
        vertexColors:true,roughness:.779,side:T.DoubleSide}),ruedas.length),'Neumáticos y llantas',coches);
    conjunto.userData.apoyos=[];
    for(let i=0;i<ruedas.length;i++){
        const {o,local,id,contacto}=ruedas[i];
        o.updateMatrix();
        conjunto.setMatrixAt(i,new T.Matrix4().multiplyMatrices(o.matrix,local));
        conjunto.userData.apoyos.push({id,contacto});
    }
    conjunto.computeBoundingSphere();
    apoyoVisual(coches);
    const activar=(vehiculos,vegetacion)=>{coches.visible=!!vehiculos;copas.visible=seto.visible=!!vegetacion};
    activar.vegetacion=arboleda(scene);
    activar.vegetacion(false);
    activar.capas={coches,copas,conjunto,seto};
    activar(false,false);
    return activar;
}
