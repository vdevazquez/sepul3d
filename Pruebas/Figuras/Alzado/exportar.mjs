/** Dos mallas opacas sin texturas. Las copas de UE conservan los troncos y
 * las matrices del nivel intermedio de la vista web, con ocho lóbulos
 * plegados por ramilla. Origen local (437250, 4572050, 900), glTF en metros. */
import {createRequire} from 'node:module';
import {writeFileSync} from 'node:fs';
import {flight} from '../../../PrototipoWeb/vuelo.js';
const requireWeb=createRequire(new URL('../../../PrototipoWeb/package.json',import.meta.url));
const T=requireWeb('three');
const destino=new URL('./',import.meta.url);
const escena=new T.Scene(),render=flight(escena);
render(true,true);escena.updateMatrixWorld(true);
const {coches,copas}=render.capas;
function hojas(){
    const pos=[],rgb=[],tri=[];
    // El pliegue de cada lóbulo reparte la luz en cuatro caras distintas.
    for(let i=0;i<8;i++){
        const a=2*Math.PI*i/8,r=[.408,.493,.422,.519,.467][i%5];
        const e=Math.cos(a),n=Math.sin(a),z=.055*Math.sin(i*1.78),w=.132+(i%3)*.016;
        const p=(u,v,h)=>pos.push(e*u-n*v,n*u+e*v-.021,h);
        p(0,0,.053);p(.55*r,-w,.088+z);p(r,.022,z-.075);p(.44*r,w,.172+z);p(r*.49,0,.021+z);
        const j=pos.length/3-5;
        tri.push(j,j+1,j+4,j+1,j+2,j+4,j+4,j+2,j+3,j+4,j+3,j);
        const brillo=.67+.084*(i%4);
        for(const t of [.66,.89,1.14,1.04,.92])rgb.push(brillo*t,brillo*t,brillo*t*.84);
    }
    const b=new T.BufferGeometry();
    b.setAttribute('position',new T.Float32BufferAttribute(pos,3));
    b.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
    b.setIndex(tri);b.computeVertexNormals();return b;
}
const hojasUE=hojas();
function uint(n){const b=Buffer.alloc(4);b.writeUInt32LE(n);return b;}
function grabar(id,raiz) {
    const xyz=[],normal=[],color=[],tri=[];
    const min=[Infinity,Infinity,Infinity], max=[-Infinity,-Infinity,-Infinity];
    const v=new T.Vector3(),m=new T.Matrix3(),mat=new T.Matrix4(),tinte=new T.Color();
    function agregar(g,M,t){
        const a=g.attributes,n0=xyz.length/3;
        m.getNormalMatrix(M);
        for(let i=0;i<a.position.count;i++) {
            v.fromBufferAttribute(a.position,i).applyMatrix4(M);
            xyz.push(v.x,v.y,v.z);
            for(let k=0;k<3;k++){
                const val=Math.fround(v.getComponent(k));
                min[k]=Math.min(min[k],val);max[k]=Math.max(max[k],val);
            }
            v.fromBufferAttribute(a.normal,i).applyNormalMatrix(m);
            if(!v.lengthSq())v.set(0,1,0);
            normal.push(v.x,v.y,v.z);
            v.fromBufferAttribute(a.color,i);
            if(t)v.set(v.x*t.r,v.y*t.g,v.z*t.b);
            v.clampScalar(0,1);color.push(v.x,v.y,v.z,1);
        }
        for(const i of g.index.array)tri.push(n0+i);
    }
    raiz.traverse(o=>{
        if(!o.isMesh||o.userData.soloWeb)return;
        if(!o.isInstancedMesh)return agregar(o.geometry,o.matrixWorld);
        const follaje=o.parent.isLOD;
        if(follaje&&o!==o.parent.levels[1].object)return;
        for(let i=0;i<o.count;i++){
           o.getMatrixAt(i,mat);mat.premultiply(o.matrixWorld);
           if(follaje)o.getColorAt(i,tinte);
           agregar(follaje?hojasUE:o.geometry,mat,follaje?tinte:null);
        }
    });
    if(tri.length/3>100000)throw Error('Se exceden 100.000 triángulos');
    const corta=xyz.length/3<65535;
    const tipos=['VEC3','VEC3','VEC4','SCALAR'],cont=[xyz.length/3,normal.length/3,color.length/4,tri.length];
    const arrays=[new Float32Array(xyz),new Float32Array(normal),new Float32Array(color),corta?new Uint16Array(tri):new Uint32Array(tri)];
    let offset=0;
    const bufferViews=arrays.map((arr,i)=>{
        const vista={buffer:0,byteOffset:offset,byteLength:arr.byteLength,target:i===3?34963:34962};
        offset+=arr.byteLength;
        return vista;
    });
    const accessors=tipos.map((type,i)=>({bufferView:i,componentType:i===3?(corta?5123:5125):5126,count:cont[i],type}));
    Object.assign(accessors[0],{min,max});
    const datos={
        asset:{version:'2.0',generator:'Sepúlveda · alzados interpretativos'},scene:0,
        scenes:[{nodes:[0]}],nodes:[{name:id,mesh:0}],
        meshes:[{name:id,primitives:[{attributes:{POSITION:0,NORMAL:1,COLOR_0:2},indices:3,material:0,mode:4}]}],
        materials:[{name:'Color_Vertice_'+id,doubleSided:true,pbrMetallicRoughness:{baseColorFactor:[1,1,1,1],roughnessFactor:.91,metallicFactor:0}}],
        buffers:[{byteLength:offset}],bufferViews,accessors
    };
    const j=Buffer.from(JSON.stringify(datos),'utf8');
    const bloque=Buffer.concat([j,Buffer.alloc((4-j.length%4)%4,32)]);
    const bin=Buffer.concat([...arrays.map(a=>Buffer.from(a.buffer)),Buffer.alloc((4-offset%4)%4)]);
    const glb=Buffer.concat([Buffer.from('glTF'),uint(2),uint(28+bloque.length+bin.length),uint(bloque.length),Buffer.from('JSON'),bloque,uint(bin.length),uint(0x004e4942),bin]);
    writeFileSync(new URL(id+'.glb',destino),glb);
    console.log(id,glb.length,cont[0],tri.length/3);
}
grabar('Vehiculos',coches);grabar('Copas',copas);
