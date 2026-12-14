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
function caminarBestia(p,cuerpo,cabeza,orejas,cola,patas,sacos,oveja) {
    const relojPaso=reloj();
    const offset=cabeza.position.y;
    let ultimoTrote=0,instante;
    p.userData.apoyos=patas.map(o=>o.pie);
    p.userData.animate=(t,v=0,carga=0,ramal=false,suelo=plano,ubicacion,pesos)=>{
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
        const enSuelo=!oveja&&suelo!==plano,guiada=enSuelo&&!pesos;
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
            if(guiada){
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
            const anclaje=min(yMax-reserva,referencia+cuerpo.position.y-z*sin(cuerpo.rotation.x));
            articulada(q,x,anclaje,z,l,hPie,!delante);
        }
        for(let i=0;i<sacos.length;i++) sacos[i].visible=ubicacion?ubicacion['S'+(i+1)]==='mula':i<carga;
        p.userData.ciclo=fase;
    };
    p.userData.animate(0);
}

