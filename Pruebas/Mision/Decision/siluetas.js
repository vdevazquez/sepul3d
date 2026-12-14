// Proyección de los triángulos del porte sobre centros de píxel.
// La huella aislada de cada parte se conserva aunque delante haya otra figura.
// Las pruebas llaman al lector tras actualizar las matrices de la pose.
(ancho,alto)=>{
  if(![ancho,alto].every(n=>Number.isSafeInteger(n)&&n>0&&n<=4096))throw Error('Resolución de control.')
  const n=ancho*alto
  const profundidad=new Float64Array(n),clase=new Uint8Array(n),capas=new Uint8Array(n),unicos=new Uint32Array(n)
  const tipos=['fondo','saco','izquierda','derecha','ojos','piel','pelo y tocado','Elvira','Beltrán','fila','Inés','puesto','mula','corral','otro saco','otros']
  // Los seis primeros bits corresponden a las seis primeras superficies observadas.
  const objetivos={saco:1,izquierda:2,derecha:4,ojos:8,cara:8|16,cabeza:8|16|32}
  const {min,max,ceil,floor,abs}=Math
  let utilizados=0,proyecciones=new Float64Array(0)
  function triangular(ax,ay,az,bx,by,bz,cx,cy,cz,sentido,k){
    const area=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
    if(area*sentido>0||abs(area)<1e-10)return
    const x0=max(0,ceil(min(ax,bx,cx)-.5)),x1=min(ancho-1,floor(max(ax,bx,cx)-.5))
    const y0=max(0,ceil(min(ay,by,cy)-.5)),y1=min(alto-1,floor(max(ay,by,cy)-.5))
    if(x1<x0||y1<y0)return
    const ub=(cy-ay)/area,vb=(ax-cx)/area,uc=(ay-by)/area,vc=(bx-ax)/area
    const dzb=bz-az,dzc=cz-az
    const capa=k<=6?1<<(k-1):0
    for(let y=y0;y<=y1;y++){
      let b=(x0+.5-ax)*ub+(y+.5-ay)*vb
      let c=(x0+.5-ax)*uc+(y+.5-ay)*vc
      for(let x=x0,i=y*ancho+x0;x<=x1;x++,i++,b+=ub,c+=uc){
        if(b<0||c<0||b+c>1)continue
        if(capa){
          if(!capas[i])unicos[utilizados++]=i
          capas[i]|=capa
        }
        // 1 / distancia axial es lineal en la proyección en perspectiva.
        const z=az+b*dzb+c*dzc
        if(z>profundidad[i]){profundidad[i]=z;clase[i]=k}
      }
    }
  }
  // Recortar en coordenadas homogéneas antes de dividir por W. El recorte
  // lateral se limita al rectángulo de la pantalla en la fase de barrido.
  function cortar(p,w,signo){
    const recorte=[]
    let a=p.at(-1),d=(a[2]-w)*signo
    for(const b of p){
      const e=(b[2]-w)*signo
      if((d<0)!==(e<0)){
        const t=d/(d-e)
        recorte.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,w])
      }
      if(e>=0)recorte.push(b)
      a=b;d=e
    }
    return recorte
  }
  function medir(stage,mascara=false,principal=''){
    const {cam,nodes,porte}=stage
    const {actor,saco}=principal?{actor:nodes[principal]}:porte.inspeccion
    const leyenda=tipos.slice()
    if(principal){
      if(!['ines','sol'].includes(principal)||!actor?.visible||porte)throw Error('El diálogo requiere un interlocutor visible en reposo.')
      leyenda[7]='cuerpo del interlocutor'
      leyenda.push('Elvira')
    }
    const manos=(actor.userData.palmas??[]).map(p=>p.parent)
    if(!cam.isPerspectiveCamera||abs(cam.aspect-ancho/alto)>1e-5)throw Error('La cámara del juego y la rejilla deben tener el mismo aspecto.')
    cam.updateWorldMatrix(true,false)
    const vp=cam.projectionMatrix.clone().multiply(cam.matrixWorldInverse)
    const local=vp.clone(),cerca=cam.near,lejos=cam.far
    const recortadas=new Set()
    let triangulos=0
    utilizados=0
    profundidad.fill(0);clase.fill(0);capas.fill(0)
    function malla(o,grupo){
      if(!o.isMesh||o.material?.visible===false)return
      if(Array.isArray(o.material)||o.isSkinnedMesh||o.isInstancedMesh||o.morphTargetInfluences?.length)
        throw Error('Aún sin separar para la prueba de silueta '+o.name)
      const g=o.geometry,idx=g.index?.array,{position:p,hilo}=g.attributes
      const matriz=local.multiplyMatrices(vp,o.matrixWorld).elements
      const total=idx?idx.length:p.count
      const sentido=(o.material.side===2?0:o.material.side===1?-1:1)*(o.matrixWorld.determinant()<0?-1:1)
      if(proyecciones.length<6*p.count)proyecciones=new Float64Array(6*p.count)
      const q=proyecciones
      for(let i=0,j=0;i<p.count;i++,j+=6){
        const x=p.getX(i),y=p.getY(i),z=p.getZ(i)
        const a=matriz[0]*x+matriz[4]*y+matriz[8]*z+matriz[12]
        const b=matriz[1]*x+matriz[5]*y+matriz[9]*z+matriz[13]
        const w=matriz[3]*x+matriz[7]*y+matriz[11]*z+matriz[15]
        q[j]=a;q[j+1]=b;q[j+2]=w
        q[j+3]=(a/w+1)*ancho/2;q[j+4]=(1-b/w)*alto/2;q[j+5]=1/w
      }
      const mano=grupo===7?manos.indexOf(o):-1
      const cabeza=grupo===7&&o.name==='Cabeza y tocado'
      const otro=grupo!==1&&/^Saco [12]$/.test(o.name)?14:grupo
      for(let j=g.drawRange.start,fin=min(total,g.drawRange.start+g.drawRange.count);j<fin;j+=3){
        const a=6*(idx?idx[j]:j),b=6*(idx?idx[j+1]:j+1),c=6*(idx?idx[j+2]:j+2)
        const za=q[a+2],zb=q[b+2],zc=q[c+2]
        if(max(za,zb,zc)<cerca||min(za,zb,zc)>lejos)continue
        let k=otro
        if(mano!==-1||cabeza){
          // Códigos de tejido de PrototipoWeb/figuras.js. El parpadeo
          // añade una fracción y no altera el código entero del párpado.
          const h=floor(hilo.getW(a/6))%32
          if(mano!==-1&&h===5)k=2+mano
          if(cabeza)k=h===8||h===18?4:h===4||h===14?5:6
        }
        triangulos++
        if(min(za,zb,zc)>=cerca&&max(za,zb,zc)<=lejos){
          if(k<=6&&(
            min(q[a+3],q[b+3],q[c+3])<0||min(q[a+4],q[b+4],q[c+4])<0||
            max(q[a+3],q[b+3],q[c+3])>=ancho||max(q[a+4],q[b+4],q[c+4])>=alto
          ))recortadas.add(tipos[k])
          triangular(q[a+3],q[a+4],q[a+5],q[b+3],q[b+4],q[b+5],q[c+3],q[c+4],q[c+5],sentido,k)
        }else{
          if(k<=6)recortadas.add(tipos[k])
          let poligono=[a,b,c].map(i=>[q[i],q[i+1],q[i+2]])
          poligono=cortar(poligono,cerca,1)
          if(!poligono.length)continue
          poligono=cortar(poligono,lejos,-1).map(([x,y,w])=>[(x/w+1)*ancho/2,(1-y/w)*alto/2,1/w])
          for(let i=2;i<poligono.length;i++)
            triangular(...poligono[0],...poligono[i-1],...poligono[i],sentido,k)
        }
      }
    }
    function raiz(o,k){
      if(!o?.visible)return
      o.updateWorldMatrix(true,true)
      o.traverseVisible(h=>malla(h,k))
    }
    raiz(saco,1);raiz(actor,7)
    const grupo={fila0:8,ines:10,puesto:11,mula:12,corral:13}
    if(principal)grupo.elvira=16
    for(const [id,o] of Object.entries(nodes))
      if(o!==actor)raiz(o,grupo[id]??(/^fila/.test(id)?9:15))
    const partes={}
    for(const [nombre,bits] of Object.entries(objetivos)){
      const ocultan=new Uint32Array(leyenda.length)
      let aislada=0,visible=0
      for(let j=0;j<utilizados;j++){
        const i=unicos[j]
        if(!(capas[i]&bits))continue
        aislada++
        if(bits&(1<<(clase[i]-1)))visible++
        else ocultan[clase[i]]++
      }
      const ocultacion={}
      for(let j=0;j<ocultan.length;j++)if(ocultan[j])ocultacion[leyenda[j]]=ocultan[j]
      partes[nombre]={aislada,visible,ocultacion}
    }
    return {partes,recortadas:[...recortadas],triangulos,...(mascara?{clase:clase.slice(),capas:capas.slice(),tipos:leyenda}:{})}
  }
  return medir
}
