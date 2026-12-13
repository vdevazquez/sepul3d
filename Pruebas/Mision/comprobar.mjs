/**
 * Simulación determinista, sin motor ni reloj real.
 * Uso en la raíz del proyecto: node Pruebas/Mision/comprobar.mjs
 * Para guardar una copia de la evidencia: añadir --guardar.
 */
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {nueva,actuar,ficha,atribucion,diario,contacto,avanzar,mundo,validar} from '../../PrototipoWeb/mision.js';
import datos from '../../PrototipoWeb/mision.json' with {type:'json'};

const casos=[],partidas={},ejercidas=new Set(), instrumentos={transiciones:0,rechazos:0,permutaciones:0,combinaciones:0,recargas:0};
const cerca={mulaCerca:true};
const permiso='martin.permiso corral.marca';
const declarar='oveja3.reunir oveja1.reunir oveja2.reunir sancha.testigo';
const firmar=permiso+' martin.confesion sol.pacto';
const devolver='mula.tomar corral.cargarS1 corral.cargarS2 ines.descargarS1 ines.descargarS2';
const ids=[...Object.keys(datos.personas),'grano','corral','cuenta','huellas','mula','descanso','oveja1','oveja2','oveja3','escena'];

function probar(nombre,operacion){
  try {operacion(); casos.push({nombre,correcto:true}); console.log('✓',nombre)}
  catch(e){console.error('✗',nombre);throw e}
}
function copia(s){
  const estado=JSON.parse(JSON.stringify(s));
  assert(validar(estado)); assert.deepEqual(s,estado);
  instrumentos.recargas++;
  return estado;
}
function actuarBien(s,item,ctx={}){
  const [id,accion]=item.split('.');
  const antes=s.revision;
  const r=actuar(s,id,accion,ctx);
  assert(r.ok,'Debía funcionar '+item+' · '+r.texto+' · '+JSON.stringify(ficha(s,id,ctx)));
  assert.equal(s.revision,antes+1);
  assert(validar(s));
  assert(s.hechos.InspeccionPrevia);
  assert.equal(s.deuda.martin+s.deuda.elvira,1);
  assert.equal(Object.keys(s.sacos).length,2);
  assert.equal(typeof r.texto,'string');
  ejercidas.add(accion);
  instrumentos.transiciones++;
  return r;
}
function secuencia(s,serie,ctx={}){
  for(const item of serie.split(' ')) actuarBien(s,item,ctx);
  return s;
}
function bloquear(s,item,ctx={}){
  const [id,accion]=item.split('.');
  const antes=structuredClone(s);
  assert(!actuar(s,id,accion,ctx).ok,item+' no debe estar disponible');
  assert.deepEqual(s,antes,'Acción rechazada con efecto secundario');
  instrumentos.rechazos++;
}
function guardar(nombre,s){
  partidas[nombre]={estado:copia(s),mundo:mundo(s),diario:diario(s)};
}
function* permutar(lista){
  if(!lista.length){yield [];return}
  for(let i=0;i<lista.length;i++)
    for(const resto of permutar(lista.filter((_,idx)=>idx!==i))) yield [lista[i],...resto];
}

probar('Corral primero, declaración de Sancha sin confesión y restitución pública',()=>{
  let s=secuencia(nueva(),'corral.intrusion corral.marca');
  assert(s.hechos.MarcaCorral && !s.hechos.Ocho);
  s=copia(s);
  secuencia(s,'sancha.ayuda '+declarar+' cuenta.seis ines.ocho ines.comparar');
  assert(atribucion(s) && !s.hechos.Confesion);
  const r=actuarBien(s,'lope.queja');
  assert(r.amanecer);
  assert.equal(s.dia,2); assert.equal(s.minuto,540);
  assert.equal(s.resolucion,'publica');
  assert(!mundo(s).trabajoMartin && !mundo(s).clienteSancha);
  assert.deepEqual(s.sacos,{S1:'horno',S2:'horno'});
  assert.equal(s.adelanto,'disponible');
  guardar('publica',s);
  actuarBien(s,'ines.aceptar');
  assert.equal(s.adelanto,'cobrado');
  bloquear(s,'ines.aceptar');
  bloquear(s,'lope.queja');
  bloquear(s,'sol.pacto');
  bloquear(s,'descanso.callar');
});

