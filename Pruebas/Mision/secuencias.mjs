/**
 * Ensayo generativo sobre acciones ofrecidas, sin simular posiciones de juego.
 * Cada prefijo conserva el estado, cambia la hora y puede atravesar JSON.
 * Las decisiones deliberadas se cubren por separado en comprobar.mjs.
 */
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {nueva,actuar,avanzar,mundo,diario,ficha,atribucion,validar,contacto} from '../../PrototipoWeb/mision.js';

const vecinos=['ines','martin','domingo','sol','sancha','lope','yusuf'];
const ids=[...vecinos,'cuenta','grano','huellas','corral','mula','descanso','oveja1','oveja2','oveja3','escena'];
const informe={
  semilla:1300,partidas:80,pasosPorPartida:90,acciones:0,recargas:0,
  maxOpciones:0,maxLongitud:0,contactosConTransmision:0,finales:{},
  alcance:'Reglas JS y relectura JSON, sin motor gráfico ni navegación'
};
let semilla=informe.semilla;
function azar(){
  semilla=(Math.imul(1664525,semilla)+1013904223)>>>0;
  return semilla/2**32;
}
function elegir(lista){return lista[Math.floor(azar()*lista.length)]}
for(let i=0;i<informe.partidas;i++){
  let s=nueva(),antes='abierta';
  for(let j=0;j<informe.pasosPorPartida;j++){
    const ctx={mulaCerca:azar()>.25,distanciaMula:azar()*10,pasoMula:azar()>.2,testigos:[elegir(vecinos)]};
    const disponibles=ids.flatMap(id=>{
      const opciones=ficha(s,id,ctx);
      informe.maxOpciones=Math.max(informe.maxOpciones,opciones.opciones.length);
      informe.maxLongitud=Math.max(informe.maxLongitud,opciones.texto.length);
      return opciones.opciones.map(a=>[id,a.id]);
    });
    assert(disponibles.length>0);
    const [id,accion]=elegir(disponibles);
    const anterior=structuredClone(s);
    const r=actuar(s,id,accion,ctx);
    assert(r.ok,`Partida ${i} paso ${j} · ${id}.${accion} · ${r.texto}`);
    if(antes!=='abierta')assert.equal(s.resolucion,antes);
    for(const k of ['S1','S2']){
      if(anterior.sacos[k]==='horno')assert.equal(s.sacos[k],'horno');
      if(anterior.sacos[k]==='mula')assert.notEqual(s.sacos[k],'corral');
    }
    for(const clave in anterior.hechos)if(anterior.hechos[clave])assert(s.hechos[clave]);
    antes=s.resolucion;
    if(azar()<.2){
      const leida=JSON.parse(JSON.stringify(s));
      assert.deepEqual(leida,s);
      s=leida;
      informe.recargas++;
    }
    if(azar()<.3)avanzar(s,azar()*90);
    assert(validar(s));
    const d=diario(s),m=mundo(s);
    assert(d.visto.length+d.dicho.length+d.falta.length>0);
    assert(m.carga+m.entregados<=2);
    assert.equal(atribucion(s),m.atribucion);
    if(azar()<.1 && contacto(s,elegir(vecinos),elegir(vecinos)))informe.contactosConTransmision++;
    informe.acciones++;
  }
  informe.finales[s.resolucion]=(informe.finales[s.resolucion]||0)+1;
}
console.log(JSON.stringify(informe,null,2));
if(process.argv.includes('--guardar'))
  writeFileSync(new URL('./secuencias.json',import.meta.url),JSON.stringify(informe,null,2)+'\n');
