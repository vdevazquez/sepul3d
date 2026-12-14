// Materiales métricos originales. Las proporciones se estiman a partir de las fotos.
// La altura se usa para la iluminación, nunca para desplazar una arista medida.
// Generador compartido por Blender, Three y la exportación de mapas lineales.
function campo(semilla){
 const r=()=> (semilla=semilla*16807%2147483647)/2147483647
 const caja=Float32Array.from({length:512*512},()=>r()-.5)
 function ruido(u,v,w,h=w){
    let x=u*w,y=v*h
    const a=Math.floor(x),b=Math.floor(y),p=a&(w-1),q=(a+1)&(w-1),l=(b&(h-1))*512,m=((b+1)&(h-1))*512
    x-=a;y-=b;x=x*x*(3-2*x);y=y*y*(3-2*y)
    return (1-y)*((1-x)*caja[l+p]+x*caja[l+q])+y*((1-x)*caja[m+p]+x*caja[m+q])
 }
 return {r,ruido}
}
const clamp=x=>Math.min(1,Math.max(0,x)),paso=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)}
const dec=v=>v-Math.floor(v)
function datos(n,x,y,distancia,media){
 return {n,x,y,distancia,media,color:new Uint8ClampedArray(n*n*4),relieve:new Uint8ClampedArray(n*n*4)}
}
export function barro(n=768){
 const nx=14,ny=8
 const m=datos(n,.209*nx,.337*ny,.085,.782)
 const {r,ruido}=campo(293877)
 const c=m.color,d=m.relieve
 const filas=Array.from({length:nx},()=>r()*.36-.18)
 const tramos=Array.from({length:nx*ny},()=>[r()*.34-.17,r()*.105-.052,r()*.181-.091,r()*.06-.03])
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
    const u=(i+.5)/n,v=(j+.5)/n
    const amplio=ruido(u,v,4)+ruido(u+.553,v,8)*.58+ruido(u,v,32)*.27
    const fino=ruido(u,v,128)+ruido(u,v,256)*.67+(r()-.5)*.49
    const x=u*nx+.057*ruido(u,v,16,8)+.02*ruido(u,v,32,16)+.014*fino
    const col=Math.floor(x),l=(col+nx)%nx,p=dec(x)-.5
    const y=v*ny+filas[l]+.041*ruido(u+.51,v+.17,16,16)+.032*fino+.068*p*p
    const f=Math.floor(y),[lum,tono,ancho,giro]=tramos[((f+ny)%ny)*nx+l]
    const b=dec(y+p*giro),a=p/(.93+.126*(1-b)+ancho)
    // Canal y cobija. Los extremos de cada teja varían en anchura y solape.
    const corona=.5+.5*Math.cos(Math.PI*2*a),canal=Math.pow(Math.abs(a)*1.99,2.4)
    const junta=1-paso(.009,.058,Math.min(b,1-b)),arista=paso(.906,.983,b)
    const costra=paso(.22,.51,-amplio-.18*lum+.179*fino)
    const grano=.48*fino+.33*ruido(u,v,64)+.22*ruido(u,v,32)
    const hundido=clamp(canal)*.175+.14*junta+.218*junta*canal
    const altura=.126+.683*corona+.117*(1-b)+.061*arista-.091*junta+grano*.061+.014*amplio
    const luz=.81+.105*corona+lum+grano*.127+.136*amplio-hundido-.196*costra
    c[k]=255*(luz+tono);c[k+1]=255*(luz-tono*.37+.042*costra)
    c[k+2]=255*(luz-tono*.61+.076*costra+.043*amplio)
    d[k]=255*altura;d[k+1]=255*(.78+.078*grano+.115*costra+.083*junta);d[k+2]=255*(1.-hundido)
    c[k+3]=d[k+3]=255
 }
 return m
}
export function revoco(n=768){
 const m=datos(n,3.54,3.54,.021,.855)
 const c=m.color,d=m.relieve
 const {r,ruido}=campo(873230)
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
   const u=(i+.5)/n,v=(j+.5)/n
   const veta=ruido(u,v,4)+.643*ruido(u+.1,v,8)+.419*ruido(u,v,16)+.269*ruido(u,v,32)
   const escama=.21*ruido(u,v,64)+.12*ruido(u,v,128)+.104*ruido(u+.4,v,256)+.111*(r()-.5)
   const trama=ruido(u+.6,v+.3,64,16)+.5*ruido(u+.6,v+.3,256,32)
   const polvo=ruido(u+.4,v+.4,128)+.9*ruido(u,v,256)+.74*ruido(u,v,512)+.574*(r()-.5)
   const rotura=paso(.287,.466,veta+escama+.038*polvo+.043*trama)
   const vacio=paso(.692,.912,polvo+.333*escama)
   const piedra=paso(.32,.68,.44+ruido(u+.32,v,32,64)+trama*.322+escama*1.1)
   const cal=.90-.156*rotura+.121*veta+.402*escama+.038*trama
   const claro=cal+.074*polvo-.29*vacio+(.087-.198*piedra)*rotura
   const ocre=rotura*.027+trama*.027+veta*.022
   c[k]=255*(claro+ocre);c[k+1]=255*(claro-.08*ocre);c[k+2]=255*(claro-ocre*.8)
   d[k]=255*(.587+.21*escama+.135*veta+.077*polvo-.23*rotura+.116*piedra*rotura-.137*vacio)
   d[k+1]=255*(.864+.071*polvo+.112*rotura-.067*trama);d[k+2]=255*(1.-.071*rotura-.297*vacio)
   c[k+3]=d[k+3]=255
 }
 return m
}
// Altura de hilada en la torre de La Peña según cinco lecturas de juntas.
// La labra, el desgaste, el ancho de las piezas y el color se interpretan.
export function silleria(n=768){
 const nx=4.867,ny=14*.311
 const m=datos(n,nx,ny,.036,.819)
 const c=m.color,d=m.relieve
 const {r,ruido}=campo(918274)
 const dividir=(n,disp)=>{
    const a=Array.from({length:n},()=>1+disp*(r()-.5))
    const s=a.reduce((a,b)=>a+b,0)
    let t=0
    return [0,...a.map(v=>t+=v/s)]
 }
 const filas=dividir(14,.345)
 const hilera=filas.slice(1).map((_,j)=>{
   const n=7+Math.floor(4*r())
   const juntas=dividir(n,1.005)
   return {arranque:r()*.085+.067*(j&1),juntas,tintes:Array.from({length:n},()=>[
     .764+.181*r(),.079*(r()-.5),.44+.131*r(),.022*r(),.0016+r()*.0041,.562+r()*.438])}
 })
 function localizar(u,limites){
   let i=1
   while(i<limites.length-1&&limites[i]<=u)i++
   return i-1
 }
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
   const u=(i+.5)/n,v=(j+.5)/n
   const polvo=ruido(u,v,256)+.617*ruido(u,v,512)+.683*(r()-.5)
   const grano=ruido(u,v,64)+.66*ruido(u+.07,v,128)+polvo*.42
   const veta=ruido(u,v,8)+.705*ruido(u,v,16)+.38*ruido(u,v,32)+.121*grano
   const surco=ruido(u+.008*Math.sin(v*6.28318530718),v,128,16)+.563*ruido(u+.33,v,256,64)
   const nube=ruido(u+.1461,v+.315,4)+.391*ruido(u+.592,v,16)
   const calcita=paso(.236,.575,grano+.617*nube+.518*surco)
   const x=dec(u+.00084*polvo+.00136*grano+.0014*veta+.0029*ruido(u,v,16,32))
   const y=dec(v+.00057*polvo+.00084*grano+.00094*veta+.0026*ruido(u+.37,v,16))
   const f=localizar(y,filas),fila=hilera[f],w=dec(x+fila.arranque)
   const l=localizar(w,fila.juntas)
   const [lum,ocre,altura,rotura,grosor,labrado]=fila.tintes[l]
   const dx=Math.min(w-fila.juntas[l],fila.juntas[l+1]-w)*nx
   const dy=Math.min(y-filas[f],filas[f+1]-y)*ny
   const hueco=Math.min(dx,dy,Math.SQRT1_2*(dx+dy)-.004)
   const borde=1-paso(.008,.061+rotura,hueco)
   const golpe=paso(.127,.427,.39*veta+.72*grano-.37*nube)*borde
   const junta=1-paso(.002,.0084+golpe*.009,hueco+.0024-grosor)
   const poro=paso(.52,.92,polvo+.32*grano-.3*veta)
   const mancha=paso(.35,.68,veta+.26*polvo+.85*nube-.088)
   const detalle=surco*.024*labrado+grano*.085+.093*polvo+.106*veta+.06*nube
   const bajo=clamp(.27*golpe+.143*poro+.319*junta+.056*borde+.13*mancha)
   const claro=(lum+detalle+calcita*.042)*(1.-bajo)+.046*junta
   const amar=ocre+.039*veta+.041*mancha+.026*grano
   c[k]=255*(claro+amar);c[k+1]=255*(claro+.021*calcita-.007*poro);c[k+2]=255*(claro-amar-.064*mancha+.034*borde)
   d[k]=255*clamp(altura+.5*detalle+.035*calcita-.084*poro-.203*golpe-.267*junta-.055*borde)
   d[k+1]=255*clamp(.818+.062*grano+.12*polvo+.124*borde+.088*mancha);d[k+2]=255*clamp(1.-bajo)
   c[k+3]=d[k+3]=255
 }
 return m
}

