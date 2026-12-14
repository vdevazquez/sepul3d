// Los dos sacos. Reglas sin DOM, posiciones, relojes del sistema ni referencias a actores.
// Cada acción se vuelve a ofrecer y se valida contra el estado actual al aplicarla.
import datos from './mision.json' with {type:'json'};
import {deFila,turnoPan,oyente,recuerdosFila,filaValida} from './cola.js';

const {personas, acciones} = datos;
const vecinos = Object.keys(personas);
const bultos = ['S1', 'S2'];
const ovejas = ['oveja1', 'oveja2', 'oveja3'];
const localizaciones = ['corral', 'mula', 'horno'];
const resultados = ['abierta', 'publica', 'privada', 'silencio'];
const nombres = {
  grano:'Trigo en el pavimento', mula:'Mula de Martín', corral:'Corral · Depósito del Azogue',
  cuenta:'Cuenta del molino', huellas:'Roderas y arrastres', descanso:'Descanso', escena:'Escena del relato',
  oveja1:'Oveja · La primera', oveja2:'Oveja · La segunda', oveja3:'Oveja · La tercera'
};
const reloj = s => (s.dia-1)*1440 + s.minuto;
const noche = s => s.minuto < 360 || s.minuto >= 1200;
const sinResolver = s => s.resolucion === 'abierta';
const libres = s => sinResolver(s) && !s.pacto;
const en = (s,donde) => bultos.filter(k => s.sacos[k] === donde);
const marcaTiempo = m => String(Math.floor(m/60)).padStart(2,'0')+':'+String(Math.floor(m%60)).padStart(2,'0');
const cambios = {
  publica:[360,1080,14,1,'Inés ofrece un porte con adelanto'],
  privada:[420,1020,12,2,'Un viaje pendiente para Sol'],
  silencio:[510,660,3,7,'Martín busca un porte para mañana'],
  recuperacion:[450,840,8,4,'Un viaje pendiente para Sol'],
  abierta:[360,1140,5,3,'Inés promete adelanto si vuelven los dos sacos']
};
// Solo la fecha registrada al descargar el último saco permite avanzar la hornada.
// Las copias anteriores sin fecha conservan el estado conocido del puesto.
function fasePuesto(s) {
  const turno=turnoPan(s);
  return turno==='demora'?'abierta':turno;
}
function turno(s,id) {
  const p = personas[id];
  if (id === 'ines') return cambios[fasePuesto(s)].slice(0,2);
  if (id === 'martin' && s.resolucion === 'publica') return [480,660];
  return [p.inicio,p.fin];
}
function presente(s,id) {
  const [a,b]=turno(s,id);
  return s.minuto>=a && s.minuto<b;
}

export function nueva(){
  return {
    version:1, dia:1, minuto:540, revision:0, escena:'calle',
    hechos:{
      InspeccionPrevia:true, Ocho:false, Seis:false, MarcaCorral:false,
      Testigo:false, Confesion:false, AroAusente:false, Reparacion:false,
      Comparacion:false, Cubierta:false, Grano:false, Huellas:false,
      ReconoceFalta:false, AcusacionFallida:false, OfertaSol:false
    },
    sacos:{S1:'corral',S2:'corral'}, ramal:false, ovejas:[],
    resolucion:'abierta', diaDesenlace:null, pacto:false, reparacionTardia:false, diaDevolucionTardia:null,
    deuda:{martin:1,elvira:0,acreedor:'sol'}, adelanto:'ofrecido', trabajo:null,
    permiso:false, intrusion:false, testigos:[], recuerdos:{}, visitaNocturna:[],
    confianza:Object.fromEntries(vecinos.map(id => [id,0])),
    leidasPor:{}, auxilio:false, buscaOvejas:false,
    historial:[]
  };
}

