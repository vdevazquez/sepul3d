/** Exportación estática GLB 2.0. El pivote original se conserva y se hornean
 * únicamente las transformaciones de los segmentos, en metros. */
import {createRequire} from 'node:module';
import {writeFileSync,mkdirSync} from 'node:fs';
import {persona,mula,objeto} from '../../PrototipoWeb/figuras.js';
const requireWeb=createRequire(new URL('../../PrototipoWeb/package.json',import.meta.url));
const T=requireWeb('three');
const destino=new URL(process.env.FIGURAS_GLB||'./GLB/',import.meta.url);
// El primer GLB de la mula fijó los índices que usa el ciclo en Unreal.
// La costura se anima con el lomo y se añade después del último casco.
export function recorrerFigura(raiz,visitar){
    const finales=[];
    raiz.traverseVisible(o=>{
        if(!o.isMesh)return;
        if(o.name==='Rotura y cabos del remiendo')finales.push(o);
        else visitar(o);
    });
    finales.forEach(visitar);
}
// Si se indican identificadores, limitar la actualización a esas mallas.
const actualizacion=new Set(process.argv.slice(2)),todos=!actualizacion.size;
function uint(n){const b=Buffer.alloc(4);b.writeUInt32LE(n);return b;}
function grabar(id,raiz) {
    if(!todos&&!actualizacion.delete(id))return;
    const xyz=[],normal=[],color=[],tri=[];
    const min=[Infinity,Infinity,Infinity], max=[-Infinity,-Infinity,-Infinity];
    const v=new T.Vector3(), m=new T.Matrix3();
    raiz.updateMatrixWorld(true);
    recorrerFigura(raiz,o=>{
        const g=o.geometry, a=g.attributes,n0=xyz.length/3;
        m.getNormalMatrix(o.matrixWorld);
        for(let i=0;i<a.position.count;i++) {
            v.fromBufferAttribute(a.position,i).applyMatrix4(o.matrixWorld);
            xyz.push(v.x,v.y,v.z);
            for(let k=0;k<3;k++){
                const val=Math.fround(v.getComponent(k));
                min[k]=Math.min(min[k],val);max[k]=Math.max(max[k],val);
            }
            v.fromBufferAttribute(a.normal,i).applyNormalMatrix(m);
            if(!v.lengthSq())v.set(0,1,0);
            normal.push(v.x,v.y,v.z);
            v.fromBufferAttribute(a.color,i).clampScalar(0,1);
            color.push(v.x,v.y,v.z,1);
        }
        for(const i of g.index.array)tri.push(n0+i);
    });
    if(xyz.length/3>=65536)throw Error('Demasiados vértices para uint16');
    const tipos=['VEC3','VEC3','VEC4','SCALAR'],cont=[xyz.length/3,normal.length/3,color.length/4,tri.length];
    const arrays=[new Float32Array(xyz),new Float32Array(normal),new Float32Array(color),new Uint16Array(tri)];
    let offset=0;
    const bufferViews=arrays.map((arr,i)=>{
        const vista={buffer:0,byteOffset:offset,byteLength:arr.byteLength,target:i===3?34963:34962};
        offset+=arr.byteLength;
        return vista;
    });
    const accessors=tipos.map((type,i)=>({bufferView:i,componentType:i===3?5123:5126,count:cont[i],type}));
    Object.assign(accessors[0],{min,max});
    const datos={
        asset:{version:'2.0',generator:'Sepúlveda · figuras provisionales'},scene:0,
        scenes:[{nodes:[0]}],nodes:[{name:id,mesh:0}],
        meshes:[{name:id,primitives:[{attributes:{POSITION:0,NORMAL:1,COLOR_0:2},indices:3,material:0,mode:4}]}],
        materials:[{name:'Color_Vertice',pbrMetallicRoughness:{baseColorFactor:[1,1,1,1],roughnessFactor:.91,metallicFactor:0}}],
        buffers:[{byteLength:offset}],bufferViews,accessors
    };
    const j=Buffer.from(JSON.stringify(datos),'utf8');
    const bloque=Buffer.concat([j,Buffer.alloc((4-j.length%4)%4,32)]);
    const bin=Buffer.concat([...arrays.map(a=>Buffer.from(a.buffer)),Buffer.alloc((4-offset%4)%4)]);
    const glb=Buffer.concat([Buffer.from('glTF'),uint(2),uint(28+bloque.length+bin.length),uint(bloque.length),Buffer.from('JSON'),bloque,uint(bin.length),uint(0x004e4942),bin]);
    writeFileSync(new URL(id+'.glb',destino),glb);
    console.log(id,glb.length,cont[0],tri.length/3);
}
if(import.meta.main){
    mkdirSync(destino,{recursive:true});
    for(const id of ['elvira','ines','domingo','sancha','martin','yusuf','lope','sol','vecino','vecina']) grabar(id,persona(id));
    grabar('mula',mula());
    for(const id of ['cuenta','oveja1','oveja2','oveja3','saco1','saco2','pan','molino','horno','huellas','grano'])grabar(id,objeto(id));
    for(const [id,recurso,abierta] of [['puesto','puesto',false],['corral','corral',false],['corral_abierto','corral',true]]) {
        const p=objeto(recurso);p.userData.animate(0,0,0,abierta);grabar(id,p);
    }
    if(actualizacion.size)throw Error('Recurso desconocido · '+[...actualizacion].join(', '));
}
