// Corteza interpretada. Repite en la circunferencia de cada fuste.
// Las áreas más claras siguen un campo de color distinto de la fisuración.
import * as T from 'three'
export function texturaCorteza(n=512){
 let seed=10552
 const r=()=> (seed=seed*16807%2147483647)/2147483647
 const f=Float32Array.from({length:512*512},()=>r()-.5)
 function ruido(u,v,w,h){
    let x=u*w,y=v*h
    const a=Math.floor(x),b=Math.floor(y),p=a&(w-1),q=(a+1)&(w-1),l=(b&(h-1))*512,m=((b+1)&(h-1))*512
    x-=a;y-=b;x=x*x*(3-2*x);y=y*y*(3-2*y)
    return (1-y)*((1-x)*f[l+p]+x*f[l+q])+y*((1-x)*f[m+p]+x*f[m+q])
 }
 const pixels=new Uint8ClampedArray(n*n*4)
 const suave=T.MathUtils.smoothstep
 for(let y=0,k=0;y<n;y++)for(let x=0;x<n;x++,k+=4){
    const u=(x+.5)/n,v=(y+.5)/n
    const nudo=ruido(u+.44,v+.663,8,4)+.494*ruido(u,v,16,16)+.218*ruido(u,v,64,32)
    const peca=ruido(u,v,256,256)+.6*ruido(u,v,512,512)+.675*(r()-.5)
    const z=u+.061*nudo+.008*ruido(u,v,32,64)+.003*peca
    const surco=ruido(z,v,32,8)+.671*ruido(z,v,64,8)+.219*ruido(z,v,128,64)+.116*peca
    const veta=ruido(z,v,256,32)+.446*ruido(z,v,128,64)+.237*ruido(z,v,512,128)
    const liquen=suave(nudo+.156*peca-.14*veta,.247,.421)
    const junta=suave(surco+.053*peca,.21,.425)
    const mota=suave(ruido(u,v,32,64)+.123*peca,.24,.397)
    const l=.488+.29*peca+.198*veta+.098*mota-.281*junta-.178*surco+.132*nudo
    pixels[k]=255*(l+.077+.136*liquen)
    pixels[k+1]=255*(l+.015+.214*liquen)
    pixels[k+2]=255*(l-.028+.093*liquen-.054*mota)
    pixels[k+3]=255
 }
 const tex=new T.DataTexture(new Uint8Array(pixels.buffer),n,n)
 tex.wrapS=tex.wrapT=T.RepeatWrapping
 tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.anisotropy=4
 tex.generateMipmaps=true;tex.needsUpdate=true
 return tex
}