// Atribución es una inferencia de diseño, nunca una disposición del Fuero.
export function atribucion(s) {
  const f=s.hechos;
  return f.Ocho && f.Seis && f.MarcaCorral && (f.Testigo || f.Confesion);
}
export function validar(s){
  if (!s || s.version!==1 || !Number.isInteger(s.dia) || s.dia<1 ||
      !Number.isFinite(s.minuto) || s.minuto<0 || s.minuto>=1440 ||
      !['calle','horno','molino'].includes(s.escena) || !resultados.includes(s.resolucion) ||
      !s.hechos?.InspeccionPrevia || !s.sacos || Object.keys(s.sacos).length!==2 ||
      !bultos.every(k=>localizaciones.includes(s.sacos[k]))) return false;
  const molde=nueva();
  if (!Object.keys(molde).every(k=>molde[k]===null || typeof molde[k]===typeof s[k]) ||
      !(s.trabajo===null || typeof s.trabajo==='string') ||
      !Number.isInteger(s.revision) || s.revision<0 ||
      !(sinResolver(s) ? s.diaDesenlace===null : Number.isInteger(s.diaDesenlace) && s.diaDesenlace>0 && s.diaDesenlace<s.dia) ||
      !Object.keys(molde.hechos).every(k=>typeof s.hechos[k]==='boolean') ||
      !['ovejas','testigos','historial','visitaNocturna'].every(k=>Array.isArray(s[k])) ||
      !s.recuerdos || !s.confianza || !s.deuda || !s.leidasPor ||
      !vecinos.every(k=>Number.isFinite(s.confianza[k])) ||
      !s.testigos.every(k=>vecinos.includes(k) && s.recuerdos[k]?.origen==='vista') ||
      !Object.entries(s.recuerdos).every(([id,m])=>vecinos.includes(id) && Number.isFinite(m?.cuando) &&
        m.cuando<=reloj(s) && (m.origen==='vista' ? s.testigos.includes(id) : vecinos.includes(m.origen))) ||
      !s.visitaNocturna.every(v=>Number.isInteger(v?.dia) && typeof v.lugar==='string') ||
      !Object.values(s.leidasPor).every(id=>vecinos.includes(id) || id==='elvira') ||
      !s.ovejas.every(k=>ovejas.includes(k)) || new Set(s.ovejas).size!==s.ovejas.length) return false;
  const entregados=en(s,'horno').length;
  const f=s.hechos;
  if ((f.Comparacion && !(f.Ocho && f.Seis)) ||
      ((f.ReconoceFalta || f.AcusacionFallida) && !f.AroAusente) ||
      (f.Confesion && !(f.MarcaCorral || f.Testigo)) ||
      (f.MarcaCorral && !s.permiso && !s.intrusion) ||
      (!s.intrusion && (s.testigos.length || Object.keys(s.recuerdos).length)) ||
      (sinResolver(s) && (entregados===2 || s.trabajo!==null)) ||
      s.historial.length!==s.revision || !filaValida(s)) return false;
  if (s.hechos.Testigo && s.ovejas.length!==3) return false;
  if (s.resolucion==='publica' && (!atribucion(s) || entregados!==2 || s.pacto)) return false;
  if (s.resolucion==='privada' && (!s.pacto || entregados!==2)) return false;
  if (s.pacto && (!s.hechos.Confesion || !['abierta','privada'].includes(s.resolucion))) return false;
  if (s.reparacionTardia && s.resolucion!=='silencio') return false;
  const diaDev=s.diaDevolucionTardia;
  if (diaDev!=null && (!Number.isSafeInteger(diaDev) || !s.reparacionTardia ||
      entregados!==2 || diaDev<=s.diaDesenlace || diaDev>s.dia)) return false;
  if (s.resolucion==='silencio' && s.adelanto!=='cancelado') return false;
  if (!s.pacto && !s.reparacionTardia && s.resolucion!=='publica' && en(s,'corral').length!==2) return false;
  if (s.deuda.elvira!==Number(s.pacto || s.reparacionTardia) ||
      s.deuda.elvira + s.deuda.martin!==1 || s.deuda.acreedor!=='sol') return false;
  return true;
}

export function avanzar(s,minutos){
  if (!Number.isFinite(minutos) || minutos<0) return;
  const total=s.minuto+minutos;
  s.dia+=Math.floor(total/1440);
  s.minuto=total%1440;
}

