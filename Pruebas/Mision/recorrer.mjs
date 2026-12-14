/**
 * Prueba de integración de proximidad, colisiones y transacciones en el modelo físico.
 * Secuencia de entradas World.step a 60 Hz. Sin WebGL ni teletransporte de jugador.
 * Los puntos de llegada fuera del eje solo aproximan al avatar a los objetos móviles.
 */
import assert from 'node:assert/strict';
import {writeFileSync,mkdirSync} from 'node:fs';
import {main,hill,access,dist,path,wall,height,onStairs} from '../../PrototipoWeb/geo.js';
import {World,spawn,restore,C,bearing} from '../../PrototipoWeb/motor.js';
import {validar,ficha} from '../../PrototipoWeb/mision.js';

const salida={tipo:'World.step · simulación física determinista sin render',hz:C.simulacionHz,recorridos:{}};
const dt=1/salida.hz;
const redondear=n=>Math.round(n*100)/100;
let w, registro;
function empezar(nombre,lab=false){
  const partida=spawn();
  partida.lab=lab;
  w=new World(partida);
  registro={vanoExperimental:lab,distancia_m:0,tiempo_s:0,carga_m:0,
    separacionMax_m:0,recargas:0,interacciones:[],eventos:[],tramos:[]};
  salida.recorridos[nombre]=registro;
}
function reiniciar(){
  const copia=JSON.parse(JSON.stringify(w.data));
  w=new World(restore(copia));
  assert.deepEqual(w.data,copia);
  registro.recargas++;
}
// Las copias conservan posición, tiempo y estado exactos. Solo se orienta
// la vista hacia el interlocutor para entrar a jugar sin buscar el encuadre.
function instantanea(nombre,id,accion){
  const estado=structuredClone(w.data);
  estado.yaw=bearing(estado.p,w.pos[id]);
  estado.pitch=.22;
  if(id==='ines'){
    estado.yaw=-.64;
    estado.pitch=.48;
    estado.zoom=5.35;
  }else estado.yaw-=.34;
  const texto=JSON.stringify(estado,null,2)+'\n';
  assert(!/[<>&]/.test(texto));
  const copia=new World(restore(JSON.parse(texto)));
  assert(copia.nearby().includes(id),'Fuera de alcance al restaurar '+nombre);
  if(accion)assert(copia.act(id,accion).ok,'Acción inicial en '+nombre);
  registro.eventos.push({t:registro.tiempo_s,detalle:'Copia jugable',nombre});
  if(process.argv.includes('--guardar') && estado.lab){
    mkdirSync(new URL('./Partidas/',import.meta.url),{recursive:true});
    writeFileSync(new URL('./Partidas/'+nombre+'.json',import.meta.url),texto);
  }
}
function interactuar(clave){
  const [id,accion]=clave.split('.');
  const cerca=w.nearby();
  const destino=w.pos[id];
  const r=w.act(id,accion);
  assert(r.ok,`${clave} · ${r.texto} · junto a ${cerca} en ${w.data.p}. Mula en ${w.data.m}, objetivo en ${destino}`);
  assert(validar(w.data.s));
  registro.interacciones.push({clave,t:registro.tiempo_s,x:w.data.p[0],y:w.data.p[1],z:height(w.data.p),
    distancia:destino?dist(w.data.p,destino):null,mula:destino?dist(w.data.m,destino):null});
}
function caminar(linea,fin,esperaBloqueo=false){
  const m=linea.near(w.data.p).m;
  if (Math.abs(m-fin)<.11) return;
  const dir=Math.sign(fin-m);
  w.startWalk(linea,dir,C.andar,fin);
  const nombre=linea===main?'ruta blanca':linea===hill?'subida':linea===access?'acceso':'aproximación';
  const inicio=registro.tiempo_s;
  for(let i=0;w.follow && i<600*60;i++){
    const origen=w.data.p;
    w.step(dt);
    const p=w.data.p;
    const d=dist(origen,p);
    assert(d<.09,'Salto espacial en una marcha');
    registro.distancia_m+=d;
    registro.tiempo_s+=dt;
    if(w.state.carga>0) registro.carga_m+=d;
    if(w.data.s.ramal) {
      registro.separacionMax_m=Math.max(registro.separacionMax_m,dist(w.data.p,w.data.m));
      assert(!onStairs(w.data.m),'La mula entró en los escalones');
    }
  }
  assert(!w.follow,'Agotado el límite de tiempo');
  const error=dist(w.data.p,linea.at(fin));
  const tramo={nombre,inicio,fin:registro.tiempo_s,desde:m,hasta:fin,error};
  registro.tramos.push(tramo);
  if(esperaBloqueo) {
    assert(error>1 && w.info.includes('bloqueado'));
    registro.eventos.push({t:registro.tiempo_s,detalle:w.info,p:w.data.p});
    return;
  }
  assert(error<.8,`Atasco ${JSON.stringify(tramo)}. Posición ${w.data.p} · animal ${w.data.m} · ${w.info}`);
}
function acercarse(...puntos){
  const l=path([w.data.p,...puntos]);
  caminar(l,l.length);
}
function esperar(id){
  if(w.nearby().includes(id))return;
  const inicio=registro.tiempo_s;
  for(let i=0;i<C.simulacionHz*40 && !w.nearby().includes(id);i++){
    const origen=w.data.p;
    w.step(dt);
    registro.distancia_m+=dist(w.data.p,origen);
    registro.tiempo_s+=dt;
  }
  assert(w.nearby().includes(id),'No llegó '+id);
  registro.eventos.push({t:inicio,detalle:'Esperar a '+id,duracion:registro.tiempo_s-inicio});
}
function escuchar(id){
  esperar(id);
  registro.eventos.push({t:registro.tiempo_s,detalle:id,dialogo:ficha(w.data.s,id,w.context(id)).texto});
}
function cerrar(esperado){
  const s=w.data.s;
  assert.equal(s.resolucion,esperado);
  assert(validar(s));
  registro.resultado={dia:s.dia,minuto:s.minuto,resolucion:s.resolucion,sacos:s.sacos,deuda:s.deuda,
    pan:w.state.pan,cola:w.state.cola,oferta:w.state.oferta};
  console.log(esperado,redondear(registro.distancia_m),'m',redondear(registro.tiempo_s),'s',registro.interacciones.length,'acciones');
}