// El paso de 144 mm y la orientación se estiman con Cruz.json. El despiece y la
// pátina varían dentro de la familia de piezas observadas en Campo de la Virgen.
export function loseta(n=768){
 const nx=3.402,ny=.144*24,m=datos(n,nx,ny,.026,.713)
 const {r,ruido}=campo(589106),c=m.color,d=m.relieve
 const filas=Array.from({length:24},()=>{
    let x=0
    const a=Array.from({length:20},()=>{
       const u=r()
       return [u<.234?.116:u<.526?.144:u<.888?.182:.215,.651+.189*r(),.166*(r()-.47),.61+.28*r(),r()*.005,r()]
    })
    const s=a.reduce((n,v)=>n+v[0],0)
    return [r(),a.map(([w,...p])=>{const v=x;x+=w/s;return [v,x,...p]})]
 })
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
    const u=(i+.5)/n,v=(j+.5)/n
    const puntas=ruido(u,v,256)+.617*ruido(u,v,512)+.58*(r()-.5)
    const veta=ruido(u,v,64)+.691*ruido(u+.07,v,128)+puntas*.74
    const mancha=ruido(u,v,4)+.631*ruido(u,v,8)+.39*ruido(u,v,32)+.279*veta
    const Y=24*dec(v+.0009*puntas+.0008*veta+.00094*ruido(u,v,32,8))
    const [arranque,hilada]=filas[Math.floor(Y)]
    const X=dec(u+arranque+.00151*veta+.00068*puntas+.00114*ruido(u+.42,v,16,128))
    let l=0
    while(l<hilada.length-1&&X>=hilada[l][1])l++
    const [a,b,lum,arcilla,h,junta,sal]=hilada[l]
    const x=nx*Math.min(X-a,b-X),y=.144*Math.min(dec(Y),1-dec(Y))
    const radio=.013+junta
    const e=Math.min(x,y,radio-Math.hypot(Math.max(0,radio-x),Math.max(0,radio-y)))
    const rotura=paso(.274,.539,.294*veta+.53*ruido(u+.15,v,64)+.39*mancha)
    const canto=paso(.002,.011+junta+.012*rotura,e)
    const hueco=1-paso(.001,.005+junta*.38,e)
    const grano=puntas*.048+.089*veta+.022*mancha
    const miga=paso(.533,.792,.68*puntas+.54*ruido(u,v+.52,512))
    const L=lum+.046*mancha+grano+.117*miga-.35*hueco-.055*(1-canto)
    const o=arcilla*(1-.5*hueco)+sal*.026
    c[k]=255*(L+o);c[k+1]=255*(L-.184*o);c[k+2]=255*(L-.53*o-.024)
    d[k]=255*(.128+(h-.24)*canto+.113*grano+.021*veta-.065*hueco)
    d[k+1]=255*(.772+.154*sal+.067*veta-.051*hueco);d[k+2]=255*(.97-.464*hueco+.028*puntas)
    c[k+3]=d[k+3]=255
 }
 return m
}
// Piezas irregulares asentadas sobre mortero en el patio inferior de la cabecera.
// La forma de cada canto es interpretada. Ancho de cama y color sin verificación de campo.
export function empedrado(n=768){
 const nx=13,ny=14,m=datos(n,3.54,3.095,.043,.764)
 const {r,ruido}=campo(940919),c=m.color,d=m.relieve
 const piedras=Array.from({length:ny},()=>Array.from({length:nx},()=>[
     .142+r()*.735,.16+r()*.696,.558+.295*r(),.109*(r()-.235),.013+.033*r(),.476+.255*r()]))
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
    const u=(i+.5)/n,v=(j+.5)/n
    const grano=ruido(u,v,256)+.67*ruido(u,v,512)+.68*(r()-.5)
    const peca=.548*ruido(u+.197,v,128)+ruido(u,v,64)+.261*grano
    const nube=ruido(u,v,8)+.617*ruido(u,v,16)+.54*ruido(u,v,32)+.134*peca
    const U=(u+.005*nube+.00258*peca+.0011*grano)*nx,V=(v+.0049*ruido(u,v,32)+.00255*peca+.00146*grano)*ny
    const Y=Math.floor(V),X=Math.floor(U)
    let e=20,h=20,q
    for(let y=Y-1;y<=Y+1;y++)for(let x=X-1;x<=X+1;x++){
       const p=piedras[(y+ny)%ny][(x+nx)%nx]
       const a=x+p[0]-U,b=(y+p[1]-V)*.93
       const dd=.92*(a*a+b*b)+Math.abs(a*b)*.161
       if(dd<e){h=e;e=dd;q=p}
       else h=Math.min(dd,h)
    }
    const surco=Math.sqrt(h)-Math.sqrt(e)
    const cara=paso(.037+q[4],.099+q[4],surco),alto=paso(.033,.154+q[4],surco)
    const veta=.136*peca+.121*grano+.084*nube
    const L=(.869+.067*peca)*(1-cara)+(q[2]+veta)*cara+.051*nube-.122*paso(.591,.891,e)
    const t=q[3]*cara+.014
    c[k]=255*(L+t);c[k+1]=255*(L-t*.133);c[k+2]=255*(L-.364*t-.013)
    d[k]=255*(.235+(q[5]-.235)*alto+.042*peca+.034*grano+.058*nube)
    d[k+1]=255*(.935-.141*cara+.068*nube);d[k+2]=255*(.825+.169*alto)
    c[k+3]=d[k+3]=255
 }
 return m
}