function recordar(s,id,origen){
  if (!vecinos.includes(id) || s.recuerdos[id]) return false;
  s.recuerdos[id]={origen,cuando:reloj(s)};
  s.confianza[id]--;
  return true;
}
// El motor comunica una conversación efectiva. Estar en el mismo mapa no transmite el rumor.
export function contacto(s,a,b){
  if (a===b || !vecinos.includes(a) || !vecinos.includes(b) ||
      !presente(s,a) || !presente(s,b) || s.escena!=='calle') return false;
  for (const [fuente,oyente] of [[a,b],[b,a]]) {
    const r=s.recuerdos[fuente];
    if (r && reloj(s)-r.cuando>=15 && recordar(s,oyente,fuente)){
      s.historial.push({dia:s.dia,minuto:s.minuto,id:fuente,accion:'rumor',a:oyente});
      s.revision++;
      return true;
    }
  }
  return false;
}

export function mundo(s){
  // El paso de una noche aplaza la decisión sin firmar ni cancelar nada.
  const demora=turnoPan(s)==='demora';
  const [inicio,fin,pan,cola,oferta]=demora ?
    [360,1140,4,4,'Inés espera todavía el trigo para poder fiarte'] : cambios[fasePuesto(s)];
  const abierto=presente(s,'ines'), activos=vecinos.filter(id=>presente(s,id));
  const tareas=Object.fromEntries(activos.map(id=>[id,personas[id].tarea]));
  if (s.resolucion==='publica' && activos.includes('martin')) tareas.martin='Buscar trabajo fuera de la villa';
  if (!sinResolver(s)) {
    if (activos.includes('domingo')) tareas.domingo='Despachar la harina de la mañana';
    if (activos.includes('yusuf')) tareas.yusuf='Cobrar la reparación terminada';
    if (activos.includes('sol') && s.deuda.elvira) tareas.sol='Preparar el carro de Elvira';
  }
  if (s.ovejas.length===3 && activos.includes('sancha')) tareas.sancha='Vigilar el rebaño reunido';
  return {
    activos,tareas,abierto,pan:abierto?pan:0,cola:abierto?cola:0,inicio,fin,
    horario:marcaTiempo(inicio)+'–'+marcaTiempo(fin),
    oferta:s.trabajo || (s.pacto || s.reparacionTardia ? cambios.privada[4] : oferta),
    trabajoMartin:s.resolucion!=='publica',
    clienteSancha:!(s.resolucion==='publica' && s.hechos.Testigo),
    molinoActivo:!sinResolver(s), carga:en(s,'mula').length,
    entregados:en(s,'horno').length, atribucion:atribucion(s)
  };
}

function saludo(s,id) {
  const p=personas[id], [ini,fin]=turno(s,id);
  if (!presente(s,id)){
    const msg=id==='ines'?'La tablilla y el lugar de descarga siguen en el puesto.':'Vuelve cuando haya luz.';
    return p.nombre+' atiende de '+marcaTiempo(ini)+' a '+marcaTiempo(fin)+'. '+msg;
  }
  const f=s.hechos;
  let t=p[s.resolucion] || p.saludo;
  if (s.resolucion==='publica' && id==='sancha' && f.Testigo)
    t='Ayer di mi nombre ante Lope. Hoy he visto pasar de largo al que solía comprarme la lana. ¿Sabes de alguien que la quiera?';
  if (s.reparacionTardia){
    if (en(s,'horno').length===2) t=fasePuesto(s)==='recuperacion'?p.recuperacion:p.devuelta;
    else if (id==='martin') t='Sol ha soltado la prenda. Lleva al Trigo lo que falta. Aquella hornada se perdió.';
    else if (id==='sol') t='Queda apalabrado tu viaje. Haz llegar el trigo a Inés.';
    else if (id==='domingo') t='Los seis primeros están molidos. Para la carga que venga ahora hará falta otra jornada.';
  }
  if (sinResolver(s)){
    if (id==='martin' && f.Confesion) t=s.pacto?'Te debo el jornal, hermana. No descanses hasta que vuelva el trigo a manos de Inés.':'¿Has hablado con Sol? Si aún quiere su viaje, quizá acepte tu palabra.';
    if (id==='domingo' && f.AroAusente && !f.ReconoceFalta) t='Has visto lo del aro, entonces. Pregúntame por qué calló la rueda.';
    if (id==='sancha' && s.ovejas.length) t=f.Testigo?'Si Lope llama, iré. No me pidas que lo diga en cada esquina.':
      s.ovejas.length===3?'Están las tres. Ahora sí puedo decirte qué vi junto al corral.':'De las tres ya tengo '+s.ovejas.length+'. Las demás han de estar un poco más arriba.';
    if (id==='sol' && s.pacto) t='Mi parte está hecha. El trigo para Inés y el viaje para mí. Me diste tu palabra.';
    if (id==='lope' && f.AcusacionFallida) t='Trae las marcas de salida y llegada, la señal de los sacos y una declaración. Aún te escucho.';
  }
  const memoria=s.recuerdos[id];
  const aviso=memoria ? (memoria.origen==='vista'?'Te vi colarte bajo la lona. ':personas[memoria.origen].nombre+' me contó lo de la lona. ') : '';
  const deNoche=s.visitaNocturna.some(v=>v.dia+1===s.dia && v.lugar===lugar(id)) && s.minuto<720;
  return aviso+(deNoche && !aviso?'Apenas quedaba sebo en el candil al alba. ':'')+t;
}

