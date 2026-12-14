/**
 * Codificación reversible del glTF de taller. Los índices pasan a diferencias modulares.
 * Las posiciones se predicen por eje sobre el patrón de bits. Se codifica el
 * signo en el bit bajo cuando la coordenada no se repite. Las normales
 * y las UV se estiman con las caras ya recuperadas. Se conserva el residuo
 * binario exacto, incluso cuando la normal cuantizada difiere del producto
 * vectorial de la cara. Las primitivas sin UV omiten esa fase.
 * Preserva byte por byte los GLB. La compilación comprueba cada ida y vuelta.
 */
export function transponer(raw,invertir=false){
 const vista=new DataView(raw.buffer,raw.byteOffset,raw.byteLength)
 const n=vista.getUint32(12,true),glb=JSON.parse(new TextDecoder().decode(raw.subarray(20,20+n)))
 const bytes=Uint8Array.from(raw),content=new DataView(bytes.buffer)
 const where=index=>{
  const a=glb.accessors[index],v=glb.bufferViews[a.bufferView]
  return 28+n+(v.byteOffset||0)+(a.byteOffset||0)
 }
 const float=new Float32Array(2),bits=new Uint32Array(float.buffer)
 for(const mesh of glb.meshes)for(const {attributes:a,indices:idx} of mesh.primitives){
  const count=glb.accessors[idx].count,base=where(idx),stride=glb.bufferViews[glb.accessors[idx].bufferView].byteLength/count
  if(stride!==2&&stride!==4)throw Error('Disposición de vértice no prevista')
  let last=0
  for(let j=0;j<count;j++){
    if(invertir){
      let d=0
      for(let t=0;t<stride;t++)d|=raw[base+t*count+j]<<(8*t)
      last=(last+d)>>>0
      if(stride===2)content.setUint16(base+2*j,last,true);else content.setUint32(base+4*j,last,true)
    }else{
      const k=stride===2?vista.getUint16(base+2*j,true):vista.getUint32(base+4*j,true)
      for(let t=0;t<stride;t++)bytes[base+t*count+j]=(k-last)>>(t*8)
      last=k
    }
  }
  const p=where(a.POSITION),m=glb.accessors[a.POSITION].count
  // Para cada eje, referencias a los 16 valores más recientes. Una posición
  // de glTF ha de ser finita. Usamos este dominio para reservar los 16 códigos
  // sin colisiones ni pérdida de precisión, incluso entre -0 y +0.
  const R=0xff000000,mitad=0x7f800000
  for(let t=0;t<3;t++){
   const anteriores=new Uint32Array(16)
   let prev=0
   for(let j=0;j<m;j++){
    const q=p+(3*j+t)*4
    let valor,hit
    if(invertir){
     const code=vista.getUint32(q,true)
     hit=code<16?code:-1
     if(hit>=0)valor=anteriores[hit]
     else{
      const k=code-16
      valor=prev+((k>>>1)^-(k&1))
      if(valor<0)valor+=R
      if(valor>=R)valor-=R
     }
     content.setUint32(q,valor>=mitad?valor+0x800000:valor,true)
    }else{
     const bits=vista.getUint32(q,true)
     if((bits&0x7fffffff)>=mitad)throw Error('Posición no finita en el GLB')
     valor=bits>=0x80000000?bits-0x800000:bits
     hit=anteriores.indexOf(valor)
     let d=valor-prev
     if(d< -mitad)d+=R
     if(d>=mitad)d-=R
     const code=hit<0?16+(((d<<1)^(d>>31))>>>0):hit
     content.setUint32(q,code,true)
    }
    if(hit!==0){
     anteriores.copyWithin(1,0,hit<0?15:hit)
     anteriores[0]=valor
    }
    prev=valor
   }
  }
  if(a.NORMAL===undefined)continue
  // Una misma cara comparte vértices. La normal de la cara de menor índice
  // da más precisión en la proyección que la normal redondeada al exportar.
  const scan=invertir?content:vista
  const indices=j=>stride===2?scan.getUint16(base+2*j,true):scan.getUint32(base+4*j,true)
  const normalGeom=new Float32Array(3*m),padre=new Int32Array(m).fill(-1)
  const v=(j,t)=>scan.getFloat32(p+12*j+4*t,true)
  for(let j=0;j<count;j+=3){
   const a=indices(j),b=indices(j+1),c=indices(j+2)
   const f=Math.fround
   // Blender triangula numerosos cuadriláteros como ABC + ACD. En ese caso
   // las diagonales y el redondeo simple reproducen mejor la normal de taller.
   const d=j+5<count&&indices(j+3)===a&&indices(j+4)===c?indices(j+5):null
   const seguido=d!==null
   const v0=seguido?d:a
   const x1=f(v(b,0)-v(v0,0)),y1=f(v(b,1)-v(v0,1)),z1=f(v(b,2)-v(v0,2)),
         x2=f(v(c,0)-v(a,0)),y2=f(v(c,1)-v(a,1)),z2=f(v(c,2)-v(a,2))
   const x=f(f(y1*z2)-f(z1*y2)),y=f(f(z1*x2)-f(x1*z2)),z=f(f(x1*y2)-f(y1*x2))
   const h=f(1/f(Math.sqrt(f(f(f(x*x)+f(z*z))+f(y*y)))||1))
   const r=seguido?Math.min(a,b,c,d):Math.min(a,b,c)
   for(const id of seguido?[a,b,c,d]:[a,b,c])if(padre[id]===-1||padre[id]>r){
    padre[id]=r
    normalGeom[3*id]=x*h;normalGeom[3*id+1]=y*h;normalGeom[3*id+2]=z*h
   }
   if(seguido)j+=3
  }
  const correccion=new Float32Array(m*2)
  const g=where(a.NORMAL),uv=a.TEXCOORD_0===undefined?-1:where(a.TEXCOORD_0),pos=invertir?content:vista
  for(let j=0;j<m;j++){
    {
    // Solo se redondea la estimación. La diferencia se calcula en bits.
    const f=Math.fround,aprox=t=>f(Math.round(normalGeom[3*j+t]*10000)/10000)
    const x=aprox(0),y=aprox(1),z=aprox(2)
    const l=f(1/f(Math.sqrt(f(f(f(x*x)+f(y*y))+f(z*z)))||1))
    for(let t=0;t<3;t++){
      const index=g+j*12+t*4
      float[0]=(t===0?x:t===1?y:z)*l
      let est=bits[0]
      if(padre[j]>=0&&padre[j]<j)est=pos.getUint32(g+padre[j]*12+t*4,true)
      if(invertir){
        let diff=0
        for(let q=0;q<4;q++)diff|=raw[g+(t*4+q)*m+j]<<(8*q)
        content.setUint32(index,est+((diff>>>1)^-(diff&1)),true)
      }else{
        const delta=vista.getUint32(index,true)-est,diff=(delta<<1)^(delta>>31)
        for(let q=0;q<4;q++)bytes[g+(t*4+q)*m+j]=diff>>(8*q)
      }
    }
    }
    if(uv<0)continue
    const x=pos.getFloat32(p+12*j,true),y=-pos.getFloat32(p+12*j+8,true),z=pos.getFloat32(p+12*j+4,true)
    const i=normalGeom[3*j],k=-normalGeom[3*j+2],l=normalGeom[3*j+1]
    const f=Math.fround
    const flat=Math.abs(l)>.999,inv=f(1/f(Math.sqrt(f(f(i*i)+f(k*k)))||1))
    const u=flat?1:f(-k*inv),v=flat?0:f(i*inv)
    const a=f(-l*v),b=f(l*u),c=f(f(i*v)-f(k*u))
    float[0]=f(x*u)+f(y*v)
    float[1]=1-(f(f(f(x*a)+f(y*b))+f(z*c)))
    for(let t=0;t<2;t++){
      const index=uv+j*8+t*4
      const estimated=float[t],id=padre[j]
      if(id>=0&&id<j)float[t]=estimated+correccion[2*id+t]
      if(invertir){
        let diff=0
        for(let q=0;q<4;q++)diff|=raw[uv+(t*4+q)*m+j]<<(8*q)
        content.setUint32(index,bits[t]+((diff>>>1)^-(diff&1)),true)
      }else{
        const delta=vista.getUint32(index,true)-bits[t],diff=(delta<<1)^(delta>>31)
        for(let q=0;q<4;q++)bytes[uv+(t*4+q)*m+j]=diff>>(8*q)
      }
      correccion[2*j+t]=pos.getFloat32(index,true)-estimated
    }
  }
 }
 return bytes
}
