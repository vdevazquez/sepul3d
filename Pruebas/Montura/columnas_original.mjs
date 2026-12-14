/**
 * Codificación reversible del glTF de taller. Los índices pasan a diferencias modulares.
 * Las posiciones se predicen por eje sobre el patrón de bits. Se codifica el
 * signo en el bit bajo y se agrupan los bytes de igual peso. Las normales
 * y las UV se estiman con las caras ya recuperadas. Se conserva el residuo
 * binario exacto, incluso cuando la normal cuantizada difiere del producto
 * vectorial de la cara. Las primitivas sin UV mantienen el resto de datos.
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
  for(let t=0;t<3;t++){
   let prev=0
   for(let j=0;j<m;j++){
    const q=p+(3*j+t)*4
    if(invertir){
     let code=0
     for(let r=0;r<4;r++)code|=raw[p+(t*4+r)*m+j]<<(8*r)
     prev=(prev+((code>>>1)^-(code&1)))>>>0
     content.setUint32(q,prev,true)
    }else{
     const v=vista.getUint32(q,true),d=v-prev,code=(d<<1)^(d>>31)
     for(let r=0;r<4;r++)bytes[p+(t*4+r)*m+j]=code>>(r*8)
     prev=v
    }
   }
  }
  if(a.TEXCOORD_0===undefined)continue
  // Una misma cara comparte vértices. La normal de la cara de menor índice
  // da más precisión en la proyección que la normal redondeada al exportar.
  const scan=invertir?content:vista
  const indices=j=>stride===2?scan.getUint16(base+2*j,true):scan.getUint32(base+4*j,true)
  const normalGeom=new Float32Array(3*m),padre=new Int32Array(m).fill(-1)
  const v=(j,t)=>scan.getFloat32(p+12*j+4*t,true)
  for(let j=0;j<count;j+=3){
   const a=indices(j),b=indices(j+1),c=indices(j+2)
   const x0=v(a,0),y0=v(a,1),z0=v(a,2)
   const x1=v(b,0)-x0,y1=v(b,1)-y0,z1=v(b,2)-z0,x2=v(c,0)-x0,y2=v(c,1)-y0,z2=v(c,2)-z0
   const x=y1*z2-z1*y2,y=z1*x2-x1*z2,z=x1*y2-y1*x2
   const h=Math.sqrt(x*x+y*y+z*z)||1,r=Math.min(a,b,c)
   for(const id of [a,b,c])if(padre[id]===-1||padre[id]>r){
    padre[id]=r
    normalGeom[3*id]=x/h;normalGeom[3*id+1]=y/h;normalGeom[3*id+2]=z/h
   }
  }
  const correccion=new Float32Array(m*2)
  const g=where(a.NORMAL),uv=where(a.TEXCOORD_0),pos=invertir?content:vista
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
    const x=pos.getFloat32(p+12*j,true),y=-pos.getFloat32(p+12*j+8,true),z=pos.getFloat32(p+12*j+4,true)
    const i=normalGeom[3*j],k=-normalGeom[3*j+2],l=normalGeom[3*j+1]
    const flat=Math.abs(l)>.999,normal=Math.sqrt(i*i+k*k)||1
    const u=flat?1:-k/normal,v=flat?0:i/normal
    const f=Math.fround,a=f(-l*v),b=f(l*u),c=f(f(i*v)-f(k*u))
    float[0]=f(x*u)+f(y*v);float[1]=1-f(f(f(x*a)+f(y*b))+f(z*c))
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