probar('Pacto sin Sancha, una descarga, guardado JSON, segunda entrega, una sola deuda',()=>{
  let s=secuencia(nueva(),permiso+' martin.confesion sol.trato sol.pacto');
  assert(!s.hechos.Testigo && !s.hechos.Seis && !s.hechos.Ocho);
  assert(s.pacto && s.deuda.elvira===1);
  bloquear(s,'sol.pacto');
  bloquear(s,'descanso.callar');
  bloquear(s,'lope.queja');
  bloquear(s,'corral.cargarS1');
  actuarBien(s,'mula.tomar');
  actuarBien(s,'corral.cargarS2',cerca);
  bloquear(s,'corral.cargarS2',cerca);
  bloquear(s,'ines.descargarS1',cerca);
  bloquear(s,'ines.descargarS2');
  actuarBien(s,'ines.descargarS2',cerca);
  assert.equal(s.resolucion,'abierta');
  assert.deepEqual(s.sacos,{S1:'corral',S2:'horno'});
  guardar('intermedia',s);
  s=copia(s);
  bloquear(s,'ines.descargarS2',cerca);
  secuencia(s,'corral.cargarS1 ines.descargarS1',cerca);
  assert.equal(s.resolucion,'privada');
  assert(s.deuda.elvira===1 && s.deuda.martin===0 && mundo(s).trabajoMartin);
  assert.deepEqual(s.sacos,{S1:'horno',S2:'horno'});
  guardar('privada',s);
  bloquear(s,'ines.descargarS1',cerca);
  actuarBien(s,'sol.aceptar');
  bloquear(s,'sol.aceptar');
  assert.equal(s.deuda.elvira,1);
});

probar('Aro sin carga, acusación fallida, silencio y reparación tardía que conserva el daño',()=>{
  let s=secuencia(nueva(),'cuenta.aro lope.acusar');
  assert(s.hechos.AroAusente && s.hechos.AcusacionFallida && !atribucion(s));
  assert.equal(s.resolucion,'abierta');
  bloquear(s,'lope.queja');
  bloquear(s,'sol.pacto');
  actuarBien(s,'lope.callar');
  assert.equal(s.resolucion,'silencio');
  assert.equal(s.adelanto,'cancelado');
  assert(mundo(s).pan<mundo(nueva()).pan && mundo(s).cola>mundo(nueva()).cola);
  guardar('silencio',s);
  s=copia(s);
  const fila=mundo(s).cola,pan=mundo(s).pan;
  actuarBien(s,'martin.reparar');
  bloquear(s,'martin.reparar');
  secuencia(s,devolver,cerca);
  assert(s.reparacionTardia && s.dia===2 && s.resolucion==='silencio');
  assert.equal(mundo(s).cola,fila); assert.equal(mundo(s).pan,pan);
  assert.equal(s.adelanto,'cancelado');
  bloquear(s,'ines.aceptar');
  guardar('reparada',s);
});

probar('Intrusión invisible, testigo directo, rumor solo con tiempo y contacto',()=>{
  let s=nueva();
  actuarBien(s,'corral.intrusion',{testigos:[]}); avanzar(s,45);
  assert(!contacto(s,'martin','ines'));
  assert.deepEqual(s.recuerdos,{});
  assert.equal(ficha(s,'ines').texto,ficha(nueva(),'ines').texto);
  s=nueva();
  actuarBien(s,'corral.intrusion',{testigos:['lope','lope','nadie']});
  assert.deepEqual(s.testigos,['lope']);
  assert.equal(s.confianza.lope,-1);
  assert.equal(s.confianza.ines,0);
  assert(!contacto(s,'lope','domingo'));
  avanzar(s,14.99);assert(!contacto(s,'domingo','lope'));
  avanzar(s,0.02);
  assert(!s.recuerdos.domingo);
  assert(contacto(s,'domingo','lope'));
  assert.equal(s.recuerdos.domingo.origen,'lope');
  assert.match(ficha(s,'domingo').texto,/Lope me contó/);
  assert(!contacto(s,'domingo','ines'));
  avanzar(s,16);
  assert(contacto(s,'domingo','ines'));
  assert(!contacto(s,'domingo','ines'));
  assert.equal(s.recuerdos.ines.origen,'domingo');
  assert.equal(s.confianza.ines,-1);
  s=copia(s);
  assert(!s.recuerdos.sol);
  actuarBien(s,'descanso.noche');
  assert(!contacto(s,'ines','sol'));
  guardar('rumor',s);
});