function lugar(id){
  if (['corral','martin','huellas','sol'].includes(id)) return 'carro';
  if (['ines','mula','grano'].includes(id)) return 'trigo';
  if (['domingo','cuenta','yusuf'].includes(id)) return 'molino';
  if (id==='sancha' || ovejas.includes(id)) return 'subida';
  return id;
}

function contar(s) {
  return en(s,'corral').length+' en el corral · '+en(s,'mula').length+' en la mula · '+en(s,'horno').length+' en el horno.';
}
function devolverMula(s) {
  s.ramal=true;
  return en(s,'mula').length ?
    {volverMula:true,texto:'Regresas junto a la mula y tomas el ramal. La carga sigue con ella.'} : {recuperar:true};
}
function pactar(s,tarde) {
  s.pacto=!tarde;
  s.reparacionTardia=tarde;
  s.permiso=true;
  s.deuda.martin=0;
  s.deuda.elvira=1;
  s.confianza.sol++;
  s.confianza.martin++;
}
function reposar(s,minuto) {
  if (s.minuto>=minuto) s.dia++;
  s.minuto=minuto;
  s.ramal=false;
}
function resolver(s,tipo) {
  s.resolucion=tipo;
  s.diaDesenlace=s.dia;
  if (tipo==='publica'){
    for (const k of bultos) s.sacos[k]='horno';
    s.confianza.martin-=2;
    s.confianza.lope++;
    if (s.hechos.Testigo) s.confianza.sancha--;
  }
  if (tipo==='silencio') {
    s.adelanto='cancelado';
    s.confianza.ines--;
    s.confianza.martin++;
  } else {
    s.adelanto=tipo==='publica'?'disponible':'porte perdido';
    s.confianza.ines++;
  }
  s.dia++;
  s.minuto=540;
  s.ramal=false;
  return {amanecer:true};
}