for(const laboratorio of [false,true]){
empezar(laboratorio?'privada':'privada_original',laboratorio);
caminar(main,14);
interactuar('grano.rastro');
caminar(main,48);
interactuar('huellas.seguir');
caminar(main,53.8);
acercarse([54.5,-18.5]);
interactuar('martin.permiso');
acercarse(main.at(53.8));
caminar(main,158);
interactuar('corral.marca');
caminar(main,53.8);
acercarse([54.5,-18.5]);
interactuar('martin.confesion');
acercarse([58.6,-18]);
interactuar('sol.trato');
instantanea('02_Antes_del_pacto','sol','pacto');
interactuar('sol.pacto');
acercarse([54.5,-18.5],main.at(53.8));
caminar(main,30);
acercarse([30.6,-38]);
interactuar('mula.tomar');
acercarse(main.at(29));
caminar(main,158);
interactuar('corral.cargarS1');
caminar(main,21);
acercarse([27,-38.5]);
interactuar('ines.descargarS1');
instantanea('04_Uno_entregado','ines');
reiniciar();
acercarse(main.at(21));
caminar(main,158);
interactuar('corral.cargarS2');
instantanea('05_Camino_del_Trigo','corral');
caminar(main,21);
acercarse([27,-38.5]);
instantanea('06_Ultima_entrega','ines','descargarS2');
interactuar('ines.descargarS2');
instantanea('08_Alba_privada','ines');
cerrar('privada');
}

empezar('publica',true);
caminar(main,158);
interactuar('corral.intrusion');
interactuar('corral.marca');
caminar(main,183);
interactuar('cuenta.seis');
acercarse([-11.75,86.42]);
interactuar('domingo.molino');
interactuar('escena.aro');
interactuar('escena.volver');
interactuar('domingo.admitir');
caminar(main,54);
acercarse([56.5,-15.6]);
interactuar('yusuf.reparacion');
acercarse(main.at(54));
caminar(main,21);
acercarse([27,-38.5]);
interactuar('ines.ocho');
interactuar('ines.comparar');
acercarse(main.at(21));
caminar(main,0);
caminar(access,access.length-1.6);
interactuar('sancha.ayuda');
caminar(hill,6.4);
interactuar('oveja1.reunir');
caminar(hill,12.3);
interactuar('oveja2.reunir');
caminar(hill,20);
interactuar('oveja3.reunir');
caminar(hill,1.3);
interactuar('sancha.testigo');
caminar(access,0);
caminar(main,160);
esperar('lope');
instantanea('01_Antes_de_la_queja','lope','queja');
interactuar('lope.queja');
caminar(main,21);
acercarse([27,-38.5]);
instantanea('07_Alba_publica','ines','aceptar');
interactuar('ines.aceptar');
cerrar('publica');