// Pavimento claro y parterres de la plaza del Castrón. La escala de los
// defectos es aproximada. No se asignan baldosas ni marcas viales ausentes.
export function rodadura(n=768){
 const m=datos(n,4.35,4.35,.016,.745)
 const c=m.color,d=m.relieve
 const {r,ruido}=campo(412972)
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
    const u=(i+.5)/n,v=(j+.5)/n
    const base=ruido(u,v,4)+.643*ruido(u+.1,v,8)+.419*ruido(u,v,16)+.269*ruido(u,v,32)
    const polvo=ruido(u+.4,v+.4,128)+.82*ruido(u,v,256)+.69*ruido(u,v,512)+.574*(r()-.5)
    const huella=ruido(u,v,8,64)+ruido(u,v,16,128)*.32
    const golpe=paso(.55,.834,polvo-.29*base)
    const picado=paso(.73,1.08,-polvo+.11*base)
    const junta=paso(.011,.096,Math.abs(ruido(u+.19,v+.83,8)+.242*ruido(u,v,32)+.039*polvo))
    const fisura=(1-junta)**2*paso(.146,.522,-base)
    const grano=.117*base+.224*polvo+.091*huella-.068*golpe-.267*picado-.284*fisura
    const pátina=paso(.24,.56,-base+huella*.152)
    const L=.767+grano-.094*pátina
    c[k]=255*(L+.018*pátina);c[k+1]=255*L;c[k+2]=255*(L-.051*pátina)
    d[k]=255*(.496+.176*base+.146*polvo+.029*huella-.164*picado-.253*fisura)
    d[k+1]=255*(.853+.095*pátina+.079*polvo);d[k+2]=255*(1.-.172*picado-.211*fisura)
    c[k+3]=d[k+3]=255
 }
 return m
}
export function pradera(n=768){
 const m=datos(n,3.713,3.713,.038,.546)
 const c=m.color,d=m.relieve
 const {r,ruido}=campo(225441)
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
    const u=(i+.5)/n,v=(j+.5)/n
    const fondo=ruido(u,v,4)+.657*ruido(u,v,8)+.573*ruido(u,v,16)+.498*ruido(u,v,32)+.384*ruido(u,v,64)
    const fibra=ruido(u+.12,v+.53,256)+.522*ruido(u,v,512)+.619*(r()-.5)
    const brotes=ruido(u,v,128)+.537*ruido(u+.63,v+.21,16)
    const mojado=paso(.283,.613,-fondo-.07*brotes)
    const calva=paso(.163,.823,fondo-.233*brotes+.243*fibra)
    const L=.474+fondo*.18+fibra*.317+.183*brotes-.175*mojado
    c[k]=255*(L+.27*calva-.064*mojado);c[k+1]=255*(L+.061-.032*calva);c[k+2]=255*(L+.32*calva)
    d[k]=255*(.363+.17*brotes+.153*fibra-.145*calva)
    d[k+1]=255*(.931-.132*mojado+.033*brotes);d[k+2]=255*(.842+.09*fibra+.089*calva)
    c[k+3]=d[k+3]=255
 }
 // Tallos entrecruzados, con continuidad periódica en los cuatro bordes.
 for(let i=0;i<30297;i++){
    const u=r(),v=r(),f=ruido(u,v,8)+.5*ruido(u,v,32)
    const a=ruido(u+.16,v,16)*4+r()*3.7,l=(4+10*r())*n/768
    const x=Math.cos(a),y=Math.sin(a),o=Math.ceil(l)
    const seco=paso(.128,.59,f+.68*(r()-.5)),tono=.317+.496*r()
    if(f>.421&&r()<.682)continue
    for(let j=0;j<=o;j++){
      const m=j/o,curva=m*m*l*.157
      const k=4*(((Math.floor(v*n+l*y*m+curva*x)+n)%n)*n+(Math.floor(u*n+l*x*m-curva*y)+n)%n)
      const w=tono*(.712+.376*m),p=1.-.393*m
      c[k]=c[k]*(1-p)+255*p*(w+.258*seco)
      c[k+1]=c[k+1]*(1-p)+255*p*(w+.095-.081*seco)
      c[k+2]=c[k+2]*(1-p)+255*p*(w-.094+.234*seco)
      d[k]=d[k]*.414+.586*255*(.477+.214*m)
      d[k+2]=223+24*m
    }
 }
 return m
}

