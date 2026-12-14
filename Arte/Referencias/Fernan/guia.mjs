/** Bifurcación de Fernán González 12. Solo se aplica a puntos del eje ALTO ya muestreado.
 * El eje OSM suministrado queda intacto. En dirección inversa se invierte el orden final.
 * Umbral de un metro para dirigir una cámara o una caminata automática.
 * El jugador conserva el controlador físico y la dirección libre. */
export function guiaAlto(p,margen=1){
 const a=p[0]+30.55,b=p[1]-75.9,n=Math.hypot(9.88,9.84),x=9.88/n,y=-9.84/n;
 const u=a*x+b*y,v=-a*y+b*x;
 if(u<=4||u>=16.27)return p.slice();
 const tr=[[0,.12],[1.8,.13],[3.7,-.09],[5.7,-.30],[8.25,-.04],[10.32,.04],[12.18,.22],[13.35,.415],[14.31,.527]];
 let j=1;while(j<tr.length-1&&tr[j][0]<u)j++;
 const [q,r]=tr[j-1],[s,t]=tr[j];
 const centro=r+(t-r)*Math.max(0,Math.min(1,(u-q)/(s-q)));
 const interior=Math.min(v,centro-margen);
 const d=Math.max(0,Math.min(1,(u-14.66)/1.61));
 const w=interior+(v-interior)*d*d*(3-2*d);
 return [-30.55+u*x-w*y,75.9+u*y+w*x];
}