// Las opciones constituyen también la lista blanca de transiciones.
// No se serializan callbacks ni se evalúan comandos recibidos del cliente.
// La indicación del cuaderno y la acción deben cubrir la misma distancia.
// El mozo solo ayuda en los últimos seis metros si el paso está libre.
function puedeDescargar(s,ctx) {
  return ctx.mulaCerca || (s.auxilio && ctx.pasoMula===true && Number.isFinite(ctx.distanciaMula)
          && ctx.distanciaMula>=0 && ctx.distanciaMula<=6);
}
function menu(s,id,ctx){
  const f=s.hechos, npc=vecinos.includes(id), activo=npc && presente(s,id);
  const nombre=npc ? (id==='ines'&&!activo?'Puesto de Inés':personas[id].nombre+' · '+personas[id].oficio) : nombres[id];
  const opciones=[], efectos=new Map();
  let texto=npc ? saludo(s,id) : '';
  const ofrecer=(accion,efecto,etiqueta=acciones[accion].etiqueta)=>{
    opciones.push({id:accion,texto:etiqueta});
    efectos.set(accion,efecto);
  };
  const hecho=(clave,accion,efecto)=>{
    if (!f[clave]) ofrecer(accion,()=>{f[clave]=true; return efecto?.()});
  };
  const comparar=()=>{if (f.Ocho && f.Seis) hecho('Comparacion','comparar')};
  const lectura=(clave,lector)=>{
    hecho(clave,clave.toLowerCase(),()=>{s.leidasPor[clave]='elvira'});
    if (lector) hecho(clave,'leer'+clave,()=>{s.leidasPor[clave]=lector});
    comparar();
  };
  const revisarAro=()=>hecho('AroAusente','aro');
  const descanso=()=>{if (libres(s)) ofrecer('callar',()=>resolver(s,'silencio'))};
  const recuperar=()=>{
    if (id==='descanso' || !s.ramal || !ctx.mulaCerca) ofrecer('recuperar',()=>devolverMula(s),
      en(s,'mula').length?'Volver junto a la mula cargada':'Pedir que te traigan la mula');
    if ((s.pacto || s.reparacionTardia) && !s.auxilio && en(s,'horno').length!==2) ofrecer('pedirAyuda',()=>{
      s.auxilio=true;
      const r=devolverMula(s);
      return {...r,texto:acciones.pedirAyuda.respuesta};
    });
  };
  const transporte=(cargar)=>{
    if (!(s.pacto || s.reparacionTardia) || en(s,'horno').length===2) return;
    const posibles=en(s,cargar?'corral':'mula');
    if (posibles.length && !puedeDescargar(s,ctx)) {
      texto+=' Acerca la mula para '+(cargar?'cargar.':'entregar.');
      recuperar();
      return;
    }
    for (const k of posibles){
      const accion=(cargar?'cargar':'descargar')+k;
      const etiqueta=s.auxilio ? 'Con ayuda · '+acciones[accion].etiqueta : acciones[accion].etiqueta;
      ofrecer(accion,()=>{
        s.sacos[k]=cargar?'mula':'horno';
        f.MarcaCorral=true;
        if (en(s,'horno').length===2){
          if (s.reparacionTardia) {
            s.diaDevolucionTardia=s.dia;
            return {texto:'Llegaron ambos para la próxima hornada. La cola de hoy y el adelanto perdido quedan en la memoria del Trigo.'};
          }
          // «activo» refleja el turno al depositar el saco, antes del salto al alba.
          const textoEntrega=activo
            ? 'Inés recibió el segundo saco. Ya hay pan y Martín conserva el porte. Sol aguarda el viaje que le debes.'
            : 'Dejaste el segundo saco en el puesto. Inés recogió el trigo al alba. Martín conserva el porte. Sol aguarda el viaje que le debes.';
          return {...resolver(s,'privada'),texto:textoEntrega};
        }
        if (cargar && en(s,'mula').length===2)
          return {texto:'Los dos van bien sujetos. Lleva la mula al puesto de Inés en la Plaza del Trigo.'};
        if (!cargar && en(s,'mula').length===0)
          return {texto:'Dejas uno en el puesto. Queda otro en el corral del Azogue.'};
      },etiqueta);
    }
    if (posibles.length && !s.auxilio) recuperar();
  };

  if (s.escena!=='calle') {
    if (id!=='escena') return {nombre:'Escena del relato',texto:'Vuelve a la calle antes de continuar.',opciones,efectos};
    const molino=s.escena==='molino';
    texto=molino?'Molino de Coloma · Recuerdo de la inspección junto al Caslilla. La cuenta cuelga de un clavo. La rueda está quieta.':'Horno · Recuerdo de la salida. Ocho ataduras de cáñamo y una tablilla junto al rescoldo.';
    if (molino){
      lectura('Seis');
      revisarAro();
      hecho('Reparacion','reparacion');
    } else lectura('Ocho');
    ofrecer('volver',()=>{s.escena='calle'});
    return {nombre,texto,opciones,efectos};
  }

  if (deFila(id)){
    const v=oyente(s,id,presente(s,'ines'));
    if (!v) return {nombre:'El Trigo',texto:'Ya no hay nadie en ese lugar de la fila.',opciones,efectos};
    if (!v.anotada) ofrecer('escuchar',()=>({texto:v.respuesta}),v.pregunta);
    return {nombre:v.nombre+' · '+v.oficio,texto:v.anotada?v.respuesta:v.saludo,opciones,efectos};
  } else if (id==='descanso'){
    texto='Día '+s.dia+' · '+marcaTiempo(s.minuto)+'. '+(sinResolver(s)?'Puedes descansar sin tomar una decisión.':'El pueblo guarda memoria de tu decisión.');
    if (s.minuto<1260) ofrecer('noche',()=>reposar(s,1260));
    ofrecer('amanecer',()=>{reposar(s,540);return {amanecer:true}},
      sinResolver(s)?acciones.amanecer.etiqueta:'Descansar hasta las nueve de la mañana');
    descanso();
    recuperar();
  } else if (id==='grano'){
    texto=f.Grano?'El rastro acaba en la cubierta gastada de la mula.':'Unos granos quedan pegados al suelo húmedo. Entre ellos hay hilos de cáñamo.';
    hecho('Grano','rastro');
  } else if (id==='huellas'){
    texto='El barro acumula dos raspones anchos. Una rueda ha pasado sobre el extremo de uno.';
    hecho('Huellas','seguir');
  } else if (id==='mula'){
    texto=(s.ramal?'La llevas del ramal. ':'Las orejas buscan tu voz. ')+(en(s,'mula').length?'Sacos sujetos a la albarda · '+en(s,'mula').length:'Bajo una costura asoman granos de trigo.');
    ofrecer(s.ramal?'soltar':'tomar',()=>{s.ramal=!s.ramal});
    hecho('Cubierta','cubierta');
  } else if (ovejas.includes(id)){
    texto=s.ovejas.includes(id)?'Ya está con el rebaño.':'Una oveja se ha apartado del rebaño de Sancha.';
    if (!s.ovejas.includes(id)) ofrecer('reunir',()=>{
      s.ovejas.push(id);
      return {texto:s.ovejas.length===3?'Las tres están a salvo. Sancha puede hablar al pie de la subida.':acciones.reunir.respuesta+' '+s.ovejas.length+' de 3.'};
    });
  } else if (id==='ines'){
    lectura('Ocho',activo?'ines':null);
    if (activo) ofrecer('horno',()=>{s.escena='horno'});
    transporte(false);
    if (activo && s.resolucion==='publica' && !s.trabajo) ofrecer('aceptar',()=>{
      s.trabajo='Porte de Inés con adelanto cobrado';
      s.adelanto='cobrado';
      return {texto:'Inés te cuenta el adelanto en la mano. Has tomado el porte que iba a llevar Martín.'};
    },'Aceptar el porte y cobrar el adelanto');
  } else if (id==='cuenta' || (id==='domingo' && activo)){
    if (id==='cuenta') texto='Tablilla de recepción y pieza retirada. Domingo dejó la cuenta a la vista para que cualquiera pudiera comprobarla.';
    lectura('Seis',id==='domingo'?'domingo':null);
    if (id==='cuenta') revisarAro();
    ofrecer('molino',()=>{s.escena='molino'});
    if (id==='domingo' && f.AroAusente) hecho('ReconoceFalta','admitir');
  } else if (id==='yusuf' && activo){
    hecho('Reparacion','reparacion');
  } else if (id==='sancha' && activo && libres(s)){
    if (s.ovejas.length===3) hecho('Testigo','testigo',()=>{s.confianza.sancha++});
    else if (!s.buscaOvejas) ofrecer('ayuda',()=>{s.buscaOvejas=true});
  } else if (id==='martin' && activo){
    if (!s.permiso && !s.intrusion && en(s,'corral').length) ofrecer('permiso',()=>{s.permiso=true});
    if (libres(s) && (f.Testigo || f.MarcaCorral)) hecho('Confesion','confesion');
    if (s.resolucion==='silencio' && !s.reparacionTardia) ofrecer('reparar',()=>pactar(s,true));
  } else if (id==='corral'){
    const acceso=s.permiso || s.intrusion;
    texto=acceso || !en(s,'corral').length ? contar(s) : 'Dos bultos bajo una lona húmeda. Para mirarlos con permiso, habla con Martín junto al carro de la Plaza de España, de 07:00 a 20:00. También puedes colarte aquí mismo.';
    if (!acceso && en(s,'corral').length){
      ofrecer('intrusion',()=>{
        s.intrusion=true;
        for (const testigo of ctx.testigos || [])
          if (vecinos.includes(testigo) && presente(s,testigo) && recordar(s,testigo,'vista')) s.testigos.push(testigo);
        return {texto:acciones.intrusion.respuesta+(s.testigos.length?' Te ha visto '+s.testigos.map(x=>personas[x].nombre).join(', ')+'.':'')};
      });
    }
    if (acceso && en(s,'corral').length) hecho('MarcaCorral','marca');
    transporte(true);
  } else if (id==='sol' && activo){
    if (libres(s)){
      hecho('OfertaSol','trato');
      if (f.Confesion) ofrecer('pacto',()=>pactar(s,false));
    }
    if (s.resolucion==='privada' && !s.trabajo) ofrecer('aceptar',()=>{
      s.trabajo='Viaje de Sol confirmado · pendiente';
      return {texto:'El carro está apalabrado para ti. Queda por hacer un viaje para Sol.'};
    },'Confirmar el turno del viaje pendiente');
  } else if (id==='lope' && activo && libres(s)){
    if (f.AroAusente) hecho('AcusacionFallida','acusar');
    if (atribucion(s) && en(s,'corral').length===2) ofrecer('queja',()=>resolver(s,'publica'));
    descanso();
  }
  return {nombre:nombre || 'Lugar de paso',texto,opciones,efectos};
}

