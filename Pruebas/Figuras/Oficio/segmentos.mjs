import {writeFileSync} from 'node:fs';
import {inicial,modelos,instanciar} from './original.mjs';
const a=inicial(),resultado={};
const codificar=array=>Buffer.from(array.buffer,array.byteOffset,array.byteLength).toString('base64');
for(const id of modelos) {
    const raiz=instanciar(a,id),grupo=[];
    raiz.traverseVisible(o=>{
        if(!o.geometry)return;
        const {attributes,index}=o.geometry;
        grupo.push({nombre:o.name,xyz:codificar(attributes.position.array),norm:codificar(attributes.normal.array),
            tri:codificar(Uint32Array.from(index.array))});
    });
    resultado[id]=grupo;
}
writeFileSync(process.argv[2],JSON.stringify(resultado));
