/** Piezas de viaje para una figura ya animada. Activar justo antes del dibujo.
 * Al restaurar se recuperan también las matrices que usa el controlador.
 * Las coordenadas de las prendas están en los ejes locales de su hueso.
 * No modifica la geometría compartida, los límites del mapa ni la partida.
 */
export function vestuario(actor,{papel='elvira'}={}) {
    const ines=papel==='ines',beltran=papel==='fila0',sol=papel==='sol'||ines||beltran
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
        piel=beltran?0xbd7955:ines?0xd19670:sol?0xbe8058:0xc08461, rubor=0xb27659, labio=0x914936, labioBajo=0xb76c54, peloCeja=0x503225,
        metal=0xbf8c4c, rubia=0x923727, tinte=beltran?0x745335:ines?0x884434:sol?0x315e51:0x2d5157, galon=0xb67c43, nuez=0x614133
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
                    const a=i/6-1,u=(a*.0056-.00035)/.0152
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
    function manto(carga=false){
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
            if(carga&&p.z<-.138&&p.y>.24)p.z=mezcla(p.z,-.138,.65)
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
        for(const perfil of hombro)perfil[1]*=1-.032*curva(limite((.47-perfil[0])/.135))
        corteManto={inicio:t.p.length/3,primerIndice:t.t.length,hombro,puntos:56}
        t.superficie(corteManto.puntos,hombro.length,function(a,i){
            const [cota,ancho,fondo]=hombro[i],x=sin(a),z=cos(a),u=i/(hombro.length-1)
            const lateral=curva(limite(abs(x)))
            const y=carga?mezcla(.333+.122*lateral,.533,(cota-.298)/.235):cota
            const rx=carga?mezcla(.111,.076,u):ancho
            const rz=carga?mezcla(.146,.085,u):fondo
            const tercio=max(0,-z),borde=1-u
            const pliegue=cos(9*a-.82*u+.67*sin(a*3))
            const h=1+(.011+.022*borde)*pliegue+.018*sin(5*a+2.6*u)+.070*x**4*(1-u*u)
            const sesgo=borde*(.047*tercio-.017*x+.019*x*x-.018*z+.004*sin(a*4))
            const altura=y+sesgo*(carga?.32:1)+.009*x*u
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
            this.punto(x*rx*(carga?.70:1.056)*(1+pliegue),y+sesgo,d+z*rz*(carga?.855:1.10)*(1+pliegue),
                i<=1?0x713022:0xa43e2d,1,[.64,.78,.99,1,.59,.97,1.08,.72,1.1,.54][i])
        })
        // Bandolera exterior con dos pespuntes de cuero, sin alterar el punto
        // de apoyo de la bolsa que comparte la familia.
        const cinta=[[-.065,.421,-.161],[-.062,.410,-.174],[-.055,.380,-.200],
                     [-.046,.355,-.199],[-.042,.317,-.188],[-.024,.282,-.177],[.028,.208,-.139],[.142,.077,-.088]]
        if(carga)for(const v of cinta)if(v[2]<-.135)v[2]=mezcla(v[2],-.130,.69)
        t.tubo(cinta.map(v=>[...v,.005,.017]),nuez,0,8)
        for(const lado of [-1,1])t.tubo(cinta.map(([x,y,z])=>[x+lado*.011,y,z-.004,.0011]),
            galon,0,5)
        const g=t.crear()
        g.userData.capa={desde:corteManto.primerIndice,hasta:corteManto.primerIndice+
            (corteManto.hombro.length-1)*corteManto.puntos*6}
        return g
    }

    const contorno=16, entradaCodo=9, pasosCodo=9, finalCodo=entradaCodo+pasosCodo
    const antebrazo=[
        [.216,.038,.038],[.193,.040,.041],[.168,.041,.042],[.149,.043,.043],
        [.128,.044,.045],[.111,.048,.048],[.096,.050,.052],[.084,.053,.054],[.077,.052,.054]
    ]
    const brazo=[
        [.077,.053,.055],[.087,.055,.057],[.099,.054,.056],[.111,.057,.058],
        [.130,.057,.061],[.149,.062,.063],[.168,.064,.064],[.187,.066,.066],
        [.205,.066,.067],[.222,.067,.067],[.239,.068,.069],[.255,.067,.068],
        [.270,.059,.063],[.284,.054,.056],[.298,.043,.046],[.313,.026,.032]
    ]
    const filasManga=antebrazo.length+pasosCodo+brazo.length
    const muestras=Array.from({length:contorno},(_,j)=>{
        const a=vuelta*j/contorno
        return [sin(a),cos(a),a]
    })
    function manga(){
        const t=new Tela()
        t.superficie(contorno,filasManga,function(a,i){
            const f=cos(5*a+i*.67),k=1+f*.045
            this.punto(.064*sin(a)*k,.017*i-.49,.064*cos(a)*k,tinte,1,.86+.084*f)
        },true)
        const g=t.crear()
        g.boundingSphere.center.set(0,-.17,0)
        g.boundingSphere.radius=.655
        return g
    }

    // Los dos brazos conservan sus segmentos físicos. La lana cubre la flexión
    // con un arco tangente a ambos, comprimido por dentro y redondeado por fuera.
    function modelarManga(b,porte){
        const {alto,ante}=b
        const g=alto.geometry,p=g.attributes.position
        const hombro=V(0,-1,0),bajo=hombro.clone().applyQuaternion(ante.quaternion)
        const codo=ante.position
        const alfa=hombro.angleTo(bajo),eje=V().crossVectors(hombro,bajo)
        if(eje.lengthSq()<1e-10)eje.set(1,0,0)
        eje.normalize()
        const interior=V().crossVectors(eje,hombro)
        const radio=min(.071,.018/max(1e-6,1/max(.01,cos(.5*alfa))-1))
        const tangente=radio*Math.tan(.5*alfa)
        const centro=codo.clone().addScaledVector(hombro,-tangente).addScaledVector(interior,radio)
        const giro=Q(),origen=V(),normal=V(),v=V()
        const rastro=g.attributes.hilo
        const orilla=V(b.lado*.015,0,0).applyQuaternion(ante.quaternion)
        alto.updateMatrix()
        const inversa=alto.matrix.clone().invert()
        for(let i=0;i<filasManga;i++){
            const l=i-entradaCodo
            let rx,rz,u,a,flexion
            if(i<entradaCodo){
                const [y,r,d]=antebrazo[i]
                rx=r;rz=d;a=alfa
                u=y+(tangente-.058)*curva(limite((.14-y)/.08))
                origen.copy(codo).addScaledVector(bajo,u)
                flexion=curva(limite((.151-y)/.092))
            }else if(i>=finalCodo){
                const [y,r,d]=brazo[i-finalCodo]
                rx=r;rz=d;a=0
                u=-y-(tangente-.058)*curva(limite((.14-y)/.08))
                origen.copy(codo).addScaledVector(hombro,u)
                flexion=curva(limite((.151-y)/.092))
            }else{
                const f=l/(pasosCodo-1)
                a=alfa*(1-f)
                const d=sin(PI*f)
                rx=.052+.006*d;rz=.053+.005*d
                origen.copy(centro).addScaledVector(interior,-radio*cos(a)).addScaledVector(hombro,radio*sin(a))
                flexion=1;u=0
            }
            giro.setFromAxisAngle(eje,a)
            normal.copy(interior).applyQuaternion(giro)
            for(let j=0;j<contorno;j++){
                const [s,c,angulo]=muestras[j]
                const f=cos(5*angulo+i*.67),onda=1+f*.035
                const k=i*contorno+j
                v.set(rx*s*onda,0,rz*c*onda).applyQuaternion(giro)
                const r=v.dot(normal)
                if(r>0){
                    const fruncido=limite((.067-radio)/.057)
                    const lado=limite(r/.05)
                    const plegar=flexion*fruncido*lado
                    const interior=min(r,.83*radio)
                    v.addScaledVector(normal,-(r-interior)*plegar)
                }else if(i>=entradaCodo&&i<finalCodo){
                    const saliente=sin((i-entradaCodo)*PI/(pasosCodo-1))
                    v.addScaledVector(normal,-.011*saliente*limite(-r/.05)*limite(alfa/1.26))
                }
                v.add(origen)
                if(porte&&i<entradaCodo)v.addScaledVector(orilla,curva(limite((u-.086)/.106)))
                rastro.setXYZ(k,rx*s,.014*i-.49,rz*c)
                if(!porte&&i>=entradaCodo+3){
                    v.applyMatrix4(alto.matrix)
                    debajoDeLaCapa(v)
                    v.applyMatrix4(inversa)
                }
                p.setXYZ(k,v.x,v.y,v.z)
            }
        }
        p.needsUpdate=true
        g.computeVertexNormals()
    }
    function mano(lado,cerrar,carga=false){
        const t=new Tela(),s=-lado
        const telas=[
            [-.239,.034,.033],[-.225,.041,.039],[-.207,.042,.043],[-.187,.045,.045]
        ]
        t.superficie(16,telas.length,function(a,i){
            const [y,r,d]=telas[i],f=.04*cos(5*a-i*.8)
            const espesor=carga?.86:1
            this.punto((carga?lado*.013:0)+espesor*r*sin(a)*(1+f),y+.005*cos(2*a+.42*i),espesor*d*cos(a)*(1+f),
                beltran?(i===1?0xd7a25d:0x903e2b):ines?(i===1?0xe8c98e:0xd39844):sol?(i===1?0xd4a55a:0x723442):0x784226,1,.83+1.6*f)
        },true)
        const f=beltran&&lado===1?.49:cerrar
        // La palma llena el puño y cada dedo arranca desde un nudillo
        // distinto. El eje de los dedos se curva hacia dentro de la mano.
        const filas=[
            [0,-.224,-.004,.031,.028],[.001,-.240,-.006,.031,.026],
            [-.003,-.259,-.008,.037,.023],[-.008,-.282,-.008,.040,.021],
            [-.010-.006*f,-.300,-.006,.037,.016],[-.007-.006*f,-.307,-.004,.031,.013]
        ]
        const toma=[
            [-.009,-.224,-.004,.030,.026],[-.006,-.242,-.006,.032,.027],
            [-.002,-.261,-.007,.043,.032],[0,-.282,-.008,.048,.035],
            [-.002,-.300,-.008,.045,.032],[-.003,-.313,-.008,.037,.026]
        ]
        t.tubo((carga?toma:filas).map(([x,y,z,r,d])=>[s*x,y,z,r,d]),piel,5,12)
        for(let i=0;i<4;i++){
            const dz=-.034+i*.018,alza=(carga?[.003,0,.005,.013]:[.005,0,.004,.014])[i],r=[.0091,.0093,.0086,.0074][i]
            const d=i===3?.003:0
            const eje=[
                [-.009-.006*f,-.291,dz,r*1.25,r*1.08],
                [-.013-.007*f,-.305,dz,r*1.11,r],
                [-.010-.005*f,-.322+.009*f,dz-.002,r,r*.9],
                [.000+.009*f,-.337+.022*f,dz-.001,r*.95,r*.86],
                [.009+.014*f,-.347+.045*f,dz-d,r*.87,r*.82],
                [.012+.014*f,-.349+.049*f,dz-d,r*.70,r*.68],
                [.014+.014*f,-.351+.052*f,dz-d,r*.47,r*.46],
                [.015+.014*f,-.352+.054*f,dz-d,r*.18,r*.16]
            ]
            const dedos=[
                [-.004,-.291,dz,r*1.35,r*1.23],[-.006,-.305,dz,r*1.29,r*1.20],
                [-.003,-.318,dz-.002,r*1.16,r*1.12],[.004,-.328,dz-.001,r,r],
                [.012,-.336,dz-d,r*.87,r*.82],[.018,-.337,dz-d,r*.53,r*.54]
            ]
            t.tubo((carga?dedos:eje).map(([x,y,z,w,h])=>[s*x,y+alza,z,w,h]),piel,5,8)
        }
        const pulgar=carga?[[s*.009,-.244,-.022,.014],[s*.017,-.262,-.037,.014],
            [s*.022,-.277,-.046+f*.005,.012],[s*.025,-.290,-.044+f*.017,.010],
            [s*.025,-.298,-.041+f*.023,.007]]:[
            [s*.004,-.245,-.016,.016,.017],[s*.011,-.251,-.026,.016,.017],
            [s*.016,-.259,-.034,.014,.014],[s*.019,-.268,-.040+f*.002,.012,.013],
            [s*.023,-.277,-.044+f*.007,.011,.012],[s*.026,-.283,-.044+f*.012,.010,.011],
            [s*.028,-.289,-.042+f*.017,.0096,.009],[s*.029,-.293,-.040+f*.021,.008,.0085],
            [s*.029,-.296,-.038+f*.023,.005,.0058],[s*.029,-.297,-.037+f*.024,.0019,.0022]]
        t.tubo(pulgar,piel,5,carga?8:10)
        const g=t.crear()
        g.userData.manga=(telas.length-1)*16*6
        return g
    }

    function mantoSol(){
        const g=tronco.geometry.clone()
        const inicio=174,puntos=26,filas=8
        const valores=g.attributes.position
        if(papel==='sol'){
            // El colgante descansa por fuera de las vueltas del manto.
            for(let i=0;i<valores.count;i++){
                const x=valores.getX(i),y=valores.getY(i),z=valores.getZ(i)
                const id=Math.floor(g.attributes.hilo.getW(i))%32
                const flor=abs(x)<.04&&y>.31&&y<.39&&z<-.153&&id===0
                const oro=abs(x)<.099&&y>.31&&y<.46&&z<-.124&&id===7
                if(flor||oro)valores.setZ(i,z-.003-.016*curva(limite((.442-y)/.092)))
            }
        }
        const hombro=[]
        for(let i=0;i<filas;i++){
            const k=inicio+puntos*i
            hombro.push([valores.getY(k),valores.getX(k+6),valores.getZ(k)])
        }
        let primerIndice=0
        while(primerIndice<g.index.count&&g.index.getX(primerIndice)<inicio)primerIndice+=3
        if(primerIndice>=g.index.count)throw Error('Cambió el corte de Sol')
        corteManto={inicio,primerIndice,hombro,puntos}
        g.userData.capa={desde:primerIndice,hasta:primerIndice+(filas-1)*puntos*6}
        return g
    }
    function expresarSol(t,respuesta,escucha){
        const g=nuevo.rostro,p=g.attributes.position,h=g.attributes.hilo
        const frase=beltran?1.14:ines?2.45:.61
        const boca=respuesta*(.0007+.0031*sin(8.7*t+.64*sin(4.2*t+frase)+frase)**2)
        // Ni el pestañeo ni las pausas de respiración coinciden en la fila.
        const f=beltran?1.19:ines?3.43:2.18
        const fase=(t+f+.248*sin(.897*t+f))%(beltran?4.09:ines?4.73:4.41)
        const parpado=limite(min((fase-1.10)/.080,(1.337-fase)/.151))
        for(let i=0;i<p.count;i++){
            const x=p0[i*3],y=p0[i*3+1],z=p0[i*3+2],id=Math.floor(h.getW(i))%32
            if(id===8||id===18){
                h.setW(i,Math.floor(h.getW(i))+.35*parpado)
                p.setY(i,mezcla(y,.020,parpado*.78))
            }else if(z<-.086&&abs(x)<.022&&y>-.036&&y<-.022){
                p.setY(i,y-boca*(1-abs(x)/.022)*(y<-.029?1:.21))
            }else if(y>.030&&y<.042&&z<-.083&&abs(x)>.012&&abs(x)<.060){
                p.setY(i,y+.0017*escucha+.0021*respuesta*(x<0?1:.55))
            }
        }
        p.needsUpdate=h.needsUpdate=true
    }
    function rostroTocado(){
        const g=cabeza.geometry.clone()
        const p=g.attributes.position,h=g.attributes.hilo
        if(!beltran){
            // Recoger el cabello a ambos lados de la nuca bajo el velo.
            for(let i=0;i<p.count;i++){
                const id=Math.floor(h.getW(i))%32
                const x=p.getX(i),z=p.getZ(i),y=p.getY(i)
                if(id!==6||z<.005)continue
                const b=curva(limite((z-.005)/.034))
                p.setXYZ(i,x*(1-.225*b),y,z*(1-.147*b))
            }
        }
        return g
    }
    const nuevo={rostro:sol?rostroTocado():rostro(),cuerpo:sol?mantoSol():manto(),
        recogido:sol?null:manto(true),saya:saya.geometry.clone(),brazos:brazos.map(b=>({
        manga:manga(),libre:mano(b.lado,0),cerrada:mano(b.lado,1),carga:mano(b.lado,.48,true)
    }))}
    const elementos=[cabeza,tronco,saya,...brazos.flatMap(b=>[b.alto,b.ante])]
    const p0=nuevo.rostro.attributes.position.array.slice()
    function debajoDeLaCapa(v){
        // El eje del perfil del manto se encuentra 6 mm delante del tronco.
        // Trazar desde él un rayo en planta. Cada anillo conserva su ángulo
        // paramétrico, incluso cuando los pliegues le cambian el radio.
        const {inicio,hombro,puntos}=corteManto
        const p=nuevo.cuerpo.attributes.position
        const centroZ=sol?0:.006,X=v.x,Z=v.z+centroZ,R=hypot(X,Z)
        if(R<.13||v.y<.219)return
        let previo=0,altura=0,radio=0,borde
        for(let i=0;i<hombro.length;i++){
            const [,rx,rz]=hombro[i]
            const k=Math.floor((1+atan2(X/rx,Z/rz)/vuelta)*puntos)%puntos
            const a=inicio+puntos*i+k,b=inicio+puntos*i+(k+1)%puntos
            const x1=p.getX(a),z1=p.getZ(a)+centroZ
            const x2=p.getX(b),z2=p.getZ(b)+centroZ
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
        v.z=Z*f-centroZ
    }
    let guardado
    function expresar(t,pregunta,escucha){
        const fase=(t+1.317+.214*sin(.976*t))%4.27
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
        const boca=pregunta*(.0024+.0021*sin(8.4*t+.66*sin(4.57*t))**2)
        for(const [i,y,k,j,f] of gesto.boca){
            const bordes=escucha*.0015*(1-k)+.0004*f
            puntos.setY(i,y+bordes+(j<3?-1:.32)*boca*k)
        }
        puntos.needsUpdate=true
    }
    if(!sol){
        const base=saya.geometry.attributes.color
        const {color,hilo}=nuevo.saya.attributes
        for(let i=0;i<color.count;i++){
            color.setXYZ(i,.95*base.getX(i),.99*base.getY(i),.917*base.getZ(i))
            hilo.setW(i,2)
        }
    }
    const vuelo=new Float32Array(32*3)
    function tendido(p){
        // Una alforza cambia de dirección a lo largo de la tela. Su línea
        // inferior debe continuar al volver de la última muestra a la primera.
        for(let nivel=0;nivel<4;nivel++){
            const prim=nivel*32
            const f=nivel===3?.175:.236
            const ampliar=1/(1-2*f*(1-cos(vuelta/32)))
            let cx=0,cz=0
            for(let i=0;i<32;i++){
                cx+=p.getX(prim+i)/32;cz+=p.getZ(prim+i)/32
            }
            for(let paso=0;paso<2;paso++){
                for(let i=0;i<32;i++){
                    const a=prim+(i+31)%32,b=prim+i,c=prim+(i+1)%32
                    const x=(p.getX(a)+p.getX(c))*f+p.getX(b)*(1-2*f)
                    const y=(p.getY(a)+p.getY(c))*f+p.getY(b)*(1-2*f)
                    const z=(p.getZ(a)+p.getZ(c))*f+p.getZ(b)*(1-2*f)
                    vuelo[i*3]=cx+(x-cx)*ampliar
                    vuelo[i*3+1]=y
                    vuelo[i*3+2]=cz+(z-cz)*ampliar
                }
                p.array.set(vuelo,prim*3)
            }
        }
    }
    const orillas=Array.from({length:32},(_,j)=>{
        const a=vuelta*j/32,s=sin(a),c=cos(a)
        return {a,s,c,frontal:curva(limite(-c)),recoge:curva(limite((s+.37)*.78)),
            doblez:.008*sin(3*a-.16),sesgo:sin(a*3),curvatura:cos(a*3),
            nervio:sin(a*5),cruce:cos(a*5),vivo:sin(a*7+.9),
            tirante:curva(limite((c+.232)/.77)),espalda:curva(limite((c+.621)/.66)),
            lado:[curva(limite((.85-s)/.55)),curva(limite((.85+s)/.55))]}
    })
    const cola=[1,.977,.942,.67,.37]
    const margenFilas=[0,.011,.029,.071,.104]
    // Integral del retardo cuando la fuerza varía linealmente entre dibujos.
    // La caída tarda lo mismo en una pantalla rápida y en una toma a 30 Hz.
    function arrastre(actual,desde,hasta,u){
        const freno=exp(-u)
        return hasta+(actual-desde)*freno+(desde-hasta)*(1-freno)/u
    }
    // La zona apoyada responde en el instante. La tela que cuelga entre
    // pliegues sigue el impulso tangencial y tarda un poco en asentarse.
    let vueloAnterior
    function vueloLibre(t,canas,eje,ir){
        const caida=eje[1].z-eje[0].z
        const avance=canas[1].position.z-canas[0].position.z
        const alto=max(eje[0].z,eje[1].z)
        const tiron=ir*curva(limite((alto-.38)/.43))
        const dt=t-vueloAnterior?.t
        if(!(dt>=0&&dt<.20))vueloAnterior={t,caida,avance,tiron,antes:caida,paso:avance,tiro:tiron}
        else if(dt>1e-8){
            const v=vueloAnterior
            v.caida=arrastre(v.caida,v.antes,caida,dt*12.2)
            v.avance=arrastre(v.avance,v.paso,avance,dt*10.4)
            v.tiron=arrastre(v.tiron,v.tiro,tiron,dt*9.4)
            v.antes=caida;v.paso=avance;v.tiro=tiron;v.t=t
        }
        return vueloAnterior
    }
    // Al subir el talón el bajo cae desde el muslo sobre la parte superior
    // de la caña. El pie y la parte baja de la pierna se ven bajo el borde.
    function recogerBajo(p,canas,eje,ir,t){
        const libre=vueloLibre(t,canas,eje,ir)
        const habilita=eje.map(o=>ir*curva(limite((o.z-.172)/.29)))
        if(!habilita.some(Boolean)&&libre.tiron<.01)return
        const alto=max(eje[0].z,eje[1].z)
        const apoyo=ir*curva(limite((alto-0.445)/0.425))
        // El cruce de pies entrega la carga de un muslo al otro sin
        // saltar de apoyo al cambiar el orden de los dos talones.
        const parte=curva(limite(.5+(eje[1].z-eje[0].z)*.95+
            (canas[1].position.z-canas[0].position.z)*.59+.31*libre.caida))
        const rodilla=mezcla(canas[0].position.z,canas[1].position.z,parte)
        const vuelo=limite(0.201+.51*rodilla,.159,.36)+0.039*libre.tiron
        const brisa=limite(.63*libre.caida+1.12*libre.avance,-1,1)
        const pliegue=min(1,max(.61*libre.tiron,apoyo))
        const posicion=V(),normal=V(),hacia=V()
        const tira=apoyo*(.62+.38*libre.tiron)
        for(let i=0;i<5*32;i++){
            const {s,c,nervio,cruce,vivo,tirante,espalda,lado}=orillas[i%32]
            const nivel=Math.floor(i/32)
            const f=apoyo*tirante
            const posterior=espalda*(nivel<4?1:mezcla(.63,1,f))
            posicion.fromBufferAttribute(p,i)
            const peso=cola[nivel]
            const ondula=pliegue*peso*(.012*cruce+.011*nervio*brisa+.007*vivo)
            if(f){
                const techo=mezcla(p.getZ(160+i%32),vuelo*(.25+.75*c)+.043*s*(2*parte-1),peso)
                posicion.z=mezcla(posicion.z,min(posicion.z,techo),f)
            }
            const diagonal=(0.032+0.082*c-0.03*c*c)*tira
            const cuelga=.014*pliegue*(cruce+.33*nervio*brisa)
            const ondas=ondula+1.4*cuelga*peso
            const viento=peso*brisa*pliegue
            posicion.z+=ondas*c+.019*viento*s
            posicion.x+=ondas*s+.019*viento*c
            posicion.y+=peso*diagonal+.73*ondas+.016*viento*s
            const margen=.125+f*(0.127-.125+margenFilas[nivel])
            for(let j=0;j<2;j++){
                if(!habilita[j]||!lado[j]||!posterior)continue
                const pierna=canas[j]
                hacia.subVectors(posicion,pierna.position)
                normal.set(s,0,c).applyQuaternion(pierna.quaternion)
                const falta=max(0,margen-hacia.dot(normal))
                posicion.addScaledVector(normal,falta*habilita[j]*lado[j]*posterior)
            }
            p.setXYZ(i,posicion.x,posicion.y,posicion.z)
        }
        tendido(p)
    }
    // Las botas y el brazo ya conocen las caras activas próximas. El paño
    // se recoge contra los mismos planos, suavizando el comienzo del roce.
    function salvarMuro(p){
        const {muros,costados}=actor.userData.movimiento??{}
        if(!muros?.length&&!costados?.length)return
        const lista=[]
        for(const n of [...(costados??[]),...(muros??[])]){
            if(n.d>.74||lista.some(m=>m.x*n.x+m.z*n.z>.999&&m.d<=n.d+.003))continue
            lista.push(n)
        }
        if(!lista.length)return
        for(let i=0;i<32*7;i++){
            let x=p.getX(i),z=p.getZ(i),total=0
            for(let j=lista.length>1?2:1;j>0;j--){
                for(const n of lista){
                    const d=n.d+n.x*x+n.z*z
                    if(d>=.0325)continue
                    const t=d<-.0175?.0075-d:(.0325-d)**2/.100
                    x+=t*n.x
                    z+=t*n.z
                    total+=t
                }
            }
            if(total>0)p.setXYZ(i,x,p.getY(i)+.29*total,z)
        }
    }
    // La orilla de la saya puede encontrar la siguiente contrahuella
    // antes que el pie. Levantar también los pliegues vecinos permite
    // que el tejido mantenga la forma al rodear el canto.
    const realce=new Float32Array(32)
    const reparto=[1,.94,.79,.60,.4,.22,.094,.023]
    const filasBajo=[1,1,1,.71,.36,.104]
    function salvarSuelo(p,suelo){
        realce.fill(0)
        let roce=false
        for(let i=0;i<32;i++){
            const h=suelo(p.getX(i),p.getZ(i))-p.getY(i)
            if(h<-.046)continue
            const t=h<.046?(h+.046)**2/.184:h
            for(let j=0;j<reparto.length;j++){
                const v=t*reparto[j],a=(i+32-j)%32,b=(i+j)%32
                realce[a]=max(realce[a],v)
                realce[b]=max(realce[b],v)
            }
            roce=true
        }
        if(!roce)return
        for(let i=0;i<32;i++)if(realce[i]){
            const vecino=(realce[(i+31)%32]+realce[(i+1)%32])*.5
            const r=max(realce[i],.67*realce[i]+.33*vecino)
            for(let j=0;j<filasBajo.length;j++){
                const k=i+j*32
                p.setY(k,p.getY(k)+r*filasBajo[j])
            }
        }
    }
    function vestirSaya(t,paso,ir,porte=false,suelo){
        const g=nuevo.saya,p=g.attributes.position
        const base=saya.geometry.attributes.position
        const canas=saya.parent.children.filter(o=>o.name==='Pierna y caña')
        const altos=saya.parent.children.filter(o=>o.name==='Muslo cubierto')
        const eje=canas.map(o=>V(0,-1,0).applyQuaternion(o.quaternion))
        if(!porte){
            // Al frenar de golpe la velocidad ya es cero pero el pie de atrás
            // sigue recogiendo la tela. Medir su posición bajo la rodilla.
            const pies=actor.userData.apoyos
            const abierto=max(abs(pies[0].position.z),abs(pies[1].position.z))
            const fondo=.59*curva(limite((abierto-.112)/.141))
            ir=max(ir,fondo,curva(limite((max(eje[0].z,eje[1].z)-.316)/.273)))
        }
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
            const {a,s,c,frontal,recoge,sesgo,doblez,curvatura}=orillas[i%32],k=Math.floor(i/32)
            const f=[1,1,1,.75,.49,.26,.085,0,0][k]
            const x=base.getX(i),z=base.getZ(i),y=base.getY(i)
            const pliegue=.012*cos(5*a+.28+.43*f)+doblez
            const caida=f*(.165+.009*curvatura-.045*recoge-.022*frontal-.041*ir)
            const aire=.013*f*ir*sin(vuelta*paso+a)
            const d=cotas[k]+caida-aire
            centro(0,d,iz);centro(1,d,de)
            // El vuelo rodea la unión de las dos secciones de pantorrilla.
            // Se cambia de pierna en la normal del paño, no según la abscisa.
            const dx=de.x-iz.x,dz=de.z-iz.z
            const apoyo=limite((s*dx+c*dz)/.188,-1,1)
            const cerca=.5+.5*apoyo*(1+.35*(1-apoyo*apoyo))
            const bajo=curva(limite((d-.27)/.26))
            const libre=(s*dx+c*dz)/max(.21,hypot(dx,dz))
            const u=mezcla(cerca,.5+.5*libre*(1+.26*(1-libre*libre)),bajo)
            const altura=mezcla(cerca,.5+.39*libre,bajo)
            const peso=ir*limite((d-.08)/.21)
            const onda=1+.8*pliegue+.023*(i%2?1:-1)
            const rx=.098+.065*limite(d/.7)+.021*bajo,rz=.147+.055*limite(d/.7)+.035*abs(dz)+.022*bajo
            p.setXYZ(i,
                mezcla(x*(.989+pliegue)+.005*f*sesgo,mezcla(iz.x,de.x,u)+rx*s*onda,peso),
                mezcla(y-caida+aire,mezcla(iz.y,de.y,altura)+.125*frontal*rodilla*limite((d-.05)/.21)*limite((.68-d)/.22),peso),
                mezcla(z*(1+pliegue)+.008*f,mezcla(iz.z,de.z,u)+rz*c*onda+
                    flexion*limite((d-.22)/.28)*(.042+.088*max(0,c)),peso))
        }
        tendido(p)
        if(!porte){
            recogerBajo(p,canas,eje,ir,t)
            salvarMuro(p)
            if(suelo)salvarSuelo(p,suelo)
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
    // Los dedos de la mano izquierda se extienden entre el agarre de
    // la correa y el braceo. Ambos estados tienen los mismos nudillos.
    function abriendo(g,u){
        if(u<=0)return g.cerrada
        if(u>=1)return g.libre
        const intermedia=g.mixta??=g.libre.clone()
        const p=intermedia.attributes.position
        const a=g.cerrada.attributes.position.array,b=g.libre.attributes.position.array
        for(let i=0;i<a.length;i++)p.array[i]=mezcla(a[i],b[i],u)
        p.needsUpdate=true
        intermedia.computeVertexNormals()
        return intermedia
    }
    function presentar({forma='viaje',t=0,velocidad=0,escucha=0,pregunta=0,mirada=0,ramal=false,porte=null,suelo=null,espacio=1,pensar=0,peso=0,atencion=0,descanso=0,marcha,aproximar=0}={}){
        if(guardado)throw Error('Restaurar el actor antes de la toma siguiente')
        guardado=elementos.map(o=>[o,o.geometry,o.position.clone(),o.quaternion.clone()])
        if(forma==='base')return
        const cambiar=forma==='viaje'
        const ciclo=actor.userData.ciclo||0
        const respira=ines?sin(t*2.04+1.79):sol?sin(t*2.26+3.1):sin(t*2.39+.74)
        const paso=cos(vuelta*ciclo),ir=limite(velocidad/1.26),suelto=1-ir
        const avanzar=marcha===undefined?0:limite(marcha)
        // Al recoger el brazo hay algo de aceleración en cada extremo. El
        // tramo central conserva la velocidad al pasar sobre el abdomen.
        const u=avanzar,r=.166
        const alPaso=(u<r?.5*u*u/r:u>1-r?1-r-.5*(1-u)**2/r:u-r*.5)/(1-r)
        if(cambiar){
            if(sol)expresarSol(t,pregunta,escucha)
            else{
                expresar(t,pregunta,escucha)
                vestirSaya(t,ciclo,porte?1:ir,!!porte,suelo)
            }
            cabeza.geometry=nuevo.rostro
            tronco.geometry=porte?nuevo.recogido:nuevo.cuerpo
            for(let i=0;i<2;i++){
                const b=brazos[i],g=nuevo.brazos[i]
                b.alto.geometry=g.manga
                b.ante.geometry=porte?g.carga:beltran?(i?g.libre:g.cerrada):
                    i||sol?g.libre:abriendo(g,ramal?0:curva(limite((alPaso-.032)/.408)))
            }
        }
        if(beltran){
            // Los objetivos de la bolsa y el pulso del testimonio proceden
            // del gesto de la fila. Conservar aquí la posición de las manos.
        }else if(ines){
            const r=pensar,decir=pregunta
            tronco.position.x+=.018*peso-.009*r
            tronco.position.z-=.007*r+.013*decir
            tronco.rotation.z+=.039*peso+.029*r
            tronco.rotation.y+=-.068+.156*r+.078*atencion
            tronco.rotation.x+=.012-.079*r-.019*decir+.008*respira
            cabeza.position.y-=.013
            cabeza.position.z-=.009+.011*r
            cabeza.rotation.x+=-.228*r+.073*decir-.018*respira
            cabeza.rotation.y+=.204*atencion-.119*r
            cabeza.rotation.z+=.041*peso+.042*r
            for(const b of brazos){
                const s=b.lado
                b.alto.position.set(s*.174,.402+.004*respira-.007*s*peso+.017*r*s,
                    -.014-.011*r-.008*decir+s*.004*respira)
            }
            const izquierda=V(-.097+.041*r,.104-.022*r+.006*respira,-.211-.046*r)
            colocar(brazos[0],izquierda,.33-.52*r,.31)
            const derecha=V(.243+.005*respira,-.062+.009*respira,-.149-.013*atencion)
            derecha.lerp(V(.033+.011*sin(2*t),.191+.01*respira,-.251+.012*sin(3*t)),r)
            derecha.lerp(V(.157+.036*sin(2.2*t),.163+.013*respira,-.312-.043*espacio),decir)
            colocar(brazos[1],derecha,-.24+.58*decir+.84*r,.35)
        }else if(sol){
            // Se abre la mano de este lado tras el gesto de la arriera.
            // El otro codo descansa próximo a la cadera.
            tronco.position.x+=.011-.003*respira+.014*peso
            tronco.rotation.z+=-.021+.013*pregunta
            tronco.rotation.y+=-.084+.076*pregunta-.017*sin(t*1.11)
            tronco.rotation.x+=.018-.036*escucha+.012*pregunta
            cabeza.position.y-=.014
            cabeza.position.z-=.007
            cabeza.rotation.z+=.028+.042*escucha-.063*pregunta
            cabeza.rotation.y+=.19*atencion
            cabeza.rotation.x-=.056*pensar
            for(const b of brazos){
                const s=b.lado
                b.alto.position.set(s*.174,.404+(s>0?.006:-.004)+.003*respira+.013*pregunta*(s<0?1:0),
                    -.009+.006*s*respira)
            }
            const izquierda=V(-.251-.004*respira,-.093+.007*respira,-.105-.01*respira)
            const respuesta=V(-.174+.022*sin(4*t),.211+.013*respira,-.248-.134*espacio)
            izquierda.lerp(respuesta,pregunta)
            colocar(brazos[0],izquierda,.14-.93*pregunta,.21)
            colocar(brazos[1],V(.243+.005*respira,-.029+.011*respira,-.153-.016*escucha),-.24,.19)
        }else if(!ramal&&!porte&&aproximar<1){
            // Peso sobre la pierna de apoyo. Las botas conservan sus matrices.
            tronco.position.x+=suelto*(-.008+.003*sin(t*.71)+.019*peso)
            tronco.rotation.z+=suelto*(.026+.037*peso)-.017*ir*sin(vuelta*ciclo)
            tronco.rotation.y+=suelto*(.105-.094*pregunta+.022*sin(t*1.1))
            tronco.rotation.x+=.025-.039*escucha+.056*pregunta
            cabeza.position.y-=cambiar?.020:.012
            cabeza.position.z-=.007+.005*escucha
            cabeza.rotation.x+=.031*pregunta-.056*escucha-.010*respira
            cabeza.rotation.y+=suelto*(-.106+limite(mirada,-.50,.50)-.05*sin(t*.72))
            cabeza.rotation.z+=suelto*(-.06+.048*pregunta-.037*escucha-.04*peso)
            cabeza.rotation.y+=suelto*(.23*atencion+.069*pensar)
            cabeza.rotation.x-=suelto*(.11*pensar+.027*descanso)
            for(const b of brazos){
                const s=b.lado
                b.alto.position.set(s*.169,.416+(s<0?.009:-.006)+.004*respira+.009*ir*paso*s,
                    -.012+.024*s*ir*paso)
            }
            const izquierda=V(-.041-.006*respira,.285+.007*respira+.012*ir*paso,
                (cambiar?-.190:-.163)-.007*ir-.005*escucha)
            colocar(brazos[0],izquierda,.31,.52)
            const z=.182*paso*ir-.074-.013*respira-.042*descanso*suelto
            const derecha=V(.256+.009*respira-.011*ir,-.112+.034*ir*paso*paso+.009*respira,z)
            derecha.lerp(V(.119,.082+.011*respira,-.178),suelto*pensar)
            derecha.lerp(V(.148+.029*sin(t*2.31),.238+.03*respira,-.249-.13*espacio+.03*respira),pregunta)
            colocar(brazos[1],derecha,-.24+.81*pregunta,.21+.25*ir)
        }
        // Al coger el ramal, conservar la mano que recibió la cuerda y el
        // tronco. Una explicación breve aún puede señalar con la otra mano.
        if((ramal||aproximar>0)&&!porte&&!sol){
            let desde
            if(!ramal&&aproximar<1){
                desde=[]
                for(const [o,,p,q] of guardado){
                    if(o===saya)continue
                    desde.push([o,o.position.clone(),o.quaternion.clone()])
                    o.position.copy(p)
                    o.quaternion.copy(q)
                }
            }
            cabeza.position.y-=cambiar?.020:.012
            cabeza.position.z-=.007
            cabeza.rotation.x+=.028*pregunta-.053*escucha-.010*respira
            cabeza.rotation.y+=.17*atencion
            if(pregunta>.0001){
                const b=brazos[1],previo=b.alto.quaternion.clone(),codo=b.ante.quaternion.clone()
                colocar(b,V(.174+.026*sin(t*2.31),.205+.012*respira,-.211-.106*espacio),.47,.38)
                b.alto.quaternion.slerp(previo,1-pregunta)
                b.ante.quaternion.slerp(codo,1-pregunta)
            }
            if(desde)for(const [o,p,q] of desde){
                o.position.lerp(p,1-aproximar)
                o.quaternion.slerp(q,1-aproximar)
            }
        }
        // El gesto de espera se retira al adquirir un paso. Durante la marcha
        // los ejes pertenecen por completo a la animación de locomoción.
        if(!porte&&!sol&&alPaso>0){
            for(const [o,,p,q] of guardado){
                if(o===saya)continue
                const c=alPaso
                o.position.lerp(p,c)
                o.quaternion.slerp(q,c)
                if(o===cabeza){
                    o.position.y-=c*(cambiar?.020:.012)
                    o.position.z-=c*.007
                }
            }
        }
        if(porte?.desdeCarro&&porte.inclina>.09){
            // Cuando el codo queda por encima del hombro, evitar el eje
            // inestable de una rotación única desde el brazo en reposo.
            for(const {alto,ante,lado} of brazos){
                const previo=alto.quaternion.clone()
                const dir=vertical.clone().applyQuaternion(previo)
                const inter=V(lado*.8191520442889918,0,-.573576436351046)
                const q=Q().setFromUnitVectors(inter,dir).multiply(Q().setFromUnitVectors(vertical,inter))
                const u=curva(limite((dir.y+.4)/1.4))*curva(limite((porte.inclina-.09)/.30))
                alto.quaternion.slerp(q,u)
                ante.quaternion.premultiply(alto.quaternion.clone().invert().multiply(previo))
            }
        }
        if(cambiar)for(const b of brazos)modelarManga(b,porte)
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
        for(const g of [nuevo.rostro,nuevo.cuerpo,nuevo.recogido,nuevo.saya,...nuevo.brazos.flatMap(o=>Object.values(o))])g?.dispose()
    }
    return {presentar,restaurar,liberar}
}