export function ficha(s,id,ctx={}) {
  const {nombre,texto,opciones}=menu(s,id,ctx);
  return {nombre,texto,opciones};
}

export function actuar(s,id,accion,ctx={}) {
  if (!validar(s) || (ctx.revision!==undefined && ctx.revision!==s.revision))
    return {ok:false,texto:'La partida ha cambiado. Vuelve a mirar.'};
  const borrador=structuredClone(s);
  const efecto=menu(borrador,id,ctx).efectos.get(accion);
  if (!efecto) return {ok:false,texto:'Esa acción ya no está disponible.'};
  const extra=efecto() || {};
  if (noche(s) && id!=='descanso' && s.escena==='calle'){
    const dia=s.minuto<360?s.dia-1:s.dia;
    const sitio=lugar(id);
    if (!borrador.visitaNocturna.some(v=>v.dia===dia && v.lugar===sitio))
      borrador.visitaNocturna.push({dia,lugar:sitio});
  }
  const asiento={dia:s.dia,minuto:s.minuto,id,accion};
  if (accion==='escuchar') asiento.hornada=turnoPan(s);
  borrador.historial.push(asiento);
  borrador.revision++;
  if (!validar(borrador)) return {ok:false,texto:'No se pudo completar la acción. La carga sigue en su lugar.'};
  Object.assign(s,borrador);
  const respuesta=extra.texto ?? (accion==='amanecer' && !sinResolver(s)?'Ha amanecido. El pueblo recuerda tu decisión.':acciones[accion].respuesta);
  return {ok:true,texto:respuesta,...extra};
}