// Interpretación periódica del color, las oquedades y la fragmentación de
// la caliza. Se conserva la superficie topográfica. No simula bloques medidos.
export function escarpe(n=768){
 const {r,ruido}=campo(46612779)
 const m=datos(n,5.75,4.52,.184,.491),c=m.color,h=m.relieve
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
   const u=(i+.5)/n,v=(j+.5)/n
   const veta=ruido(u+.66,v,4,8),pardo=ruido(u,v+.115,4)
   const grano=ruido(u,v,128)+.69*ruido(u,v,256)+.57*(r()-.5)
   const detalle=ruido(u,v,32,64)+.53*ruido(u,v,64,128)+.42*grano
   const fuerza=ruido(u+.55,v+.29,8)+.82*ruido(u,v+.45,16)+.74*ruido(u,v+.31,32)+.41*detalle
   const vr=ruido(u+.2,v,16,16)+.76*ruido(u,v,32)+.45*detalle
   const x=u+ruido(u,v,4)*.034+.016*ruido(u,v,16)+.009*vr+.004*grano
   const y=v+.043*ruido(u+.14,v+.17,4,2)+.016*ruido(u,v,8)+.009*ruido(u,v,16,32)+.0065*detalle+.002*grano
   const t=ruido(x,y+.172,4,16)
   const plano=ruido(x+.81,y,16,32)
   // Dos familias de juntas parcialmente disgregadas, sin una retícula regular.
   const a=ruido(x-y+.741,y,16,4)+.48*ruido(x-y,y,8,2)+.1*detalle
   const b=ruido(x,y+u,4,16)+.48*ruido(x+.21,y+.27,4,8)+.071*detalle
   const fisura=(1-paso(.008,.066,Math.abs(a)))*paso(-.18,.27,t+fuerza*.34)
   const rotura=(1-paso(.009,.051,Math.abs(b)))*paso(-.13,.37,plano+.39*vr)
   const union=ruido(x,y,2,8)+.44*ruido(x,y+.061,4,16)
   const junta=(1-paso(.012,.065,Math.abs(union+.045*detalle)))*paso(-.33,.16,t+.27*fuerza)
   const tramo=.114*paso(-.043,.05,a)+.076*paso(-.013,.028,b)+.162*paso(-.031,.057,union)
   const costra=paso(.098,.47,-pardo+.31*veta+.17*vr+.13*grano)
   const mancha=paso(.131,.47,ruido(u+.066,v,16,2)+.37*veta+.24*vr+.18*grano+.16*fuerza)
   const ocre=paso(.048,.48,pardo+.42*veta+.26*detalle)
   const erosion=.31*fisura+.33*rotura+.51*junta+.27*paso(.37,.69,-fuerza-.38*plano-.25*grano)
   const relieve=.334+tramo+.157*plano+.103*fuerza+.085*detalle+.047*grano-.393*erosion
   const claro=(.441+tramo*.51+.127*detalle+.102*grano+.148*fuerza+.011*plano)
   const luz=Math.max(0,claro*(1.-erosion)*(.99-.29*costra-.28*mancha))
   c[k]=255*luz*(1.105+.185*ocre-.097*mancha)
   c[k+1]=255*luz*(.958+.02*costra-.056*ocre)
   c[k+2]=255*luz*(.781-.25*ocre+.114*costra+.046*mancha)
   h[k]=255*relieve;h[k+1]=255*(.851+.133*grano-.048*tramo)
   h[k+2]=255*(1.-erosion)
   c[k+3]=h[k+3]=255
 }
 return m
}
// Árido menudo visto en las dos bandas de paso de Alfonso VI. El mortero
// rodea las inclusiones claras, pizarrosas y ocres. Ciclo de 1.28 m.
export function arido(n=768){
 const {r,ruido}=campo(40227836)
 const m=datos(n,1.28,1.28,.0048,.527)
 const c=m.color,h=m.relieve
 const filas=80,mask=filas*filas
 const centros=new Float32Array(mask*5)
 for(let i=0;i<centros.length;i+=5){
   centros[i]=.05+r()*.9;centros[i+1]=.05+r()*.9
   centros[i+2]=.142+r()**1.5*.37
   centros[i+3]=r();centros[i+4]=r()
 }
 for(let y=0,k=0;y<n;y++)for(let x=0;x<n;x++,k+=4){
   const u=x/n,v=y/n
   const polvo=ruido(u,v,8)+.53*ruido(u,v,32)+.44*ruido(u,v,64)+.24*ruido(u,v,128)
   const grano=.37*ruido(u,v,256)+.56*ruido(u,v,512)+.58*(r()-.5)
   const t=filas*u+.09*ruido(u,v,128)+.154*grano,s=filas*v+.132*ruido(u,v,256)+.153*grano
   let d=10,l=0
   const X=Math.floor(t),Y=Math.floor(s)
   for(let j=Y-1;j<=Y+1;j++)for(let i=X-1;i<=X+1;i++){
      const k0=5*(((j+filas)%filas)*filas+(i+filas)%filas)
      const dx=t-i-centros[k0],dy=s-j-centros[k0+1]
      const e=centros[k0+4],r0=centros[k0+2]
      const f=((dx+dy*(e-.5))**2+(dy*(.91+.585*e))**2)/(r0*r0)
      if(f<d){d=f;l=k0}
   }
   const piedra=1-paso(.36,1.18,d),A=centros[l+3]
   const junta=paso(.72,1.04,d)*(1-paso(1.04,1.78,d))
   const gr=(A>.65?.345:A>.31?-.15:-.307)+centros[l+4]*.155
   const tono=(.532+.16*polvo+.19*grano+piedra*gr-.076*junta)
   const ocre=paso(.19,.81,ruido(u,v,4)+.48*polvo)+piedra*(A<.5?.7:.16)
   c[k]=255*tono*(1.025+.075*ocre);c[k+1]=255*tono;c[k+2]=255*tono*(.978-.149*ocre)
   h[k]=255*(.4+.22*piedra-.127*junta+.131*grano+.058*polvo)
   h[k+1]=255*(.925-.132*piedra+.116*grano);h[k+2]=255*(1.-.24*junta)
   c[k+3]=h[k+3]=255
 }
 return m
}

