/** Estudio opcional de Elvira para un actor del juego ya animado.
 * Activar entre Stage.draw y la inspección de la cámara, luego restaurar.
 * Las coordenadas de las prendas están en los ejes locales de su hueso.
 * No modifica la geometría compartida, los límites del mapa ni la partida.
 */
export function vestuario(actor) {
    const cabeza=actor.getObjectByName('Cabeza y tocado')
    const tronco=actor.getObjectByName('Jubón, manto y cinto')
    const saya=actor.getObjectByName('Saya y bajos')
    const brazos=tronco.children.filter(o=>o.name==='Manga').map((o,i)=>({
        alto:o,ante:o.getObjectByName('Antebrazo y mano'),lado:i===0?-1:1
    }))
    if(!cabeza||!tronco||!saya||brazos.length!==2)throw Error('Falta el esqueleto de Elvira')
    const {abs,sin,cos,min,max,sqrt,exp,PI,atan2,hypot}=Math, vuelta=2*PI
    const V=(...a)=>new cabeza.position.constructor(...a)
    const Q=()=>new cabeza.quaternion.constructor()
    const Attr=cabeza.geometry.attributes.position.constructor
    const geometria=()=>new cabeza.geometry.constructor()
    const limite=(u,a=0,b=1)=>max(a,min(b,u))
    const mezcla=(a,b,u)=>a+(b-a)*u
    const curva=u=>u*u*(3-2*u)
    const campana=(x,y)=>exp(-x*x-y*y)
    const colores=new Map()
    const color=t=>{
        if(!colores.has(t))colores.set(t,cabeza.material.color.clone().setHex(t))
        return colores.get(t)
    }
    const lino=0xead8b4, sombra=0xb29c7b, pelo=0x432a22, reflejo=0x633e2a, oscuro=0x34211e,
        piel=0xc08461, rubor=0xb27659, labio=0x914936, labioBajo=0xb76c54, peloCeja=0x503225,
        metal=0xbf8c4c, rubia=0x923727, tinte=0x2d5157, galon=0xb67c43, nuez=0x614133
    const gesto={ojos:[],boca:[],cejas:[]}
    class Tela {
        constructor() {this.p=[];this.c=[];this.h=[];this.t=[];this.anterior=null}
        punto(x,y,z,tinte,tipo,tono=1,u=x,v=y,w=z){
            const c=color(tinte)
            this.c.push(c.r*tono,c.g*tono,c.b*tono)
            this.h.push(u,v,w,tipo)
            return this.p.push(x,y,z)/3-1
        }
        unir(inicio,n,abierto=false,invertir=false){
            for(let j=0;j<n-(abierto?1:0);j++){
                const a=inicio+j,b=inicio+(j+1)%n
                if(invertir)this.t.push(a,b+n,b,a,a+n,b+n)
                else this.t.push(a,b,b+n,a,b+n,a+n)
            }
        }
        tapa(a,b,n){
            for(let j=1;j<n-1;j++)this.t.push(a,a+j+1,a+j,b,b+j,b+j+1)
        }
        superficie(n,m,muestreo,cerrar=false){
            const inicio=this.p.length/3
            for(let i=0;i<m;i++){
                for(let j=0;j<n;j++)muestreo.call(this,j*vuelta/n,i,j)
                if(i)this.unir(inicio+(i-1)*n,n)
            }
            if(cerrar)this.tapa(inicio,inicio+n*(m-1),n)
        }
        ovalo(x,y,z,rx,ry,rz,tinte,tipo,n=12){
            const filas=Math.round(n*.55)
            this.superficie(n,filas+1,function(a,i){
                const b=(i/filas-.5)*(PI-.015)
                this.punto(x+rx*cos(b)*sin(a),y+ry*sin(b),z+rz*cos(b)*cos(a),tinte,tipo,.83+.17*sin(b))
            },true)
        }
        // Un tubo sigue el eje de una costura o de un dedo. Proyectar el
        // perfil anterior sobre el plano siguiente evita torsiones de la trama.
        tubo(filas,tinte,tipo,n=7,referencia=[0,0,1]){
            const eje=V(...referencia),otro=V(),direc=V()
            const inicio=this.p.length/3
            for(let i=0;i<filas.length;i++){
                const [x,y,z,rx,ry=rx,v=1]=filas[i],a=filas[max(0,i-1)],b=filas[min(filas.length-1,i+1)]
                direc.set(b[0]-a[0],b[1]-a[1],b[2]-a[2]).normalize()
                eje.addScaledVector(direc,-eje.dot(direc))
                if(eje.lengthSq()<1e-8)eje.set(1,0,0).addScaledVector(direc,-direc.x)
                if(eje.lengthSq()<1e-8)eje.set(0,1,0).addScaledVector(direc,-direc.y)
                eje.normalize()
                otro.crossVectors(direc,eje)
                for(let j=0;j<n;j++){
                    const ang=vuelta*j/n,p=cos(ang)*rx,q=sin(ang)*ry
                    this.punto(x+eje.x*p+otro.x*q,y+eje.y*p+otro.y*q,z+eje.z*p+otro.z*q,
                        tinte,tipo,(.92+.11*cos(ang))*v)
                }
                if(i)this.unir(inicio+n*(i-1),n)
            }
            this.tapa(inicio,inicio+n*(filas.length-1),n)
        }
        copiar(obj,conservar,ajustar){
            const geo=obj.geometry,ap=geo.attributes,idx=geo.index.array
            const mapa=new Map(),normal=[]
            for(let i=0;i<ap.position.count;i++){
                const k=ap.hilo.getW(i)
                if(!conservar(i,k))continue
                const p=V().fromBufferAttribute(ap.position,i),c=V().fromBufferAttribute(ap.color,i)
                const id=this.p.length/3
                if(ajustar)ajustar(p,c,k,i)
                this.p.push(...p.toArray())
                this.c.push(...c.toArray())
                this.h.push(ap.hilo.getX(i),ap.hilo.getY(i),ap.hilo.getZ(i),k)
                mapa.set(i,id)
                if(!ajustar)normal.push([id,V().fromBufferAttribute(ap.normal,i)])
            }
            for(let j=0;j<idx.length;j+=3){
                const a=mapa.get(idx[j]),b=mapa.get(idx[j+1]),c=mapa.get(idx[j+2])
                if(a!=null&&b!=null&&c!=null)this.t.push(a,b,c)
            }
            if(normal.length)this.anterior=normal
        }
        crear(){
            const g=geometria()
            g.setAttribute('position',new Attr(new Float32Array(this.p),3))
            g.setAttribute('color',new Attr(new Float32Array(this.c),3))
            g.setAttribute('hilo',new Attr(new Float32Array(this.h),4))
            g.setIndex(this.t)
            g.computeVertexNormals()
            if(this.anterior)for(const [i,n] of this.anterior)g.attributes.normal.setXYZ(i,n.x,n.y,n.z)
            g.computeBoundingSphere()
            return g
        }
    }

    // Perfil asimétrico del mentón a la frente. Nariz, pómulos y arcos
    // superciliares nacen de la misma superficie continua que la mejilla.
    const perfil=[
        [-.077,.014,-.058,.019],[-.074,.026,-.053,.028],[-.069,.036,-.048,.036],
        [-.062,.046,-.036,.049],[-.056,.053,-.028,.057],[-.049,.058,-.024,.062],
        [-.041,.063,-.018,.068],[-.034,.066,-.013,.074],[-.028,.068,-.010,.078],
        [-.022,.070,-.008,.080],[-.017,.072,-.006,.082],[-.013,.073,-.005,.083],
        [-.009,.074,-.004,.084],[-.005,.075,-.003,.085],[-.001,.076,-.002,.087],
        [.004,.077,-.002,.088],[.010,.0775,-.001,.089],[.015,.0775,0,.090],
        [.021,.077,0,.0905],[.028,.077,0,.091],[.034,.0775,0,.092],
        [.039,.078,.001,.093],[.046,.078,.002,.094],[.054,.078,.003,.095],
        [.065,.077,.005,.095],[.082,.074,.009,.090],[.098,.068,.011,.085],
        [.116,.056,.014,.071],[.131,.033,.016,.045],[.138,.009,.017,.019]
    ]
    function volumen(x,y){
        const a=abs(x)
        return .0045*campana((a-.045)/.022,(y-.002)/.018)
            -.0045*campana((a-.031)/.017,(y-.020)/.009)
            +.004*campana((a-.029)/.023,(y-.035)/.009)
            +.015*campana(x/.009,(y-.006)/.026)
            +.0125*campana(x/.011,(y+.008)/.007)
            +.0067*campana((a-.011)/.006,(y+.012)/.004)
            +.0034*campana(x/.019,(y+.031)/.011)
            +.0019*campana(x/.015,(y+.060)/.008)
            -.0025*campana((a-.022)/.004,(y+.034)/.009)
    }
    function frente(x,y){
        let j=1
        while(j<perfil.length-1&&perfil[j][0]<y)j++
        const a=perfil[j-1],b=perfil[j],u=limite((y-a[0])/(b[0]-a[0]))
        const r=mezcla(a[1],b[1],u),p=mezcla(a[2],b[2],u),s=mezcla(a[3],b[3],u)
        return p-s*sqrt(max(0,1-(x/r)**2))-volumen(x,y)
    }
    function rostro(){
        const t=new Tela()
        // Mayor resolución en la mitad anterior para labio y entrecejo.
        t.superficie(56,perfil.length,function(a,i){
            const theta=a+.51*sin(a)
            const [y,rx,p,rz]=perfil[i],k=cos(theta),pelo=curva(limite((y-.048)/.054))
            const x=rx*sin(theta)*(1-.14*pelo)
            const z=p+rz*k-(k<0?volumen(x,y):0)
            const tono=(.89+.14*limite((y+.05)/.078))*(1-.18*campana((abs(x)-.03)/.023,(y-.018)/.011))
            this.punto(x,y-.009*pelo,z*(1-.12*pelo),piel,4,tono)
        },true)
        for(const lado of [-1,1]){
            // Almendra del ojo, iris recortado y pliegues de los párpados.
            const p=(u,v)=>{
                const x=lado*(.0325+.0152*u)
                const arco=max(0,1-u*u)
                const y=.0202+.00135*u+arco*mezcla(-.0043,.00565,v)
                const z=frente(x,y)-.001-.00325*arco*(.70+.3*sin(PI*v))
                return [x,y,z]
            }
            const base=t.p.length/3
            for(let j=0;j<=4;j++){
                for(let i=0;i<=16;i++){
                    const u=i/8-1,[x,y,z]=p(u,j/4),id=t.punto(x,y,z,0xe7d5b9,18,.84,x,y,.245)
                    gesto.ojos.push([id,y,.0188+.00135*u,z])
                }
                if(j)t.unir(base+17*(j-1),17,true,lado>0)
            }
            const inicio=t.p.length/3
            for(let j=0;j<=7;j++){
                for(let i=0;i<=12;i++){
                    const a=i/6-1,u=(a*.0056-.00065)/.0152
                    const [x,y0,z0]=p(u,0),[,y1]=p(u,1)
                    const r=sqrt(max(0,1-a*a))*.0057
                    const y=mezcla(max(y0,.0208-r),min(y1,.0208+r),j/7)
                    const z=min(z0,frente(x,y)-.00475)-.00025
                    const id=t.punto(x,y,z,0x3e2418,8,1,lado*(.034+.00565*a),y,.245)
                    gesto.ojos.push([id,y,.0188+.00135*u,z])
                }
                if(j)t.unir(inicio+13*(j-1),13,true,lado>0)
            }
            for(const arriba of [true,false]){
                const curva=[]
                for(let j=0;j<12;j++){
                    const u=2*j/11-1,[x,y,z]=p(u,arriba?1:0)
                    curva.push([x,y+(arriba?.00035:-.00028),z-.00038,.00045+.00052*(1-u*u)])
                }
                const ini=t.p.length/3
                t.tubo(curva,arriba?peloCeja:rubor,arriba?6:4,5)
                for(let i=ini;i<t.p.length/3;i++){
                    const y=t.p[i*3+1],u=(abs(t.p[i*3])-.0325)/.0152
                    gesto.ojos.push([i,y,.0188+.00135*u+(arriba?.00028:-.00034),t.p[i*3+2]])
                }
            }
            const ceja=[]
            for(let j=0;j<10;j++){
                const f=j/9,x=lado*(.013+.043*f)
                const y=.0338+.0043*sin(f*PI)-.0024*f+.0013*lado*(1-f)
                ceja.push([x,y,frente(x,y)-.001,.00107,.00215*(1-f*.62)*(.66+.39*sin(f*PI))+.00037])
            }
            const ceja0=t.p.length/3
            t.tubo(ceja,peloCeja,6,6)
            for(let i=ceja0;i<t.p.length/3;i++)gesto.cejas.push([i,t.p[i*3+1],lado])
            const x=lado*.0082,y=-.0124
            t.ovalo(x,y,frente(x,y)-.00075,.0038,.00135,.0016,0x75402d,4,8)
            t.ovalo(lado*.076,.002,-.0005,.010,.023,.013,rubor,4)
        }
        // Comisuras y dos labios con altura independiente.
        const ini=t.p.length/3
        for(let j=0;j<6;j++){
            for(let i=0;i<=20;i++){
                const f=i/10-1,g=max(0,1-f*f),x=.0218*f
                const borde=-.0338+.0015*f*f+.0006*f
                const zona=[-.0055,-.003,-.0007,.0002,.0027,.0049-.0015*exp(-f*f/.018)][j]
                const y=borde+zona*g
                const z=frente(x,y)-.0013-.0031*g*(j===1||j===4?1:.48)
                const tinte=j===2||j===3?0x63332b:j<2?labioBajo:labio
                const id=t.punto(x,y,z,tinte,14,j===0?.85:1,x,y+.004,z)
                gesto.boca.push([id,y,g,j,f])
            }
            if(j)t.unir(ini+21*(j-1),21,true,true)
        }
        tocado(t)
        return t.crear()
    }

    function tocado(t){
        for(const lado of [-1,1]){
            // Mechones recogidos detrás de la oreja. Las líneas pequeñas sobre
            // la sien siguen la dirección del recogido en lugar de la vertical.
            for(let j=0;j<4;j++){
                const mecha=[]
                for(let k=0;k<=8;k++){
                    const f=k/8,angulo=.007+1.05*f
                    const x=lado*(.082*sin(angulo)+.0018*j+.004*j*f)
                    const y=.071-.043*f*f-.004*j+.006*sin(PI*f)
                    mecha.push([x,y,-.089*cos(angulo)+.005*f-.003*j,.009-.0015*j,.009])
                }
                t.tubo(mecha,j%2?pelo:reflejo,6,8)
            }
            t.tubo([[lado*.067,.046,-.052,.014,.011],[lado*.077,.026,-.036,.014,.013],
                [lado*.078,.005,-.026,.010,.008],[lado*.074,-.021,-.021,.003,.001]],pelo,6,8)
            // El aro es pequeño. Se conserva como rasgo de la protagonista.
            const aro=[]
            for(let i=0;i<14;i++){
                const a=i/13*vuelta
                aro.push([lado*.080,-.024+cos(a)*.008,-.004+sin(a)*.005,.0015])
            }
            t.tubo(aro,metal,7,5,[1,0,0])
        }
        // Paño crudo ceñido alrededor del pelo y recogido en la nuca.
        // La orilla baja hacia atrás. Se evita una banda rígida horizontal.
        const cofia=[
            [0,.089,.105,.060],[.04,.094,.110,.062],[.10,.098,.113,.065],
            [.17,.097,.113,.062],[.32,.100,.116,.058],[.51,.097,.109,.050],
            [.69,.090,.100,.034],[.84,.077,.089,.020],[.93,.062,.074,.011],
            [.98,.043,.053,.006],[1,.020,.025,.002]
        ]
        t.superficie(36,cofia.length,function(a,i){
            const [u,rx,rz,d]=cofia[i],x=sin(a),z=cos(a)
            const f=.026*cos(9*a+u)+.013*sin(5*a-2*u)
            const v=Math.pow(.5+.5*z,.63)
            const arruga=.004*sin(3*a+u)+.003*cos(a)-.006*x
            const y=.054+.099*u-d*v*1.35+(1-u)*(arruga+.022*max(0,-z))
            const l=.89+.16*u+.069*cos(9*a+u)
            this.punto(.006*u+x*rx*(1+f),y,.006+.017*u+z*rz*(1+f),
                i<1?sombra:i===3?0xbfa882:lino,16+128,l)
        },true)
        t.ovalo(.015,-.007,.085,.066,.059,.058,pelo,6,18)
        t.ovalo(.014,-.008,.102,.070,.053,.058,lino,16+128,18)
        t.tubo([[.010,.007,.123,.025],[.013,-.012,.154,.019],[.022,-.025,.148,.019]],
            sombra,16+128,9)
        for(const lado of [-1,1]){
            const d=lado<0?.035:0
            t.tubo([[.018,-.015,.145,.013,.012],
                [.022+lado*.021,-.041,.140,.009,.023],
                [.021+lado*.029,-.075-d*.45,.129,.006,.020],
                [.018+lado*.037,-.106-d,.103,.003,.024]],lino,16+128,9)
        }
    }

    let corteManto
    function manto(){
        const t=new Tela()
        // Conservar la saya superior, el zurrón, los arreos y sus colores.
        // El cuello anterior y las dos capas de hombro ocupaban 348 vértices.
        if(tronco.geometry.attributes.hilo.getW(174)%32!==3||
           tronco.geometry.attributes.hilo.getW(381)%32!==3)throw Error('Revisar el corte del manto')
        t.copiar(tronco,(i,k)=>i<154||i>=502&&(i<1057||i>=1073),(p,c,k,i)=>{
            if(i<154){
                p.x*=.93
                p.z*=.965
            }
            if(i>=1277)p.x-=.038
            if(k===7)c.multiplyScalar(.62)
            if(i>=502&&p.y>.20&&p.z>.09)c.multiplyScalar(.86)
        })
        const nuca=[
            [.44,.066,.061,.001],[.497,.060,.057,-.004],
            [.530,.052,.054,-.008],[.557,.046,.048,-.016],[.586,.048,.045,-.022],
            [.626,.052,.048,-.024]
        ]
        t.superficie(24,nuca.length,function(a,i){
            const [y,rx,rz,d]=nuca[i],z=cos(a)
            this.punto(sin(a)*rx,y,d+z*rz,piel,15,.88+.055*sin(a)-.18*max(0,-z))
        },true)
        const hombro=[
            [.298,.278,.182],[.305,.281,.185],[.311,.278,.185],[.324,.273,.182],
            [.355,.260,.174],[.386,.254,.162],[.419,.243,.151],
            [.445,.222,.150],[.472,.188,.144],[.492,.145,.132],
            [.511,.112,.118],[.528,.093,.104],[.533,.076,.085]
        ]
        corteManto={inicio:t.p.length/3,primerIndice:t.t.length,hombro,puntos:56}
        t.superficie(corteManto.puntos,hombro.length,function(a,i){
            const [y,rx,rz]=hombro[i],x=sin(a),z=cos(a),u=i/(hombro.length-1)
            const tercio=max(0,-z),borde=1-u
            const pliegue=cos(9*a-.82*u+.67*sin(a*3))
            const h=1+(.011+.022*borde)*pliegue+.018*sin(5*a+2.6*u)+.070*x**4*(1-u*u)
            const sesgo=borde*(.047*tercio-.017*x+.019*x*x-.018*z+.004*sin(a*4))
            const altura=y+sesgo+.009*x*u
            const luz=.81+.16*u+.116*pliegue+.046*sin(4*a+u)
            // Un vivo fino toma el lugar del ancho ribete amarillo de la maqueta.
            const c=i===1?galon:i===0?0x693023:rubia
            this.punto(x*rx*h,altura,z*rz*h-.006,c,3,luz,x*rx,(y-.298)*1.76,z*rz)
        },true)
        const embozo=[
            [.441,.143,.138,.002],[.454,.157,.147,-.007],[.467,.160,.151,-.005],
            [.481,.151,.146,-.006],[.493,.126,.132,-.003],[.507,.117,.127,-.003],
            [.518,.104,.121,-.005],[.530,.091,.109,-.012],[.542,.077,.086,-.013],
            [.541,.058,.068,-.014]
        ]
        t.superficie(44,embozo.length,function(a,i){
            const [y,rx,rz,d]=embozo[i],x=sin(a),z=cos(a),u=i/(embozo.length-1)
            const pliegue=sin(a*5+u*.44)*.026+.014*cos(8*a-u)
            const sesgo=.023*x-.017*max(0,-z)*(1-u)+.005*sin(a*3+u)
            this.punto(x*rx*1.056*(1+pliegue),y+sesgo,d+z*rz*1.10*(1+pliegue),
                i<=1?0x713022:0xa43e2d,1,[.64,.78,.99,1,.59,.97,1.08,.72,1.1,.54][i])
        })
        // Bandolera exterior con dos pespuntes de cuero, sin alterar el punto
        // de apoyo de la bolsa que comparte la familia.
        const cinta=[[-.065,.421,-.161],[-.062,.410,-.174],[-.055,.380,-.200],
                     [-.046,.355,-.199],[-.042,.317,-.188],[-.024,.282,-.177],[.028,.208,-.139],[.142,.077,-.088]]
        t.tubo(cinta.map(v=>[...v,.005,.017]),nuez,0,8)
        for(const lado of [-1,1])t.tubo(cinta.map(([x,y,z])=>[x+lado*.011,y,z-.004,.0011]),
            galon,0,5)
        const g=t.crear()
        g.userData.capa={desde:corteManto.primerIndice,hasta:corteManto.primerIndice+
            (corteManto.hombro.length-1)*corteManto.puntos*6}
        return g
    }

    function manga(){
        const t=new Tela()
        const filas=[
            [-.319,.043,.045],[-.301,.054,.053],[-.283,.060,.058],[-.254,.054,.056],
            [-.225,.059,.058],[-.201,.055,.057],[-.182,.058,.060],[-.162,.061,.063],
            [-.146,.063,.064],[-.128,.065,.065],[-.110,.066,.066],[-.092,.066,.067],
            [-.075,.067,.067],[-.058,.068,.069],[-.042,.069,.070],[-.025,.067,.069],
            [-.008,.061,.063],[.003,.054,.057],[.018,.043,.045],[.035,.026,.032]
        ]
        t.superficie(16,filas.length,function(a,i){
            const [y,r,d]=filas[i],f=cos(5*a+i*.67),k=1+f*.045
            this.punto(r*sin(a)*k,y+.007*sin(a+.5*i),d*cos(a)*k,tinte,1,.86+.084*f)
        },true)
        return t.crear()
    }
    function mano(lado,cerrar){
        const t=new Tela(),s=-lado
        const telas=[
            [-.239,.034,.033],[-.225,.041,.039],[-.195,.044,.043],
            [-.161,.041,.043],[-.116,.046,.048],[-.063,.052,.058],
            [-.037,.057,.055],[-.014,.055,.053],[.006,.047,.050]
        ]
        t.superficie(16,telas.length,function(a,i){
            const [y,r,d]=telas[i],f=.04*cos(5*a-i*.8)
            this.punto(r*sin(a)*(1+f),y+.005*cos(2*a+.42*i),d*cos(a)*(1+f),
                i<2?0x784226:tinte,1,.83+1.6*f)
        },true)
        const f=cerrar
        // La palma llena el puño y cada dedo arranca desde un nudillo
        // distinto. El eje de los dedos se curva hacia dentro de la mano.
        const filas=[
            [0,-.224,-.004,.031,.028],[.001,-.240,-.006,.031,.026],
            [-.003,-.259,-.008,.037,.023],[-.008,-.282,-.008,.040,.021],
            [-.010-.006*f,-.300,-.006,.037,.016],[-.007-.006*f,-.307,-.004,.031,.013]
        ]
        t.tubo(filas.map(([x,y,z,r,d])=>[s*x,y,z,r,d]),piel,5,12)
        for(let i=0;i<4;i++){
            const dz=-.034+i*.018,alza=[.003,0,.005,.013][i],r=[.0091,.0093,.0086,.0074][i]
            const d=i===3?.003:0
            const eje=[
                [-.009-.006*f,-.291,dz,r*1.25,r*1.08],
                [-.013-.007*f,-.305,dz,r*1.11,r],
                [-.010-.005*f,-.322+.009*f,dz-.002,r,r*.9],
                [.000+.009*f,-.337+.022*f,dz-.001,r*.95,r*.86],
                [.009+.014*f,-.347+.045*f,dz-d,r*.87,r*.82],
                [.013+.014*f,-.351+.052*f,dz-d,r*.53,r*.54]
            ]
            t.tubo(eje.map(([x,y,z,w,h])=>[s*x,y+alza,z,w,h]),piel,5,8)
        }
        t.tubo([[s*.009,-.244,-.022,.014],[s*.017,-.262,-.037,.014],
            [s*.022,-.277,-.046+f*.005,.012],[s*.025,-.290,-.044+f*.017,.010],
            [s*.025,-.298,-.041+f*.023,.007]],piel,5,8)
        return t.crear()
    }

    const nuevo={rostro:rostro(),cuerpo:manto(),saya:saya.geometry.clone(),brazos:brazos.map(b=>({
        manga:manga(),libre:mano(b.lado,0),cerrada:mano(b.lado,1)
    }))}
    const elementos=[cabeza,tronco,saya,...brazos.flatMap(b=>[b.alto,b.ante])]
    const p0=nuevo.rostro.attributes.position.array.slice()
    const corte=nuevo.brazos.map(b=>b.manga.attributes.position.clone())
    function debajoDeLaCapa(v){
        // El eje del perfil del manto se encuentra 6 mm delante del tronco.
        // Trazar desde él un rayo en planta. Cada anillo conserva su ángulo
        // paramétrico, incluso cuando los pliegues le cambian el radio.
        const {inicio,hombro,puntos}=corteManto
        const p=nuevo.cuerpo.attributes.position
        const X=v.x,Z=v.z+.006,R=hypot(X,Z)
        if(R<.13||v.y<.219)return
        let previo=0,altura=0,radio=0,borde
        for(let i=0;i<hombro.length;i++){
            const [,rx,rz]=hombro[i]
            const k=Math.floor((1+atan2(X/rx,Z/rz)/vuelta)*puntos)%puntos
            const a=inicio+puntos*i+k,b=inicio+puntos*i+(k+1)%puntos
            const x1=p.getX(a),z1=p.getZ(a)+.006
            const x2=p.getX(b),z2=p.getZ(b)+.006
            const d1=x1*Z-z1*X,d2=x2*Z-z2*X
            const t=limite(d1/(d1-d2))
            const x=mezcla(x1,x2,t),z=mezcla(z1,z2,t)
            const y=mezcla(p.getY(a),p.getY(b),t)
            const r=(x*X+z*Z)/R
            if(i===0)borde=y
            if(v.y>=y){
                previo=radio=r
                altura=y
                continue
            }
            radio=i?mezcla(previo,r,limite((v.y-altura)/(y-altura))):r
            break
        }
        const expuesto=curva(limite((v.y-borde+.058)/.048))
        const f=mezcla(1,limite((radio-.010)/R),expuesto)
        v.x=X*f
        v.z=Z*f-.006
    }
    function ajustarMangas(){
        // Sólo se recoge la parte alta de la manga cubierta por el manto.
        // Bajo el borde se recupera progresivamente el volumen de la lana.
        const v=V()
        for(const [j,{alto}] of brazos.entries()){
            const g=alto.geometry,p=g.attributes.position
            alto.updateMatrix()
            const inversa=alto.matrix.clone().invert()
            for(let i=0;i<p.count;i++){
                v.fromBufferAttribute(corte[j],i).applyMatrix4(alto.matrix)
                debajoDeLaCapa(v)
                v.applyMatrix4(inversa)
                p.setXYZ(i,v.x,v.y,v.z)
            }
            p.needsUpdate=true
            g.computeVertexNormals()
        }
    }
    let guardado
    function expresar(t,pregunta,escucha){
        const fase=(t+1.317)%4.27
        const pestaneo=limite(min((fase-1.10)/.080,(1.337-fase)/.151))
        const puntos=nuevo.rostro.attributes.position
        const mirada=.00076*sin(1.11*t)+.00042*sin(2.84*t)
        for(const [i,y,c,z] of gesto.ojos){
            const iris=nuevo.rostro.attributes.hilo.getW(i)===8
            puntos.setXYZ(i,p0[i*3]+(iris?mirada:0),mezcla(y,c,pestaneo),z+(iris?.004:0)*pestaneo)
        }
        for(const [i,y,s] of gesto.cejas){
            puntos.setY(i,y+.0015*escucha+.0021*pregunta*(s<0?1:.56)+.00033*sin(t*3.1))
        }
        const boca=pregunta*(.0024+.0021*sin(8.7*t)**2)
        for(const [i,y,k,j,f] of gesto.boca){
            const bordes=escucha*.0015*(1-k)+.0004*f
            puntos.setY(i,y+bordes+(j<3?-1:.32)*boca*k)
        }
        puntos.needsUpdate=true
    }
    function vestirSaya(t,paso,ir){
        const g=nuevo.saya,p=g.attributes.position,h=g.attributes.hilo
        const base=saya.geometry.attributes.position
        const canas=saya.parent.children.filter(o=>o.name==='Pierna y caña')
        const altos=saya.parent.children.filter(o=>o.name==='Muslo cubierto')
        const eje=canas.map(o=>V(0,-1,0).applyQuaternion(o.quaternion))
        const inicio=altos.map(o=>V(0,-1,0).applyQuaternion(o.quaternion))
        const iz=V(),de=V()
        // La rodilla adelantada empuja el delantero al afrontar un peldaño.
        const rodilla=curva(limite((-min(canas[0].position.z,canas[1].position.z)-.345)/.045))
        const flexion=curva(limite((max(eje[0].z,eje[1].z)-.67)/.252))
        if(base.count!==9*32||altos.length!==2)throw Error('Cambió el corte de la saya')
        const fin=.526,cotas=[fin,fin-.014,fin-.032,.74*fin,.52*fin,.27*fin,.09*fin,0,-.063]
        function centro(j,d,o){
            if(d<=.401)return o.copy(altos[j].position).addScaledVector(inicio[j],d)
            return o.copy(canas[j].position).addScaledVector(eje[j],d-.401)
        }
        for(let i=0;i<base.count;i++){
            const a=vuelta*(i%32)/32,k=Math.floor(i/32),s=sin(a),c=cos(a)
            const f=[1,1,1,.75,.49,.26,.085,0,0][k]
            const x=base.getX(i),z=base.getZ(i),y=base.getY(i)
            const frontal=max(0,-c),recoge=limite((s+.21)*.92)
            const pliegue=.012*cos(5*a+.28+.43*f)+.008*sin(3*a-.16)
            const caida=f*(.165+.009*cos(a*3)-.045*recoge-.022*frontal-.022*ir)
            const aire=.015*f*ir*sin(vuelta*paso+.68*a)
            const d=cotas[k]+caida-aire
            centro(0,d,iz);centro(1,d,de)
            // El vuelo rodea la unión de las dos secciones de pantorrilla.
            // Se cambia de pierna en la normal del paño, no según la abscisa.
            const dx=de.x-iz.x,dz=de.z-iz.z
            const apoyo=limite((s*dx+c*dz)/.188,-1,1)
            const u=.5+.5*apoyo*(1+.35*(1-apoyo*apoyo))
            const peso=ir*limite((d-.08)/.21)
            const onda=1+.8*pliegue+.023*(i%2?1:-1)
            const rx=.098+.065*limite(d/.7),rz=.147+.055*limite(d/.7)+.035*abs(dz)
            p.setXYZ(i,
                mezcla(x*(.989+pliegue)+.005*f*sin(a*3),mezcla(iz.x,de.x,u)+rx*s*onda,peso),
                mezcla(y-caida+aire,mezcla(iz.y,de.y,u)+.125*frontal*rodilla*limite((d-.05)/.21)*limite((.68-d)/.22),peso),
                mezcla(z*(1+pliegue)+.008*f,mezcla(iz.z,de.z,u)+rz*c*onda+
                    flexion*limite((d-.22)/.28)*(.042+.088*max(0,c)),peso))
            const color0=saya.geometry.attributes.color,color=g.attributes.color
            color.setXYZ(i,.95*color0.getX(i),.99*color0.getY(i),.917*color0.getZ(i))
            h.setW(i,2)
        }
        p.needsUpdate=true
        g.computeVertexNormals()
        saya.geometry=g
    }

    // Los dos largos proceden de la manga del juego. En reposo una mano
    // lleva parte del peso de la correa y la otra queda libre para responder.
    const raizPalma=V(0,-.287,-.008),manoL=raizPalma.length(),brazoL=.285
    const vertical=V(0,-1,0),eje=raizPalma.clone().normalize()
    function colocar(b,pos,angulo,apertura){
        const {alto,ante,lado}=b
        const direccion=pos.clone().sub(alto.position)
        const largo=limite(direccion.length(),.052,brazoL+manoL-.0005)
        direccion.normalize()
        const medio=(brazoL*brazoL-manoL*manoL+largo*largo)/(2*largo)
        const radio=sqrt(max(0,brazoL*brazoL-medio*medio))
        const codo=lado>0?V(.27+.12*apertura,-.61,.91):V(-.61,-.96,.56)
        codo.addScaledVector(direccion,-codo.dot(direccion)).normalize()
        codo.multiplyScalar(radio).addScaledVector(direccion,medio)
        alto.quaternion.setFromUnitVectors(vertical,codo.clone().normalize())
        const v=direccion.multiplyScalar(largo).sub(codo).normalize()
        const q=Q().setFromUnitVectors(eje,v).multiply(Q().setFromAxisAngle(eje,angulo))
        ante.quaternion.copy(alto.quaternion).invert().multiply(q)
    }
    function presentar({forma='viaje',t=0,velocidad=0,escucha=0,pregunta=0,mirada=0,ramal=false}={}){
        if(guardado)throw Error('Restaurar el actor antes de la toma siguiente')
        guardado=elementos.map(o=>[o,o.geometry,o.position.clone(),o.quaternion.clone()])
        if(forma==='base')return
        const cambiar=forma==='viaje'
        const ciclo=actor.userData.ciclo||0,respira=sin(t*2.39+.74)
        const paso=cos(vuelta*ciclo),ir=limite(velocidad/1.26),suelto=1-ir
        if(cambiar){
            expresar(t,pregunta,escucha)
            vestirSaya(t,ciclo,ir)
            cabeza.geometry=nuevo.rostro
            tronco.geometry=nuevo.cuerpo
            for(let i=0;i<2;i++){
                const b=brazos[i],g=nuevo.brazos[i]
                b.alto.geometry=g.manga
                b.ante.geometry=i?g.libre:g.cerrada
            }
        }
        if(!ramal){
            // Peso sobre la pierna de apoyo. Las botas conservan sus matrices.
            tronco.position.x+=suelto*(-.013+.003*sin(t*.71))
            tronco.rotation.z+=suelto*.037-.017*ir*sin(vuelta*ciclo)
            tronco.rotation.y+=suelto*(.105-.094*pregunta+.022*sin(t*1.1))
            tronco.rotation.x+=.025-.039*escucha+.056*pregunta
            cabeza.position.y-=cambiar?.020:.012
            cabeza.position.z-=.007+.005*escucha
            cabeza.rotation.x+=.031*pregunta-.056*escucha-.010*respira
            cabeza.rotation.y+=suelto*(-.106+limite(mirada,-.50,.50)-.05*sin(t*.72))
            cabeza.rotation.z+=suelto*(-.06+.048*pregunta-.037*escucha)
            for(const b of brazos){
                const s=b.lado
                b.alto.position.set(s*.169,.416+(s<0?.009:-.006)+.004*respira+.009*ir*paso*s,
                    -.012+.024*s*ir*paso)
            }
            const izquierda=V(-.041-.006*respira,.285+.007*respira+.012*ir*paso,
                (cambiar?-.190:-.163)-.007*ir-.005*escucha)
            colocar(brazos[0],izquierda,.31,.52)
            const z=.182*paso*ir-.074-.013*respira
            const derecha=V(.256+.009*respira-.011*ir,-.112+.034*ir*paso*paso+.009*respira,z)
            derecha.lerp(V(.148+.029*sin(t*2.31),.238+.03*respira,-.379+.03*respira),pregunta)
            colocar(brazos[1],derecha,-.24+.81*pregunta,.21+.25*ir)
        }
        if(cambiar)ajustarMangas()
        actor.updateWorldMatrix(true,true)
    }
    function restaurar(){
        if(!guardado)return
        for(const [o,g,p,q] of guardado){
            o.geometry=g
            o.position.copy(p)
            o.quaternion.copy(q)
        }
        actor.updateWorldMatrix(true,true)
        guardado=undefined
    }
    function liberar(){
        restaurar()
        for(const g of [nuevo.rostro,nuevo.cuerpo,nuevo.saya,...nuevo.brazos.flatMap(o=>Object.values(o))])g.dispose()
    }
    return {presentar,restaurar,liberar}
}
