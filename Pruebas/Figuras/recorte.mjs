/** Mismos nodos, diagonales y piezas de detalle que en paisaje.js y talud.js.
 * El origen de los datos es la esquina N-O. Cambiar solo el origen visual
 * permite inspeccionar la misma malla en la galería y en el comparador. */
import {bordeCells,bordeFaces,bordeVertices} from '../../PrototipoWeb/borde.js';
export function recorte(T,x0,y0,nx,ny,cota,este=0,norte=0,base=0){
    const nodos=[],tri=[];
    const x1=x0+(nx-1)*.5,y1=y0-(ny-1)*.5;
    const poner=(x,y,z)=>nodos.push(x-este,z-base,norte-y);
    for(let i=0;i<ny;i++)for(let j=0;j<nx;j++){
        const x=x0+j*.5,y=y0-i*.5;
        poner(x,y,cota([x,y]));
        if(i===ny-1||j===nx-1||bordeCells.has((305-2*y)*1000+305+2*x))continue;
        const a=i*nx+j,b=a+nx;
        tri.push(a,b,a+1,b,b+1,a+1);
    }
    const ids=new Map();
    // Conservar también las caras que cruzan el límite del recorte. Una
    // pieza local puede continuar al otro lado de su última fila visible.
    for(const [a,b,c] of bordeFaces){
        const [u,v]=bordeVertices[a],[p,q]=bordeVertices[b],[r,s]=bordeVertices[c];
        if(Math.max(u,p,r)<x0||Math.min(u,p,r)>x1||Math.max(v,q,s)<y1||Math.min(v,q,s)>y0)continue;
        for(const i of [a,b,c]){
            if(!ids.has(i)){
                ids.set(i,nodos.length/3);
                poner(...bordeVertices[i]);
            }
            tri.push(ids.get(i));
        }
    }
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(nodos,3));
    g.setIndex(tri);g.computeVertexNormals();
    return g;
}