// Cal sobre murete bajo. El eje V sigue la franja entre suelo y albardilla.
// Se conserva una banda de margen en la parte enterrada para que los mips
// no mezclen el encuentro inferior con el superior.
export function pretil(n=768){
 const m=datos(n,5.51,1.56,.017,.766)
 const c=m.color,d=m.relieve
 const {r,ruido}=campo(4022707)
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
    const u=(i+.5)/n,v=(j+.5)/n,z=(1-v)*1.56-.30
    const gr=.34*ruido(u,v,256,128)+.25*ruido(u,v,512,256)+.27*(r()-.5)
    const mancha=ruido(u,v,8,2)+.55*ruido(u,v,16,4)+.46*ruido(u+.32,v,32,8)+.24*ruido(u+.53,v,128,32)+gr
    const corte=ruido(u,v,128,32)+.41*ruido(u+.72,v,256,64)+gr+.316*mancha
    const mota=ruido(u,v,256,128)+ruido(u,v,512,128)+gr
    const escurre=ruido(u+.001*mancha+.003*corte,v,128,4)+.523*ruido(u,v,256,8)+.33*ruido(u,v,512,16)
    const charco=paso(.107,.355,.195-z+.19*mancha+.04*corte)
    const baja=1-paso(-.035,.243,z-.107*mancha-.077*corte)
    const sube=paso(.793,1.042,z+.066*mancha+.199*escurre+.013*mota)
    const hilo=paso(.079,.321,escurre+.238*gr)*paso(.442,1.003,z+mancha*.209)
    const descama=paso(.536,.62,mancha+.304*corte+.08*gr+.096*mota+.314*baja)
    const poro=paso(.612,.808,mota+.148*mancha+.16*corte)
    const sombra=.243*baja+.306*charco+.261*sube+.098*hilo+.127*descama+.297*poro
    const cal=Math.max(0,.881+.128*mancha+.048*corte+.245*gr-sombra)
    const verdin=paso(.14,.66,baja+mancha*.48+charco+.41*sube)
    c[k]=255*cal*(1.-.065*verdin-.031*sube)
    c[k+1]=255*cal*(1.-.006*verdin-.021*sube)
    c[k+2]=255*cal*(1.-.074*verdin+.193*descama+.109*sube)
    d[k]=255*(.572-.41*descama-.22*poro+.079*mancha+.136*gr+.133*corte)
    d[k+1]=255*(.914+.154*gr-.132*charco-.148*poro)
    d[k+2]=255*(.994-.146*charco-.333*poro-.138*descama)
    c[k+3]=d[k+3]=255
 }
 return m
}