probar('Noche, recarga, diálogo al alba, abandono y recuperación de la mula con y sin carga',()=>{
  let s=secuencia(nueva(),'mula.tomar mula.soltar descanso.noche');
  assert.deepEqual(mundo(s).activos,[]);
  assert(!mundo(s).abierto);
  actuarBien(s,'corral.intrusion',{testigos:['martin','sol']});
  assert.deepEqual(s.testigos,[]);
  secuencia(s,'corral.marca cuenta.seis ines.ocho');
  s=copia(s);
  bloquear(s,'martin.confesion');
  actuarBien(s,'descanso.amanecer');
  assert.match(ficha(s,'martin').texto,/candil/);
  assert.equal(s.resolucion,'abierta');
  assert(mundo(s).cola>mundo(nueva()).cola);
  assert.notEqual(mundo(s).oferta,mundo(nueva()).oferta);
  assert.notEqual(s.adelanto,'cancelado');
  secuencia(s,'martin.confesion sol.pacto');
  const r=actuarBien(s,'descanso.recuperar');
  assert(r.recuperar && !r.volverMula && s.ramal);
  secuencia(s,'corral.cargarS2 corral.cargarS1 mula.soltar',cerca);
  s=copia(s);
  const v=actuarBien(s,'descanso.recuperar');
  assert(v.volverMula && !v.recuperar && s.ramal);
  assert.deepEqual(s.sacos,{S1:'mula',S2:'mula'});
  const ayuda=actuarBien(s,'descanso.pedirAyuda');
  assert(ayuda.volverMula && s.auxilio);
  bloquear(s,'descanso.pedirAyuda');
  secuencia(s,'ines.descargarS1 ines.descargarS2',cerca);
  assert.equal(s.resolucion,'privada');
  assert.equal(s.dia,3);
  assert(!s.ramal);
});

probar('Las tres mañanas difieren en pan, fila, horario, oferta y respuesta de cada vecino',()=>{
  const estados=['publica','privada','silencio'].map(k=>partidas[k].estado);
  for(const campo of ['pan','cola','horario','oferta'])
    assert.equal(new Set(estados.map(s=>mundo(s)[campo])).size,3,campo);
  for(const id of Object.keys(datos.personas))
    assert.equal(new Set(estados.map(s=>ficha(s,id).texto)).size,3,id);
  for(const s of estados) assert(mundo(s).molinoActivo);
});

probar('Ayuda de carga hasta seis metros con paso libre, sin atajo a través de un muro',()=>{
  const s=secuencia(nueva(),firmar);
  const contexto={distanciaMula:6,pasoMula:true,mulaCerca:false};
  bloquear(s,'corral.cargarS1',contexto);
  actuarBien(s,'corral.pedirAyuda',contexto);
  bloquear(s,'corral.cargarS1',{...contexto,pasoMula:false});
  bloquear(s,'corral.cargarS1',{...contexto,distanciaMula:6.01});
  secuencia(s,'corral.cargarS1 corral.cargarS2',contexto);
  bloquear(s,'ines.descargarS1',{...contexto,pasoMula:false});
  bloquear(s,'ines.descargarS2',{...contexto,distanciaMula:7});
  secuencia(s,'ines.descargarS1 ines.descargarS2',contexto);
  assert.equal(s.resolucion,'privada');
});

probar('El depósito de la puerta y el carro de Martín son dos puntos distintos',()=>{
  const s=nueva(), aviso=ficha(s,'corral');
  assert.match(aviso.texto,/Martín/); assert.match(aviso.texto,/Plaza de España/);
  bloquear(s,'corral.permiso');
  bloquear(s,'martin.marca');
  actuarBien(s,'martin.permiso');
  actuarBien(s,'corral.marca');
  assert(!s.intrusion);
});

probar('Escenas separadas del mapa, testimonio leído, huellas y cubierta sin atribución',()=>{
  let s=secuencia(nueva(),'grano.rastro mula.cubierta huellas.seguir ines.horno');
  assert.equal(s.escena,'horno');
  bloquear(s,'descanso.callar');
  bloquear(s,'cuenta.seis');
  secuencia(s,'escena.ocho escena.volver domingo.molino');
  s=copia(s);
  assert.equal(s.escena,'molino');
  secuencia(s,'escena.aro escena.reparacion escena.volver domingo.admitir domingo.leerSeis');
  assert.equal(s.escena,'calle');
  assert(!atribucion(s) && s.hechos.Reparacion && s.hechos.AroAusente);
  assert(diario(s).visto.some(t=>t.includes('Ocho')));
  assert(diario(s).dicho.some(t=>t.includes('Domingo leyó')));
  s=secuencia(nueva(),'ines.leerOcho cuenta.molino escena.seis escena.volver yusuf.reparacion');
  assert(diario(s).dicho.some(t=>t.includes('Inés leyó')));
  assert(diario(s).visto.some(t=>t.includes('Seis')));
  assert(!s.hechos.AroAusente);
});

probar('Ocho, seis, marca y declaración en los 24 órdenes de visita posibles',()=>{
  for (const visitas of permutar(['ines.ocho','cuenta.seis',permiso,declarar])){
    const s=nueva();
    for(const visita of visitas){
      bloquear(s,'lope.queja');
      secuencia(s,visita);
    }
    assert(atribucion(s));
    assert(!s.hechos.Confesion);
    actuarBien(s,'lope.queja');
    assert.equal(s.resolucion,'publica');
    instrumentos.permutaciones++;
  }
});

