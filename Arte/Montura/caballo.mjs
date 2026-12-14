/**
 * Castaña · modelo de estudio original para El peso del agua.
 * Las secciones siguen la cruz, el lomo y la grupa. Sin geometría de mula.
 */
import {T,V,Q,X,Y,Z,tau,ang,mezclar,suave,vector,color,Esqueleto,Taller,pesos,
 PELO,CRIN,PAÑO,CUERO,BRONCE,OJO,superficie} from './taller.mjs'

import acabado from './Tono.json' with {type:'json'}

const castano=0x9e5736,cobre=0xae6039,tostado=0x713921,negro=0x271e1d,mechon=0x40302a,
 hocico=0x483334,lista=0xe6d7b6,ceniza=0x6a4940,claro=0xd6c6a9
const cuero=0x512d22,caoba=0x6f3a24,cueroClaro=0xa2693c,laton=0xd6a653,oro=0xf5cd83,
 hierro=0x595351,blanco=0xf4deac,manta=0x85352c,vivo=0xc99a50,banda=0x294a51
const bandas=[-1,1]
const expo=(v,s=1)=>Math.exp(-((v/s)**2))
const piel=(t,c=castano)=>color(c).clone().lerp(color(tostado),t)
export const FILETE=[.116,1.277,-1.295]
export const POSADERO=[0,1.5308,.046]
export const ESTRIBO=[.409,.839,-.111]
export const RIENDA=[.209,1.463,-.235]
export const POMO=[.16,1.499,-.222]
export const BORREN=[.161,1.475,.301]
const lateral=(p,s)=>V(s*p[0],p[1],p[2])
// z, altura del vientre y del dorso, semianchura.
const barril=[
 [-.748,.922,1.099,.028],[-.724,.868,1.168,.097],[-.689,.801,1.245,.164],
 [-.627,.747,1.313,.214],[-.55,.694,1.38,.242],[-.478,.663,1.428,.255],
 [-.408,.642,1.448,.254],[-.326,.62,1.441,.263],[-.227,.611,1.403,.281],
 [-.147,.607,1.382,.293],[-.048,.618,1.367,.302],[.06,.637,1.356,.295],
 [.165,.666,1.36,.277],[.249,.707,1.375,.268],[.326,.759,1.395,.282],
 [.41,.803,1.411,.295],[.487,.831,1.421,.3],[.576,.848,1.413,.297],
 [.659,.852,1.388,.27],[.721,.875,1.339,.234],[.778,.928,1.297,.17],
 [.818,.993,1.25,.102],[.84,1.041,1.181,.037]
]
function seccion(t){
 const j=barril.findIndex(p=>p[0]>=t)
 if(j<=0)return barril[j<0?barril.length-1:0].slice(1)
 const a=barril[j-1],b=barril[j]
 return [1,2,3].map(i=>mezclar(a[i],b[i],(t-a[0])/(b[0]-a[0])))
}
function contorno(z,a,radio=0){
 const [abajo,arriba,r]=seccion(z),y=.5*(arriba+abajo)
 return V((r+radio)*Math.sin(a),y+(.5*(arriba-abajo)+radio)*Math.cos(a),z)
}
function molde(b,rig){
 const cuerpo=rig.crear('Tronco',rig.raiz,V(0,1.035,0))
 const cuello=rig.crear('Cuello',cuerpo,V(0,1.253,-.470))
 const cabeza=rig.crear('Cabeza',cuello,V(0,1.708,-.939))
 b.grupo('Pecho · costillas · grupa',PELO)
 b.filas(barril.map(([z,a,h,r])=>[0,(h+a)*.5,z,r,(h-a)*.5]),32,castano,cuerpo,{editar(d){
  const {v:p,u,s}=d,espina=expo(p.x,.048)*suave(s,.25,1)
  const grupa=expo(p.z-.47,.21),flanco=expo(p.z-.265,.116),hombro=expo(p.z+.51,.16)
  p.y+=espina*(.014*hombro-.015*grupa)
  p.x*=1+.056*hombro*s-.055*flanco*expo(s,.49)+.038*grupa*expo(s,.63)
  const sombra=.88+.16*s-.40*expo(p.z,.33)*suave(s,-.42,.65)
  const luz=.055*Math.sin(37*p.y+5*p.z)*Math.cos(36*p.z-p.x*21)*Math.sin(17*p.x)
  d.l=sombra+.067*grupa-.19*flanco*expo(s,.37)+luz
  d.c=piel(.31*flanco+.21*expo(p.z+.672,.074),cobre)
 }},'z')
 // Línea de garganta oblicua y nuca arqueada. Un tercio del cuello es móvil.
 const perfiles=[
  [1.01,-.493,.152,.174],[1.113,-.513,.175,.196],[1.215,-.554,.181,.22],
  [1.313,-.598,.175,.233],[1.384,-.625,.161,.223],[1.447,-.661,.153,.213],
  [1.514,-.694,.145,.203],[1.584,-.724,.132,.194],[1.651,-.765,.114,.187],
  [1.715,-.811,.098,.175],[1.767,-.851,.087,.151],[1.805,-.897,.075,.119],
  [1.811,-.923,.063,.071]
 ]
 b.grupo('Tabla del cuello',PELO)
 b.filas(perfiles.map(([y,z,rx,rz])=>[0,y,z,rx,rz,pesos(cuerpo,cuello,suave(y,1.098,1.477))]),28,castano,cuello,{editar(d){
  const {v,u,s}=d
  const nervio=expo(v.z-.43+v.y*.76,.043)
  v.x*=1+.038*nervio+.034*expo(v.y-1.489,.117)*s
  d.l=.94-.16*s-.17*expo(v.y-1.18,.06)-.13*expo(v.z+1.02,.16)+.07*nervio
  d.c=piel(.16+.27*suave(v.y,1.59,1.79),cobre)
 }})
 return {cuerpo,cuello,cabeza}
}
function testera(b,rig,cuello,cabeza){
 // Centro de las secciones de la mandíbula inferior a la nuca.
 const filas=[
  [1.201,-1.326,.047,.051],[1.211,-1.319,.072,.077],[1.227,-1.309,.083,.086],
  [1.248,-1.315,.096,.088],[1.270,-1.291,.095,.102],[1.300,-1.269,.091,.112],
  [1.334,-1.246,.087,.106],[1.375,-1.228,.079,.102],[1.424,-1.19,.075,.105],
  [1.468,-1.152,.073,.115],[1.508,-1.121,.081,.132],[1.548,-1.076,.103,.155],
  [1.587,-1.041,.115,.162],[1.626,-1.007,.126,.168],[1.666,-.997,.119,.162],
  [1.714,-.972,.108,.154],[1.752,-.943,.094,.125],[1.787,-.913,.091,.112],
  [1.815,-.907,.072,.078],[1.829,-.917,.044,.049],[1.832,-.915,.019,.02]
 ]
 b.grupo('Frente · mandíbula · ollares',PELO)
 b.filas(filas.map(([y,z,a,c])=>[0,y,z,a,c,cabeza,
   color(hocico).clone().lerp(color(castano),suave(y,1.257,1.421))]),24,castano,cabeza,{editar(d){
   const {v:p,s,u}=d
   p.x*=1-.09*expo(p.y-1.476,.046)*s
   d.l=.96+.14*s-.21*expo(p.y-1.400,.03)-.23*expo(p.y-1.645,.03)*expo(s-.57,.31)
   if(p.y<1.225)d.l*=.77
 }})
 // Lista irregular ajustada a la frente. Dos carrilleras y un lucero estrecho.
 const anchos=[0,0,0,0,.005,.01,.015,.011,.014,.013,.012,.014,.018,.028,.034,.023,.009,.005]
 b.grupo('Lista de la frente',PELO)
 for(let i=4;i<anchos.length;i++){
  const [y,z,a,f]=filas[i],prev=b.pos.length/3
  for(const s of [-1,0,1]){
   const x=s*anchos[i]+.004*Math.sin(1.7*i)
   b.punto([x,y,z-f*Math.sqrt(1-(x/a)**2)-.0025],lista,cabeza,s===0?1:.87)
  }
  if(i>4)b.coser(prev-3,prev,3,true,false)
 }
 const orejas=[]
 for(const s of bandas){
  const q=ang(.004,s*.48,0)
  b.grupo('Carrillo '+s,PELO)
  b.bola([s*.079,1.544,-.995],[.054,.116,.127],castano,cabeza,ang(.71,0,0),14,9,.77)
  b.bola([s*.071,1.303,-1.324],[.035,.039,.043],ceniza,cabeza,ang(.23,s*.69,0),10,7,.83)
  b.bola([s*.088,1.302,-1.341],[.024,.029,.012],0x281b1a,cabeza,ang(-.07,-s*.79,0),12,8)
  b.cordon([[s*.075,1.324,-1.354],[s*.089,1.332,-1.344],[s*.104,1.319,-1.327],
    [s*.104,1.299,-1.315]],.005,0x76504a,cabeza)
  b.cordon([[0,1.237,-1.403],[s*.038,1.24,-1.396],[s*.075,1.246,-1.375],
    [s*.097,1.253,-1.327],[s*.097,1.269,-1.29]],.0036,0x2a1818,cabeza,5,{eje:Y})
  // Arco supraciliar y ojo almendrado con un mínimo reflejo.
  b.grupo('Mirada '+s,OJO)
  b.bola([s*.095,1.643,-1.101],[.024,.023,.04],0x663428,cabeza,q,12,8)
  b.bola([s*.109,1.645,-1.109],[.016,.016,.028],0x1e1614,cabeza,q,12,8)
  b.bola([s*.121,1.65,-1.117],[.004,.003,.006],0xe8cda5,cabeza,q,7,5)
  b.grupo('Párpado '+s,PELO)
  b.cordon([[s*.082,1.64,-1.146],[s*.099,1.666,-1.122],[s*.114,1.665,-1.103],
    [s*.122,1.658,-1.077]],t=>.006+.008*Math.sin(Math.PI*t),0x6c3826,cabeza)
  b.cordon([[s*.083,1.637,-1.14],[s*.108,1.626,-1.113],[s*.121,1.635,-1.083]],.005,0x311f18,cabeza)
  const aur=rig.crear('Oreja_'+(s<0?'I':'D'),cabeza,[s*.066,1.789,-.913])
  orejas.push(aur)
  b.grupo('Oreja '+s,PELO)
  const sec=[[0,0,.025,.038],[.031,.003,.034,.043],[.069,-.01,.036,.039],
     [.104,-.03,.026,.031],[.131,-.057,.012,.014],[.142,-.071,.003,.004]]
  b.filas(sec.map(([h,z,r,w])=>[s*(.066+h*.175),1.79+h,-.916+z,r,w,aur,h>.1?negro:castano]),13,castano,aur,
    {editar(d){if(d.s>.32){d.c=0x5c3329;d.l=.83}}})
  b.bola([s*.082,1.862,-.956],[.021,.052,.009],0xc28b6b,aur,ang(-.35,0,-s*.14),10,6,.83)
 }
 b.grupo('Copete de la frente',CRIN)
 for(let i=0;i<11;i++){
  const x=(i-5)*.011,k=i%5
  const p=[[x,1.808,-.912],[x+.014,1.827,-.978],[x+.022,1.784,-1.028],
   [x+.015,1.742,-1.087],[x*.74-.022,1.708-k*.009,-1.134-k*.006]]
  b.cordon(p,t=>.014*(1-.91*t*t),i%4?negro:mechon,cabeza,6)
 }
 return orejas
}
function crines(b,rig,cuerpo,cuello,cabeza){
 const cresta=[
  [-.322,1.446],[-.401,1.474],[-.454,1.517],[-.505,1.595],
  [-.578,1.686],[-.656,1.768],[-.718,1.806],[-.805,1.837],[-.89,1.835]
 ]
 const pelo=t=>pesos(cuerpo,cuello,suave(t,0,.38))
 b.grupo('Crin caída sobre la tabla',CRIN)
 b.cordon(cresta.map(([z,y])=>[0,y-.022,z]),t=>[.036+.023*t,.035],negro,pelo,10)
 for(let i=0;i<36;i++){
  const t=(i+.33)/36,n=t*(cresta.length-1),k=Math.floor(n),f=n-k
  const [z,y]=cresta[k].map((x,j)=>mezclar(x,cresta[k+1][j],f))
  const s=i%11===1||i%11===2||i%11===6?1:-1
  const largo=(.13+.095*Math.sin(t*2.7)+.026*Math.sin(i*2.4))*(s<0?1:.70)
  const ancho=(.058+.082*Math.sin(t*2.4))*(s<0?1:.75)
  const a=[[-.008*s,y-.02,z],[s*.038,y+.007,z+.017],[s*ancho*.67,y-.023,z+.023],
     [s*ancho,y-.096,z+.055],[s*ancho*(s<0?1.12:.9),y-largo*.86,z+.085],
     [s*ancho*(s<0?1.08:.74),y-largo,z+.091+.023*Math.sin(i)]]
  b.cordon(a,r=>[.018*(1-r*r*.96),.024*(1-r*r*.956)],i%7===0?0x53372a:i%3===0?mechon:negro,pelo(t),6,{eje:Z})
 }
 const puntos=[[0,1.325,.748],[.006,1.276,.862],[.012,1.153,.922],[.009,.95,.956],
   [.011,.735,.963],[0,.526,.955],[-.011,.362,.945],[-.024,.259,.917]]
 const cola=[]
 for(const j of [0,2,4,6])cola.push(rig.crear('Cola_'+cola.length,cola.at(-1)??cuerpo,puntos[j]))
 const hueso=i=>i>=6?cola[3]:pesos(cola[Math.floor(i/2)],cola[Math.floor(i/2)+1],i%2*.47)
 b.grupo('Cola de tres largos',CRIN)
 b.cordon(puntos,(t,i)=>[.034,.051,.056,.067,.067,.057,.044,.022][i],negro,(t,i)=>hueso(i),11)
 for(let j=0;j<17;j++){
  const a=tau*j/17,u=Math.cos(a),v=Math.sin(a)
  const filas=puntos.map(([x,y,z],i)=>{
    const l=.037+.032*Math.sin(i*.48)
    return [x+u*l+.018*Math.sin(i*1.2+j*.4),y+(i===7?.052*Math.sin(2.53*j):0),z+v*l+.008*Math.sin(j+i)]
  })
  b.cordon(filas,t=>.019*(1-.94*t**5),j%3===0?mechon:j%2?negro:0x372521,(t,i)=>hueso(i),6)
 }
 return cola
}
function extremidad(b,rig,cuerpo,s,mano){
 const codigo=(mano?'Mano_':'Pie_')+(s<0?'I':'D')
 const calcetin=mano?s<0:s>0
 const puntos=(mano?[
  [.157,1.053,-.574],[.163,.814,-.343],[.164,.498,-.518],
  [.166,.16,-.491],[.166,0,-.542]
 ]:[
  [.157,1.19,.504],[.169,.804,.277],[.173,.505,.61],
  [.174,.161,.56],[.174,0,.517]
 ]).map(([x,y,z])=>V(x*s,y,z))
 const huesos=[]
 for(const [i,t] of ['Brazo','Antebrazo','Cana','Cuartilla','Casco'].entries()){
  const nombre=mano?t:['Muslo','Pierna','Cana','Cuartilla','Casco'][i]
  huesos.push(rig.crear(codigo+'_'+nombre,huesos.at(-1)??cuerpo,puntos[i]))
 }
 const [brazo,radio,cana,cuartilla,casco]=huesos
 const direcciones=puntos.slice(1).map((u,i)=>u.clone().sub(puntos[i]))
 const largos=direcciones.map(p=>p.length())
 b.grupo(codigo+' · cuerno y herradura',CUERO)
 const silueta=[[-.071,-.055],[-.046,-.091],[0,-.098],[.046,-.091],[.071,-.055],[.075,-.011],
 [.071,.028],[.053,.062],[.029,.064],[0,.055],[-.029,.064],[-.053,.062],[-.071,.028],[-.075,-.011]]
 const [ax,,az]=puntos[4].toArray()
 const contorno=[]
 for(const [i,[y,r,z,c]] of [[0,.97,0,hierro],[.011,1,0,0x443832],[.033,.955,.008,0x654b3f],
    [.071,.877,.02,0x5b4539],[.094,.77,.024,0x4e3b33]].entries()){
  const primero=b.pos.length/3
  for(const [k,[u,v]] of silueta.entries()){
   const p=V(ax+u*r,y+(i>=2?(v+.024)*-.09:0),az+z+v*r)
   if(!i)contorno.push(p.clone().sub(casco.o))
   b.punto(p,c,casco,k%3===0?.85:1)
  }
  if(i)b.coser(primero-silueta.length,primero,silueta.length,true)
  else b.tapa(primero,silueta.length,false)
  if(i===4)b.tapa(primero,silueta.length,true)
 }
 const filas=mano?[
  [.061,-.51,.049,.052],[.099,-.508,.046,.048],[.127,-.501,.044,.042],
  [.154,-.488,.052,.054],[.185,-.488,.044,.047],[.21,-.495,.035,.038],
  [.25,-.499,.031,.038],[.365,-.509,.029,.035],[.42,-.516,.03,.037],
  [.462,-.519,.038,.045],[.485,-.521,.045,.053],[.521,-.52,.045,.052],
  [.568,-.498,.042,.054],[.626,-.465,.056,.075],[.687,-.428,.064,.091],
  [.741,-.397,.076,.109],[.799,-.38,.086,.128],[.838,-.415,.094,.155],
  [.91,-.463,.118,.185],[.996,-.508,.122,.194],[1.079,-.533,.123,.179],
  [1.166,-.516,.121,.155],[1.248,-.494,.09,.133],[1.304,-.461,.052,.095],
  [1.348,-.44,.031,.055]
 ]:[
  [.065,.542,.048,.052],[.096,.549,.046,.05],[.121,.555,.043,.045],
  [.153,.564,.052,.054],[.181,.567,.045,.049],[.207,.57,.038,.039],
  [.259,.579,.03,.035],[.365,.592,.032,.037],[.43,.606,.037,.044],
  [.477,.618,.044,.054],[.509,.615,.049,.063],[.544,.599,.055,.074],
  [.579,.562,.057,.086],[.636,.521,.063,.109],[.692,.47,.084,.144],
  [.748,.444,.098,.189],[.804,.441,.112,.22],[.866,.466,.124,.249],
  [.917,.49,.136,.253],[1.008,.507,.151,.249],[1.09,.529,.158,.253],
  [1.176,.532,.156,.246],[1.26,.548,.135,.211],[1.334,.547,.085,.161],
  [1.39,.528,.043,.071]
 ]
 b.grupo(codigo+' · articulaciones',PELO)
 // Las masas musculares de la espalda y la grupa envuelven el tronco.
 // La piel queda retenida bajo la cincha y la mantilla al extender la pata.
 const peso=y=>{
  if(y<.224)return pesos(cuartilla,cana,suave(y,.096,.219))
  if(y<.64)return pesos(cana,radio,suave(y,.424,.589))
  const rotula=suave(y,.723,.915)
  const lomo=suave(y,mano?.72:.646,mano?1.038:1.018)
  if(lomo>=1)return cuerpo
  return [[radio,(1-rotula)*(1-lomo)],[brazo,rotula*(1-lomo)],[cuerpo,lomo]].filter(([,f])=>f>1e-8)
 }
 b.filas(filas.map(([y,z,rx,rz])=>{
  const ancho=mezclar(mano?.166:.174,mano?.14:.154,suave(y,.694,1.168))
  const c=color(negro).clone().lerp(color(tostado),suave(y,.366,.612)).lerp(color(castano),suave(y,.54,.88))
  return [s*ancho,y,z,rx,rz,peso(y),c]
 }),16,castano,cana,{editar(d){
  const {v:p,s:t,u}=d
  const nervio=expo(t+.44,.16)*expo(p.y-.303,.132)
  const altoCalcetin=(mano?.235:.336)+.023*Math.sin(52*p.x+37*p.z)+.011*u
  if(calcetin&&p.y<altoCalcetin)d.c=color(claro).clone().lerp(color(ceniza),.23*expo(t+.52,.35))
  p.x*=1-.008*nervio-(mano?0:.044*expo(p.y-.881,.125)*suave(t,-.6,.6))
  d.l=.87+.12*t+.07*u*s-.19*nervio+.114*expo(p.y-1.144,.09)-.12*expo(p.y-.861,.075)
 }})
 return {codigo,s,mano,puntos,huesos,direcciones,largos,contorno}
}
function mantilla(b,cuerpo){
 // Mantilla sobre la caja torácica. Dos bandas y una orla de dientes.
 const laterales=[-1.655,-1.621,-1.547,-1.449,-1.426,-1.219,-1.075,-.907,-.764,-.523,-.283,0]
 const angulos=laterales.concat(laterales.slice(0,-1).reverse().map(v=>-v))
 const filas=[-.398,-.387,-.361,-.345,-.327,-.291,-.23,-.159,-.095,-.038,.023,.085,.136,.202,.26,.309,.338,.363,.381,.399,.421,.435]
 const n=angulos.length
 b.grupo('Mantilla de lana · cenefas',PAÑO)
 for(const [i,z] of filas.entries()){
  const a=b.pos.length/3
  for(const [j,t] of angulos.entries()){
   const x=Math.min(j,n-1-j),y=Math.min(i,filas.length-1-i)
   const f=Math.min(x,y),tono=f===0?caoba:f===1?blanco:f===2?banda:f===3?vivo:manta
   const c=contorno(z,t,.021+.0025*Math.sin(i*1.231+j))
   c.y+=.018*suave(Math.abs(t),1.38,1.66)*Math.sin(z*12)
   b.punto(c,tono,cuerpo,.74+.16*Math.cos(t)+.066*Math.cos(z*71))
  }
  if(i)b.coser(a-n,a,n,true,false)
 }
 // Borlas cortas en las esquinas de la manta.
 for(const s of bandas)for(const z of [-.38,.42]){
  const p=contorno(z,s*1.63,.023)
  b.cordon([p,p.clone().add(V(0,-.044,.009)),p.clone().add(V(0,-.073,.024))],
    (t,i)=>[.012,.017,.007][i],(t,i)=>i===1?vivo:manta,cuerpo,7)
 }
 for(const s of bandas)for(let i=0;i<13;i++){
  const z=-.327+.054*i
  const p=q=>contorno(z+q,s*(q?1.546:1.628),.0285)
  b.cordon([p(-.025),p(0),p(.025)],.0036,vivo,cuerpo,4)
 }
}
function guarnicion(b,rig,cuerpo){
 mantilla(b,cuerpo)
 b.grupo('Cincha de cuero y remates',CUERO)
 for(const [z,w,c] of [[-.236,.083,cuero],[-.238,.066,caoba],[-.276,.005,cueroClaro],[-.202,.005,cueroClaro]]){
  const puntos=Array.from({length:35},(_,i)=>contorno(z,i*tau/34,.035))
  b.cordon(puntos,[w/2,.006],c,cuerpo,6,{eje:Z,abierto:true})
 }
 b.grupo('Asiento · arzones',CUERO)
 b.filas([
  [0,1.353,-.234,.137,.041],[0,1.354,-.095,.185,.054],
  [0,1.354,.08,.189,.051],[0,1.36,.213,.206,.063],
  [0,1.357,.297,.21,.066],[0,1.353,.333,.165,.053]
 ],20,cuero,cuerpo,{},'z')
 b.filas([
  [0,1.406,-.267,.154,.028],[0,1.430,-.239,.193,.058],
  [0,1.432,-.201,.196,.067],[0,1.405,-.165,.199,.051],
  [0,1.39,-.09,.183,.049],[0,1.386,.022,.184,.044],
  [0,1.381,.087,.189,.044],[0,1.39,.168,.204,.049],
  [0,1.408,.233,.218,.048],[0,1.438,.284,.227,.072],
  [0,1.461,.321,.205,.068],[0,1.438,.352,.165,.041]
 ],22,caoba,cuerpo,{editar(d){d.l=.83+.25*d.s+.05*Math.sin(d.v.z*46)}},'z')
 for(const s of bandas){
  const pts=[[.208,1.465,.272],[.186,1.44,.189],[.164,1.429,.04],[.159,1.441,-.122],[.177,1.477,-.203]]
  b.cordon(pts.map(p=>lateral(p,s)),.017,cuero,cuerpo,8)
  const guardapierna=[[.135,1.454,-.097],[.204,1.397,-.115],[.242,1.334,-.123],
   [.283,1.259,-.134],[.322,1.136,-.135],[.339,1.045,-.145]]
  b.cordon(guardapierna.map(p=>lateral(p,s)),t=>[.148-.086*t*t,.018],caoba,cuerpo,12,{eje:Z})
  b.cordon(guardapierna.map(p=>lateral(p,s).add(V(s*.013,0,.074))),.009,cueroClaro,cuerpo,7)
  const c=contorno(-.238,1.76*s,.038)
  b.grupo('Hebillas de la cincha',BRONCE)
  b.aro(c,[0,0,.049],[0,.029,0],.006,laton,cuerpo,14)
  b.cordon([c.clone().add(V(.003*s,.031,0)),c.clone().add(V(.006*s,-.027,0))],.005,oro,cuerpo)
  for(const [x,y,z] of [[.186,1.422,-.234],[.216,1.457,.308],[.157,1.481,-.217]]){
   b.bola([x*s,y,z],[.011,.011,.012],laton,cuerpo,Q(),8,5)
  }
  b.grupo('Gualdrapa y asiento',CUERO)
 }
 for(const [z,y,h,r] of [[-.218,1.44,.07,.19],[.31,1.426,.107,.223]]){
  const puntos=Array.from({length:19},(_,i)=>{
   const a=Math.PI*i/18
   return [r*Math.cos(a),y+h*Math.sin(a),z]
  })
  b.cordon(puntos,.011,cueroClaro,cuerpo)
 }
 const estribos=[]
 for(const s of bandas){
  const pie=lateral(ESTRIBO,s),letra=s<0?'I':'D'
  const estribo=rig.crear('Estribo_'+letra,cuerpo,pie)
  const anclajes=[V(.196*s,1.418,-.111),V(.29*s,1.305,-.108),V(.357*s,1.174,-.108),V(.406*s,1.004,-.11)]
  const articulacion=rig.crear('Acion_'+letra,cuerpo,anclajes[2])
  b.grupo('Ación '+letra,CUERO)
  b.cordon(anclajes,[.022,.007],cuero,(t,i)=>[cuerpo,cuerpo,articulacion,estribo][i],8,{eje:Z})
  b.cordon(anclajes.map(p=>p.clone().add(V(.005*s,0,.015))),.0035,cueroClaro,
   (t,i)=>[cuerpo,cuerpo,articulacion,estribo][i],5,{eje:Z})
  b.grupo('Estribo '+letra,BRONCE)
  const puntos=[[-.083,-.007],[-.088,.044],[-.085,.106],[-.061,.144],[-.024,.162],[0,.166],
    [.024,.162],[.061,.144],[.085,.106],[.088,.044],[.083,-.007]]
  b.cordon(puntos.map(([x,y])=>pie.clone().add(V(x,y,0))),[.013,.008],laton,estribo,7,{eje:Z})
  const base=[-.09,.09].map(x=>pie.clone().add(V(x,-.008,0)))
  b.cordon(base,[.034,.008],0x7d6953,estribo,8,{eje:Z})
  b.aro(pie.clone().add(V(0,.177,0)),[.022,0,0],[0,.016,0],.005,laton,estribo,14)
  estribos.push({s,estribo,articulacion})
 }
 return estribos
}
function cabezada(b,cabeza){
 // La cabezada se ajusta al perfil asimétrico del hocico y la nuca.
 b.grupo('Frontalera y muserola',CUERO)
 for(const [y,z,x,r,a] of [[1.395,-1.215,.091,.114,.021],[1.711,-.974,.118,.156,.016]]){
  const puntos=Array.from({length:31},(_,i)=>{
   const t=i*tau/30
   return [x*Math.cos(t),y-.014*Math.sin(t),z-r*Math.sin(t)]
  })
  b.cordon(puntos,[a,.007],cuero,cabeza,8,{eje:Y,abierto:true})
  b.cordon(puntos.map(([x,y,z])=>[x*1.03,y+a*.55,z]),.0032,cueroClaro,cabeza,5,{eje:Y,abierto:true})
 }
 for(const s of bandas){
  b.grupo('Carrillera y ahogadero',CUERO)
  const tira=[FILETE,[.105,1.37,-1.22],[.095,1.451,-1.13],[.138,1.563,-1.02],
   [.139,1.648,-.964],[.12,1.726,-.927],[.088,1.78,-.871],[.025,1.806,-.866]]
  b.cordon(tira.map(p=>lateral(p,s)),[.012,.006],cuero,cabeza,8,{eje:Z})
  b.cordon(tira.map(p=>lateral(p,s).add(V(s*.004,0,.009))),.0035,cueroClaro,cabeza,5)
  const extra=[[.139,1.651,-.963],[.144,1.568,-.9],[.129,1.519,-.891],[.063,1.484,-.925],[0,1.481,-.935]]
  b.cordon(extra.map(p=>lateral(p,s)),.008,caoba,cabeza)
  b.grupo('Anillas y remaches',BRONCE)
  b.aro(lateral(FILETE,s),[0,.029,0],[0,0,.029],.0065,laton,cabeza)
  for(const i of [1,4,5])b.bola(lateral(tira[i],s).add(V(s*.004,0,0)),[.007,.012,.012],laton,cabeza,Q(),9,5)
  b.bola([s*.139,1.647,-.979],[.012,.018,.018],oro,cabeza,Q(),9,5)
 }
}
function hacerRiendas(b,rig,cabeza){
 const riendas=[]
 b.grupo('Riendas de cuero',CUERO)
 for(const s of bandas){
  const origen=lateral(FILETE,s),destino=lateral(RIENDA,s),anillas=[]
  for(let i=0;i<=12;i++){
   const k=i/12
   const p=origen.clone().lerp(destino,k).add(V(.042*s,-.063,0).multiplyScalar(Math.sin(Math.PI*k)))
   anillas.push(rig.crear('Rienda_'+(s<0?'I_':'D_')+i,cabeza,p))
  }
  b.cordon(anillas.map(v=>v.o),[.011,.0045],caoba,(t,i)=>anillas[i],6,{eje:Y})
  b.cordon(anillas.map(v=>v.o.clone().add(V(.002*s,.008,0))),.0027,cueroClaro,(t,i)=>anillas[i],5)
  riendas.push({s,anillas})
 }
 return riendas
}
function puenteRiendas(b,rig,cuerpo){
 const curva=[]
 for(let i=0;i<9;i++){
  const t=i/8,k=Math.sin(Math.PI*t)
  curva.push(rig.crear('Vuelta_'+i,cuerpo,[(2*t-1)*RIENDA[0],RIENDA[1]+.078*k,RIENDA[2]+.051*k]))
 }
 b.grupo('Vuelta de las riendas',CUERO)
 b.cordon(curva.map(n=>n.o),[.011,.0045],caoba,(t,i)=>curva[i],6,{eje:Y})
 b.cordon(curva.map(n=>n.o.clone().add(V(0,.008,0))),.0027,cueroClaro,(t,i)=>curva[i],5)
 return curva
}
export function crearCaballo(ocluir=true){
 const rig=new Esqueleto('Castana')
 const b=new Taller()
 const {cuerpo,cuello,cabeza}=molde(b,rig)
 const orejas=testera(b,rig,cuello,cabeza)
 const cola=crines(b,rig,cuerpo,cuello,cabeza)
 const patas=[]
 for(const mano of [true,false])for(const s of bandas)patas.push(extremidad(b,rig,cuerpo,s,mano))
 const estribos=guarnicion(b,rig,cuerpo)
 cabezada(b,cabeza)
 const riendas=hacerRiendas(b,rig,cabeza)
 const puente=puenteRiendas(b,rig,cuerpo)
 const malla=b.cerrar()
 if(ocluir){
  const rgb=malla.attributes.color.array,atenuacion=atob(acabado.oclusion)
  if(atenuacion.length!==rgb.length/3)throw Error('Regenera Tono.json con ocluir.py')
  for(let i=0;i<atenuacion.length;i++){
   const k=atenuacion.charCodeAt(i)/255
   rgb[i*3]*=1-.80*k;rgb[i*3+1]*=1-.84*k;rgb[i*3+2]*=1-.81*k
  }
 }
 const objeto=rig.montar(malla,superficie('Castaña · capa, crin, cuero, paño y latón'))
 return {rig,objeto,cuerpo,cuello,cabeza,orejas,cola,patas,estribos,riendas,puente}
}