// Calzada de Alfonso VI. El grano cambia con el betún, los áridos claros
// y los parches de rodadura, sin introducir marcas de carril ficticias.
export function asfalto(n=768){
 const {r,ruido}=campo(40227579),m=datos(n,3.54,3.54,.0084,.646)
 const c=m.color,d=m.relieve
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
    const u=i/n,v=j/n
    const fondo=ruido(u,v,4)+.47*ruido(u,v,8)+.22*ruido(u,v,32)
    const surco=ruido(u+.135,v,4,128)+.24*ruido(u,v,8,256)
    const fino=ruido(u,v,512)+.41*ruido(u,v,256)+.795*(r()-.5)
    const grava=ruido(u+.33,v,128)+.34*ruido(u,v,64)+.55*fino
    const brillo=paso(.45,.817,grava)-paso(.58,.858,-grava)
    const t=ruido(u+.02,v,8)+.156*ruido(u,v,32)+.054*grava
    const grieta=(1-paso(.002,.035,Math.abs(t)))*paso(.05,.42,fondo)
    const tono=.645+.083*fondo+.068*surco+.233*fino+.143*grava+.136*brillo-.219*grieta
    c[k]=255*tono*(1+.029*grava);c[k+1]=255*tono;c[k+2]=255*tono*(.981-.087*grava)
    d[k]=255*(.489+.202*fino+.17*grava-.28*grieta+.083*brillo)
    d[k+1]=255*(.85+.149*fino-.116*surco-.114*brillo)
    d[k+2]=255*(1.-.234*grieta+.071*grava);c[k+3]=d[k+3]=255
 }
 return m
}
// Peto de los patios excavados. La V se mide desde el canto superior
// y deja margen a ambos lados para que la costura no caiga en la vista.
export function peto(n=768){
 const {r,ruido}=campo(40227581),m=datos(n,3.73,3.73,.024,.543)
 const c=m.color,d=m.relieve
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
    const u=(i+.5)/n,v=(j+.5)/n
    const ancho=ruido(u+.26,v,4)+.44*ruido(u,v,8)+.41*ruido(u,v,16)
    const medio=ruido(u,v,32)+.55*ruido(u,v,64)+.317*ruido(u,v,256)
    const gota=ruido(u,v,64,16)+.28*ruido(u,v,128,64)
    const fino=ruido(u,v,128)+.63*ruido(u,v,256)+.73*ruido(u,v,512)+.96*(r()-.5)
    const z=3.73*v-.276+.036*gota
    const lavado=1-paso(.041,.125,z)
    const huella=1-paso(.102,.271,z)
    const liquen=paso(.105,.514,.64*ancho+.51*medio+.281*gota+.159*fino+.217*huella-.143*lavado)
    const blanco=paso(.24,.681,.553*medio-.381*ancho+.564*fino-.093*gota+.247*lavado)
    const poro=paso(.367,.898,-fino-.19*medio)
    const viejo=paso(.347,.68,ancho+.45*medio+.127*fino)
    const l=.603+.125*ancho+.263*medio+.22*fino-.358*liquen+.314*blanco-.18*poro-.238*viejo-.23*huella+.235*lavado
    c[k]=255*l*(1.015-.066*liquen);c[k+1]=255*l;c[k+2]=255*l*(.931-.21*liquen+.039*blanco)
    d[k]=255*(.472+.153*medio+.146*fino-.101*liquen-.158*poro-.164*viejo)
    d[k+1]=255*(.913-.031*liquen+.13*fino);d[k+2]=255*(1.-.241*poro-.129*viejo)
    c[k+3]=d[k+3]=255
 }
 return m
}

