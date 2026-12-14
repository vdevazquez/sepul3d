// Se ejecuta al preparar los ensayos. El cliente nativo no carga JavaScript ni invoca Node.
import { readFileSync,writeFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
import { nueva, actuar, ficha, mundo, contacto, avanzar, validar } from '../../PrototipoWeb/mision.js';
import datos from '../../PrototipoWeb/mision.json' with {type:'json'};

const referencia = new URL('./paridad.txt', import.meta.url);
const claves=readFileSync(new URL('../../Source/Sepulveda/Nucleo/Claves.h',import.meta.url),'utf8');
function lista(nombre){
  const lista=claves.split(nombre+'[] = {')[1].split('};')[0];
  return JSON.parse('['+lista+']');
}
const lugares=lista('Sitios'), acciones=lista('Acciones'), vecinos=lugares.slice(0,7);
assert.deepEqual([...vecinos].sort(),Object.keys(datos.personas).sort());
assert.deepEqual([...acciones].sort(),Object.keys(datos.acciones).sort());
const indice=(opciones,id)=>{const i=opciones.indexOf(id);assert(i>=0,id);return i};
const mascara=(ids,opciones=vecinos)=>ids.reduce((m,id)=>m+2**indice(opciones,id),0);
const bulto=id=>indice(['corral','mula','horno'],id);
const cercania=cerca=>({mulaCerca:cerca,distanciaMula:cerca?1:10,pasoMula:true,testigos:['lope']});
const casos={
  queja: 'martin.permiso corral.marca ines.ocho cuenta.seis oveja1.reunir oveja3.reunir oveja2.reunir sancha.testigo lope.queja ines.aceptar avanzar.120 avanzar.420 descanso.amanecer',
  viaje: 'martin.permiso corral.marca martin.confesion sol.pacto mula.tomar corral.cargarS1 ines.descargarS1 mula.soltar descanso.noche descanso.pedirAyuda corral.cargarS2 ines.descargarS2 sol.aceptar avanzar.480 descanso.amanecer',
  demora: 'ines.horno escena.ocho escena.volver descanso.noche cuenta.molino escena.seis escena.comparar escena.aro escena.reparacion escena.volver descanso.amanecer martin.permiso corral.marca martin.confesion lope.queja',
  silencio: 'cuenta.aro lope.acusar descanso.callar martin.reparar corral.cargarS2 corral.cargarS1 ines.descargarS1 ines.descargarS2 avanzar.120 descanso.amanecer',
  medianoche: 'descanso.callar martin.reparar corral.cargarS1 corral.cargarS2 ines.descargarS1 avanzar.750 ines.descargarS2 avanzar.149 avanzar.1 avanzar.449 avanzar.1 avanzar.389 avanzar.1 descanso.amanecer',
  aplazada: 'descanso.amanecer descanso.callar martin.reparar corral.cargarS1 ines.descargarS1 descanso.amanecer corral.cargarS2 ines.descargarS2 avanzar.120 descanso.amanecer descanso.amanecer',
  rumor: 'corral.intrusion avanzar.14 avanzar.1 contacto.lope-domingo avanzar.15 contacto.domingo-ines corral.marca martin.confesion sol.trato sol.pacto descanso.amanecer corral.cargarS1 corral.cargarS2 ines.descargarS2 ines.descargarS1',
  corral: 'huellas.seguir grano.rastro mula.cubierta sancha.ayuda oveja2.reunir oveja1.reunir oveja3.reunir sancha.testigo martin.confesion sol.pacto corral.marca descanso.recuperar corral.cargarS1 corral.cargarS2 ines.descargarS1 ines.descargarS2',
  noche: 'ines.leerOcho domingo.leerSeis domingo.molino escena.aro escena.volver domingo.admitir yusuf.reparacion avanzar.690 descanso.noche corral.intrusion avanzar.200 descanso.amanecer descanso.callar'
};
const filas=[vecinos.flatMap(id=>[datos.personas[id].inicio,datos.personas[id].fin]).join(' ')];
for(const [nombre,ordenes] of Object.entries(casos)){
  const s=nueva();
  for(const paso of ['inicio.calle',...ordenes.split(' ')]){
    const [quien,accion]=paso.split('.');
    if(quien==='avanzar') avanzar(s,+accion);
    else if(quien==='contacto') assert(contacto(s,...accion.split('-')),paso);
    else if(quien!=='inicio'){
      const r=actuar(s,quien,accion,cercania(true));
      assert(r.ok,nombre+' '+paso+' '+r.texto);
    }
    assert(validar(s));
    const m=mundo(s);
    const estado=[s.dia,s.minuto,s.revision,indice(['abierta','publica','privada','silencio'],s.resolucion),
      m.pan,m.cola,m.inicio,m.fin,m.abierto,mascara(m.activos),m.trabajoMartin,m.clienteSancha,m.molinoActivo,
      s.deuda.elvira,s.deuda.martin,indice(['ofrecido','disponible','cobrado','porte perdido','cancelado'],s.adelanto),
      s.trabajo!==null,bulto(s.sacos.S1),bulto(s.sacos.S2),s.ramal,s.auxilio,s.pacto,s.reparacionTardia,
      s.permiso,s.intrusion,mascara(s.testigos),mascara(Object.keys(s.recuerdos)),m.atribucion,
      indice(['calle','molino','horno'],s.escena),s.ovejas.length,...vecinos.map(id=>s.confianza[id]),
      ...vecinos.map(id=>s.recuerdos[id]?indice(vecinos,s.recuerdos[id].origen==='vista'?id:s.recuerdos[id].origen):-1),s.diaDesenlace||0,s.diaDevolucionTardia||0];
    const menus=[true,false].flatMap(cerca=>lugares.map(id=>
      mascara(ficha(s,id,cercania(cerca)).opciones.map(op=>op.id),acciones)));
    filas.push([nombre,quien,accion,...estado.map(Number),...menus].join(' '));
  }
}
const contenido=filas.join('\n')+'\n';
if(process.argv.includes('--comprobar')){
  if(readFileSync(referencia,'utf8').replaceAll('\r','')!==contenido)throw Error('Las reglas web han cambiado. Regenera paridad.txt y compara ambos núcleos.');
}else writeFileSync(referencia,contenido);
console.log('Paridad · '+(filas.length-1)+' estados en '+Object.keys(casos).length+' guiones del módulo web. Dos distancias de la mula, '+lugares.length+' sitios, '+acciones.length+' acciones.');