empezar('silencio',true);
caminar(main,183);
interactuar('cuenta.aro');
caminar(main,160);
interactuar('lope.acusar');
instantanea('03_Tras_acusar_por_el_aro','lope','callar');
interactuar('lope.callar');
caminar(main,21);
acercarse([27,-38.5]);
instantanea('09_Alba_silencio','ines','leerOcho');
interactuar('ines.leerOcho');
cerrar('silencio');

// Recorrido opcional con las dos escenas, las siete voces, los dos medios de
// atribución, la pista falsa, dos viajes de carga y una ronda al día siguiente.
empezar('investigacion',true);
caminar(main,14);
interactuar('grano.rastro');
esperar('mula');
interactuar('mula.cubierta');
caminar(main,21);
acercarse([27,-38.5]);
interactuar('ines.horno');
interactuar('escena.ocho');
interactuar('escena.volver');
acercarse(main.at(21));
caminar(main,48);
interactuar('huellas.seguir');
caminar(main,53.8);
acercarse([54.5,-18.5]);
interactuar('martin.permiso');
acercarse(main.at(53.8));
caminar(main,158);
interactuar('corral.marca');
caminar(main,183);
interactuar('cuenta.seis');
interactuar('cuenta.comparar');
acercarse([-11.75,86.42]);
interactuar('domingo.molino');
interactuar('escena.aro');
interactuar('escena.volver');
interactuar('domingo.admitir');
caminar(main,160);
esperar('lope');
interactuar('lope.acusar');
caminar(main,54);
acercarse([56.5,-15.6]);
interactuar('yusuf.reparacion');
acercarse(main.at(54));
caminar(main,0);
caminar(access,access.length-1.6);
interactuar('sancha.ayuda');
caminar(hill,6.4);
interactuar('oveja1.reunir');
caminar(hill,12.3);
interactuar('oveja2.reunir');
caminar(hill,20);
interactuar('oveja3.reunir');
caminar(hill,1.3);
interactuar('sancha.testigo');
caminar(access,0);
caminar(main,53.8);
acercarse([54.5,-18.5]);
interactuar('martin.confesion');
acercarse([58.6,-18]);
interactuar('sol.trato');
interactuar('sol.pacto');
acercarse([54.5,-18.5],main.at(53.8));
caminar(main,main.near(w.data.m).m+1.6);
interactuar('mula.tomar');
for(const saco of ['S1','S2']){
  caminar(main,158);
  interactuar('corral.cargar'+saco);
  caminar(main,21);
  acercarse([27,-38.5]);
  interactuar('ines.descargar'+saco);
  if(saco==='S1'){
    reiniciar();
    acercarse(main.at(21));
  }
}
escuchar('ines');
acercarse(main.at(21));
caminar(main,53.8);
acercarse([54.5,-18.5]);
escuchar('martin');
acercarse([58.6,-18]);
escuchar('sol');
interactuar('sol.aceptar');
acercarse([56.5,-15.6]);
escuchar('yusuf');
acercarse(main.at(54));
caminar(main,160);
escuchar('lope');
caminar(main,183);
acercarse([-11.75,86.42]);
escuchar('domingo');
caminar(main,0);
caminar(access,access.length-1.6);
escuchar('sancha');
assert(Object.values(w.data.s.hechos).every(Boolean));
cerrar('privada');

empezar('referencia');
caminar(main,183,true);
assert(wall(w.data.p,C.radioElvira+.03,false)?.id===591);
cerrar('abierta');

if(process.argv.includes('--guardar'))
  writeFileSync(new URL('./recorridos.json',import.meta.url),JSON.stringify(salida,(_,v)=>typeof v==='number'?redondear(v):v,2)+'\n');