// El zócalo de la nave tiene una banda de enlucido perdido y lavado
// bajo la teja. La coordenada vertical se registra en la propia fachada.
export function enlucido(n=768){
 const {r,ruido}=campo(40227787),m=datos(n,5.84,5.84,.029,.738)
 const c=m.color,d=m.relieve
 for(let j=0,k=0;j<n;j++)for(let i=0;i<n;i++,k+=4){
    const u=(i+.5)/n,v=(j+.5)/n
    const base=ruido(u,v,4)+.48*ruido(u,v,8)+.39*ruido(u,v,16)
    const polvo=ruido(u,v,64)+ruido(u,v,128)*.72+.41*ruido(u,v,256)+.274*ruido(u,v,512)
    const grano=(r()-.5)+.46*ruido(u+.49,v,256)
    const colada=ruido(u,v,64,8)+.49*ruido(u,v,128,16)+.41*ruido(u,v,256,32)
    const zona=ruido(u,v,16,8)+.367*ruido(u,v,32,8)
    const y=1-v
    const alto=paso(.814,.917,y+.079*zona+.021*colada+.014*polvo)
    const pie=1-paso(.131,.283,y+.092*base+.087*zona+.067*polvo+.045*colada)
    const sombra=paso(.221,.664,colada+.27*polvo-.29*base)*paso(.49,.812,y+.178*zona)
    const humedo=paso(.037,.439,-zona+.36*colada-.37*polvo)*(.136+.864*Math.max(alto,pie))
    const desconchado=paso(.25,.36,.723*base+.36*zona+.277*polvo-.13*grano+.351*pie+.263*alto)
    const grieta=paso(.201,.58,ruido(u+.173,v,8,2)+.27*polvo+.62*pie)*(1-paso(.002,.039,Math.abs(ruido(u,v,8,4)+.086*polvo+.143*zona)))
    const l=.882+.137*base+.153*polvo+.088*grano-.189*humedo-.256*pie-.184*alto-.32*sombra-.142*desconchado-.298*grieta
    const g=clamp(desconchado+.758*pie+.876*humedo)
    c[k]=255*l*(1.027-.17*g);c[k+1]=255*l*(1.013-.054*g);c[k+2]=255*l*(1.007+.163*g)
    d[k]=255*(.52+.134*polvo+.12*grano-.29*desconchado-.29*grieta)
    d[k+1]=255*(.88+.113*polvo-.064*humedo);d[k+2]=255*(1.-.274*desconchado-.175*grieta)
    c[k+3]=d[k+3]=255
 }
 return m
}