probar('Tabla completa de siete hechos, con aro y reparación independientes',()=>{
  const lista=['Ocho','Seis','MarcaCorral','Testigo','Confesion','AroAusente','Reparacion'];
  for(let i=0;i<128;i++){
    const s=nueva();
    lista.forEach((clave,b)=>{s.hechos[clave]=!!(i&(1<<b))});
    const esperada=(i&7)===7 && (i&24)!==0;
    assert.equal(atribucion(s),esperada);
    assert.equal(ficha(s,'lope').opciones.some(o=>o.id==='queja'),esperada);
    instrumentos.combinaciones++;
  }
});

probar('Testimonio como llave de confesión, sin marca previa. La carga aún requiere cercanía',()=>{
  const s=secuencia(nueva(),declarar+' martin.confesion sol.pacto');
  assert(!s.hechos.MarcaCorral && s.hechos.Confesion);
  bloquear(s,'corral.cargarS1');
  secuencia(s,devolver,cerca);
  assert(s.hechos.MarcaCorral);
  assert.equal(s.resolucion,'privada');
});

probar('Queja por confesión sin declaración. Sancha conserva su cliente',()=>{
  const s=secuencia(nueva(),permiso+' martin.confesion ines.ocho cuenta.seis lope.queja');
  assert.equal(s.resolucion,'publica');
  assert(mundo(s).clienteSancha);
  secuencia(s,'oveja1.reunir oveja2.reunir oveja3.reunir');
  bloquear(s,'sancha.testigo');
  assert(mundo(s).clienteSancha);
});

probar('Conflicto de acciones obsoletas, doble pulsación y bloqueo de partidas incoherentes',()=>{
  const s=secuencia(nueva(),firmar);
  const contexto={revision:s.revision,mulaCerca:true};
  actuarBien(s,'corral.cargarS1',contexto);
  bloquear(s,'corral.cargarS2',contexto);
  bloquear(s,'corral.cargarS1',cerca);
  bloquear(s,'corral.descargarS1',cerca);
  bloquear(s,'lope.queja');
  bloquear(s,'descanso.callar');
  bloquear(s,'desconocido.desconocido');
  for(const mutar of [
    x=>x.version=2,x=>x.sacos.S3='horno',x=>delete x.sacos.S1,
    x=>x.sacos.S1='suelo',x=>x.deuda.elvira=2,x=>x.hechos.InspeccionPrevia=false,
    x=>x.minuto=1440,x=>x.ovejas=['oveja2','oveja2'],x=>x.resolucion='publica',
    x=>x.hechos.Confesion=false,x=>x.escena='falsa',x=>x.recuerdos.ines={origen:'nadie'},
    x=>x.hechos.Comparacion=true,x=>x.hechos.ReconoceFalta=true,x=>x.historial=[],
    x=>x.hechos.MarcaCorral=false,x=>x.permiso=false
  ]){
    const roto=structuredClone(s);mutar(roto);assert(!validar(roto));
  }
  assert(!validar(null));
  assert(!validar({}));
});

probar('Lectura sin efectos, turnos, cierre del puesto y paso de medianoche',()=>{
  const s=nueva(),antes=structuredClone(s);
  for(const id of ids) ficha(s,id,cerca);
  mundo(s);diario(s);
  assert.deepEqual(s,antes);
  avanzar(s,-44);avanzar(s,Infinity);avanzar(s,NaN);
  assert.deepEqual(s,antes);
  avanzar(s,600);
  assert(!mundo(s).abierto && !mundo(s).activos.includes('ines'));
  bloquear(s,'ines.leerOcho');
  actuarBien(s,'ines.ocho');
  avanzar(s,305); assert.equal(s.dia,2);assert.equal(s.minuto,5);
  avanzar(s,535);assert(mundo(s).abierto);
  actuarBien(s,'descanso.callar');
  assert.equal(s.resolucion,'silencio');
});

probar('Todos los textos del catálogo tienen una acción comprobada',()=>{
  const pendientes=Object.keys(datos.acciones).filter(id=>!ejercidas.has(id));
  assert.deepEqual(pendientes,[]);
});

const resultado={motor:'Simulación JS sin escena 3D',entorno:process.version,correctos:casos.length,
  accionesCubiertas:ejercidas.size,...instrumentos,casos};
console.log(JSON.stringify({...resultado,casos:undefined},null,2));
if(process.argv.includes('--guardar')){
  for(const [archivo,objeto] of Object.entries({'resultado.json':resultado,'partidas.json':partidas}))
    writeFileSync(new URL('./'+archivo,import.meta.url),JSON.stringify(objeto,null,2)+'\n');
}