export function diario(s,ctx={}) {
  const f=s.hechos,visto=[],dicho=[],falta=[];
  const {voces,escuchado}=recuerdosFila(s);
  const apuntar=(clave,texto)=>{
    if (!f[clave]) return;
    const quien=s.leidasPor[clave];
    if (quien && quien!=='elvira') dicho.push(personas[quien].nombre+' leyó la cuenta. '+texto);
    else visto.push(texto);
  };
  apuntar('Ocho','Ocho sacos salieron del horno.');
  apuntar('Seis','Seis llegaron al molino.');
  if (f.Comparacion) visto.push('Al cotejar las dos cuentas quedan dos sin entregar.');
  if (f.Huellas) visto.push('Las huellas remontan Barbacana hacia la puerta del Azogue.');
  if (f.MarcaCorral) visto.push('Dos sacos del corral llevaban la espiga partida de Inés.');
  if (f.Grano) visto.push('El rastro seguía a la mula de Martín.');
  if (f.Cubierta) visto.push('El grano cayó de una cubierta vieja. Nada prueba sobre el porte.');
  if (f.AroAusente) visto.push('En la inspección faltaba el aro. Lope ya dio cuenta de ello.');
  if (f.Reparacion) visto.push('El encargo de Yúsuf precede al viaje.');
  if (f.ReconoceFalta) dicho.push('Domingo paró la molienda por decisión propia.');
  if (f.Testigo) dicho.push('Sancha vio a Martín apartar dos sacos.');
  if (f.Confesion) dicho.push('Martín los dejó en prenda de un viaje que debía a Sol.');
  if (f.OfertaSol) dicho.push('Sol acepta un viaje por la prenda.');
  if (f.AcusacionFallida) dicho.push('Lope pide pruebas sobre la carga, aparte del aro.');
  if (s.testigos.length) visto.push('Me vieron junto a la lona · '+s.testigos.map(x=>personas[x].nombre).join(', ')+'.');
  if (libres(s)){
    dicho.unshift('A Inés le faltan dos sacos. Mi hermano Martín respondía del porte.');
    if (!f.Ocho) falta.push('Leer la cuenta de Inés en la Plaza del Trigo.');
    if (!f.Seis) falta.push('Examinar la cuenta del molino junto al Museo de los Fueros.');
    if (!f.MarcaCorral) falta.push(s.permiso?'Martín me dio permiso para mirar bajo la lona del corral del Azogue.':'Mirar la carga bajo la lona del corral junto al Azogue.');
    if (!f.Confesion && !f.Testigo) falta.push('Pedir testimonio a Sancha al pie de la subida o hablar con Martín en la Plaza de España tras mirar la carga.');
    if (s.buscaOvejas && !f.Testigo) falta.push(s.ovejas.length===3?'Volver con Sancha.':'Ovejas reunidas · '+s.ovejas.length+' de 3.');
    if (f.AroAusente && !f.Reparacion) falta.push('Consultar el encargo de Yúsuf en Barbacana.');
    if (atribucion(s)) falta.push('Lope escucha la queja pública en el Azogue.');
    if (f.Testigo && !f.Confesion) falta.push('Contar a Martín lo que vio Sancha.');
    if (f.Confesion) falta.push('Puedo ofrecer un viaje a Sol en la Plaza de España a cambio de la prenda.');
    falta.push('También puedo callar hasta mañana en Descanso.');
  } else {
    if (s.resolucion==='publica') dicho.push('Lope restituyó los sacos. Martín perdió el próximo porte.'+(f.Testigo?' Sancha perdió un cliente.':''));
    if (s.resolucion==='privada') dicho.push('Inés recibió ambos sacos. Martín conservó el porte.');
    if (s.resolucion==='silencio') {
      if (s.reparacionTardia && en(s,'horno').length===2) {
        visto.push(fasePuesto(s)==='recuperacion'?'Callé.':'Callé y perdí el adelanto.');
        visto.push(s.diaDevolucionTardia==null?'Los dos sacos llegaron al horno. Falta la fecha de devolución.':
          fasePuesto(s)==='recuperacion'?'La devolución tardía alivió la cola. El adelanto se perdió.':
          'Los dos sacos llegaron tarde para esta hornada.');
      } else visto.push('Callé. Hay menos pan y perdí el adelanto.');
      if (!s.reparacionTardia) falta.push('Todavía puedo ofrecer un viaje a Martín.');
    }
    if (s.deuda.elvira){
      visto.push(contar(s));
      const pendientes=en(s,'corral');
      if (pendientes.length===2) falta.push('Cargar los sacos en el corral del Azogue.');
      if (pendientes.length===1) falta.push('Cargar el saco de la '+(pendientes[0]==='S1'?'izquierda':'derecha')+' en el corral del Azogue.');
      if (en(s,'mula').length) falta.push(!ctx.enPuesto?'Llevar la mula al puesto del Trigo y entregar la carga.':
        puedeDescargar(s,ctx)?'Entregar la carga aquí, en el puesto de Inés.':'Acercar la mula al puesto para entregar la carga.');
      if (en(s,'horno').length<2) falta.push(s.auxilio?'En Descanso puedo recuperar la mula.':'En Descanso puedo recuperar la mula o pedir ayuda.');
      dicho.push('Debo a Sol un viaje.');
    }
    if (!sinResolver(s)){
      if (s.trabajo) visto.push(s.trabajo+'.');
      else if (s.resolucion==='privada') falta.push('Confirmar el viaje con Sol.');
      else if (s.resolucion==='publica') falta.push('Ver a Inés para tomar el porte.');
      const {abierto,inicio}=mundo(s);
      if (!abierto && (!escuchado || (s.resolucion==='publica'&&!s.trabajo))) falta.push('El puesto de Inés abre a las '+marcaTiempo(inicio)+'.');
      else if (!escuchado) falta.push(ctx.enTrigo||ctx.enPuesto?'Escuchar a los vecinos del Trigo.':'Volver a la Plaza del Trigo y escuchar a los vecinos.');
    }
  }
  dicho.push(...voces);
  return {visto,dicho,falta};
}
