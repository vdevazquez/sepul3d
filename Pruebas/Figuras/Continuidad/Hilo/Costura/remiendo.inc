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

