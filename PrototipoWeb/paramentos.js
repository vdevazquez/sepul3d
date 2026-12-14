import {vecindad} from './acabadoVilla.js'
// Variación material de la caliza, cal y mampostería. Se evalúa en metros del modelo.
// Es un acabado de estudio con la luz del juego. No modifica la forma ni la edad de las fachadas.
import * as T from 'three'
import {density} from './humedad.js'
import {caliza} from './caliza.js'

const rasante={value:null}
export function guardarCotas(pos){
 const n=611
 if(pos.count!==n*n)throw Error('Muestreo de rasante inesperado')
 const bytes=new Uint8Array(n*n*4)
 for(let i=0;i<pos.count;i++){
  const h=Math.round(pos.getY(i)*100)
  if(h<0||h>=65536)throw Error('Cota local no representable')
  bytes[4*i]=h>>8;bytes[4*i+1]=h&255;bytes[4*i+3]=255
 }
 // Dos octetos lineales interpolados. Sirve para matizar un zócalo, nunca como colisión.
 const tex=new T.DataTexture(bytes,n,n)
 tex.minFilter=tex.magFilter=T.LinearFilter;tex.needsUpdate=true
 rasante.value=tex
}
const muestrario=[]
export function mampuesto(mat,clara=false){
 let piedra=muestrario[Number(clara)]
 if(!piedra){
   const {n,color,relieve,periodo,escalaRelieve}=caliza(768,clara)
   function mapa(c){
    const t=new T.DataTexture(c,n,n)
    t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.setScalar(1/periodo)
    t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter
    t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true
    return t
   }
   piedra=muestrario[Number(clara)]=[mapa(color),mapa(relieve),escalaRelieve]
 }
 mat.map=piedra[0];mat.bumpMap=piedra[1];mat.bumpScale=piedra[2]
 mat.roughness=.91
 mat.color.multiplyScalar(clara?1.12:1.34)
}
export function paramento(mat,fuera=false){
 mat.customProgramCacheKey=()=>fuera?'caliza-villa-v1':'caliza-pie-v1'
 mat.onBeforeCompile=shader=>{
  shader.uniforms.uFachada=density
  shader.uniforms.uRasante=fuera?{value:vecindad()}:rasante
  shader.vertexShader='varying vec3 vSillar;\n'+shader.vertexShader.replace('#include <begin_vertex>',
   '#include <begin_vertex>\n vSillar=(modelMatrix*vec4(transformed,1.)).xyz;')
  shader.fragmentShader='varying vec3 vSillar; uniform sampler2D uFachada; uniform sampler2D uRasante;\n'+shader.fragmentShader
   .replace('#include <roughnessmap_fragment>',`
    #include <roughnessmap_fragment>
    // Las dos proyecciones oblicuas evitan líneas constantes en fachadas orientadas a los ejes.
    vec2 frente=vec2(dot(vSillar.xz,vec2(.89,.46)),vSillar.y);
    vec2 fondo=vec2(dot(vSillar.xz,vec2(-.46,.89)),vSillar.y);
    vec3 amplio=texture2D(uFachada,frente*vec2(.165,.103)).rgb;
    vec3 fino=texture2D(uFachada,fondo*vec2(.82,.79)+frente*vec2(.47,.02)).rgb;
    float vena=texture2D(uFachada,frente*vec2(.55,.044)+fondo*vec2(-.61,.011)).g;
    float rasante=dot(texture2D(uRasante,vSillar.xz/${fuera?'1496.25':'305.5'}+.5).rg,vec2(652.8,2.55))${fuera?'-40.96':''};
    float distancia=vSillar.y-rasante;
    float agua=(1.-smoothstep(.0,.32+.77*amplio.b+.26*fino.g,distancia))*
              smoothstep(-1.75,-.10,distancia);
    float poro=(amplio.r-.5)*.24+(fino.b-.41)*.37+(vena-.46)*.21;
    float salpica=smoothstep(.57,1.05,vena*.46+amplio.g*.63+fino.r*.26);
    diffuseColor.rgb*=vec3(1.075,1.075,1.081)*(1.+poro-.107*salpica);
    diffuseColor.rgb*=1.-agua*vec3(.39,.406,.43)*(.65+.9*fino.g);
    roughnessFactor=mix(roughnessFactor,.59,agua*.69);
    `)
 }
}
