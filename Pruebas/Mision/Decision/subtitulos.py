"""Transcribir una selección literal del texto de juego en WebVTT.

Usa el registro de la toma para ajustar las marcas a la pulsación que cambia
de panel. Exige los vídeos originales y sus fichas. Sin recodificar ni
superponer nada en el MP4.
"""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

# Cada salto de párrafo empieza un rótulo. | fija una línea.
# Se indica el nombre del interlocutor solo al cambiar de voz.
PANADERA = (
    'Inés · Ocho salieron de aquí.',
    'Si Domingo dice seis, que me enseñe|las otras dos bocas que ha alimentado.',
    'Devuélveme lo que falta|y te adelanto para la recua.',
)
SILENCIO = {
    '03_Ines': PANADERA,
    '04_Las_tres_vias': (
        'Lope escucha la queja pública|en el Azogue.',
        'Puedo ofrecer un viaje a Sol en la|Plaza de España a cambio de la prenda.',
        'También puedo callar hasta mañana|en Descanso.',
    ),
    '06_Antes_de_elegir': ('Callar hasta mañana|· Perder el adelanto',),
    '07_Amanece': (
        'Día 2 · Callaste.|Los dos sacos siguen en prenda.',
        'Hoy hay menos pan|e Inés retiró el adelanto.',
        'Aún puedes ofrecerle a Martín|un viaje para mañana.',
    ),
    '07_Escuchar': ('Todavía puedo ofrecer un viaje|a Martín.',),
    '08_Menos_pan': (
        'Inés · He apartado pan|para quienes ya pagaron.',
        '¿Ves al último de la fila?|A él no le llegará.',
        'Me guardo el adelanto.',
    ),
    '08_Pregunta': (
        'Beltrán · No saques la bolsa todavía,|me dice Inés.',
        'Y llevo un rato con la mano dentro.',
    ),
    '08_Beltran': (
        'Elvira · ¿Qué te pasa, Beltrán?',
        'Beltrán · Tres hogazas para siete.|Si me llevo una entera,',
        '¿a quién de los que tengo detrás|le digo que espere?',
    ),
    '09_Memoria_guardar': ('Guardar copia manual',),
    '09_Memoria_recuperar': ('Recuperar copia manual',),
    '10_Oido': (
        'Beltrán · «Tres hogazas para siete.|Si me llevo una entera,',
        '¿a quién de los que tengo detrás|le digo que espere?»',
    ),
    '11_Aun_hay_salida': ('Todavía puedo ofrecer un viaje|a Martín.',),
}
PACTO = {
    '02_Oferta': (
        'Sol · Cuando el agua se llevó el paso,|adelanté trigo a los que lo repararon.',
        'Van a necesitarlo de nuevo en invierno.',
        '¿Quién se hace cargo del porte?',
    ),
    '03_Deuda': (
        'Sol · «Tu palabra vale por la de Martín.|Los dos sacos quedan libres».',
        'Mi parte está hecha.|El trigo para Inés y el viaje para mí.',
        'Me diste tu palabra.',
    ),
    '04_Cuaderno': ('Cargar los sacos en el corral|del Azogue.',),
    'Viaje_1_cargar_oferta': ('Cargar el saco de la izquierda',),
    'Viaje_1_cargar_fin': (
        'Ajustas la primera cincha. El saco|de la izquierda queda en la mula.',
    ),
    'Viaje_1_entregar_oferta': (
        'Inés · Devuélveme lo que falta|y te adelanto para la recua.',
        'Entregar el saco de la izquierda',
    ),
    'Viaje_1_entregar_fin': (
        'Dejas uno en el puesto.|Queda otro en el corral del Azogue.',
    ),
    '07_Primera_entrega_guardar': ('Guardar copia manual',),
    '07_Primera_entrega_recuperar': ('Recuperar copia manual',),
    '08_Tras_recuperar': ('Saco 1 · horno|Saco 2 · corral',),
    'Viaje_2_cargar_oferta': ('Cargar el saco de la derecha',),
    'Viaje_2_cargar_fin': ('El saco de la derecha queda|bien sujeto a la albarda.',),
    'Viaje_2_entregar_oferta': ('Entregar el saco de la derecha',),
    'Viaje_2_entregar_fin': (
        'Día 2 · Inés recibió el segundo saco.',
        'Ya hay pan y Martín conserva el porte.',
        'Sol aguarda el viaje que le debes.',
    ),
    '10_Ines': (
        'Inés · Las dos hornadas a tiempo.',
        'Toma la hogaza de la punta, Elvira.',
        'El porte de buena paga ya ha salido.|Sol tenía tu palabra antes que yo.',
    ),
    '11_En_la_plaza': ('Confirmar el viaje con Sol.|Escuchar a los vecinos del Trigo.',),
    '12_Junto_a_Sol': (
        'Confirmar el viaje con Sol.',
        'Volver a la Plaza del Trigo|y escuchar a los vecinos.',
    ),
    '13_Turno': (
        'Sol · Tu hermano ya no me debe nada.|Hoy vas tú.',
        'He dejado tu carro listo. Antes de que|baje el sol quiero la carga en camino.',
    ),
    '14_Confirmado': (
        'El carro está apalabrado para ti.|Queda por hacer un viaje para Sol.',
    ),
    '15_El_viaje_que_queda': ('Viaje de Sol confirmado · pendiente',),
}

def tiempo(ms):
    h, resto = divmod(ms, 3600000)
    m, resto = divmod(resto, 60000)
    s, fraccion = divmod(resto, 1000)
    return f'{h:02}:{m:02}:{s:02}.{fraccion:03}'

def repartir(inicio, fin, lineas, fps):
    # Las expresiones cortas necesitan un mínimo de permanencia. Se concede
    # más tiempo a los rótulos más largos, sin llegar a la pulsación siguiente.
    pesos = [max(1.35*fps, len(t)*fps/17) for t in lineas]
    tramo = min(fin-inicio, round(sum(pesos)*1.32))
    cursor = inicio
    for i, t in enumerate(lineas, 1):
        salida = inicio + round(tramo*sum(pesos[:i])/sum(pesos))
        assert cursor < salida <= fin
        yield cursor, salida, t
        cursor = salida

def preparar(registro, ficha):
    assert registro['ruta']==ficha['ruta'] and registro['html']==ficha['html']
    fps = ficha['fps_salida']
    assert registro['fps_salida']==fps and fps==30
    primero, fin = ficha['primero'], ficha['fin_exclusivo']
    assert 0 <= primero < fin <= registro['cuadros'] and fin-primero==ficha['cuadros']
    assert ficha['ruta'] in ('pacto','silencio')
    rotulos = PACTO if ficha['ruta']=='pacto' else SILENCIO
    eventos = {e['nombre']:e for e in registro['eventos']}
    marcas = {(e['nombre'], e['cuadro']) for e in ficha['eventos']}
    cierres = [x[0] for x in registro['entradas'] if x[1] in ('clic','press','diario')]
    resultado = []
    for nombre, lineas in rotulos.items():
        e = eventos[nombre]
        cuadro = e['cuadro']
        if cuadro<primero or cuadro>=fin:
            continue
        assert (nombre, cuadro-primero) in marcas
        siguiente = min([i for i in cierres if i>cuadro]+[fin])
        texto = ' '.join((e['panel']+' '+e['mensaje']).split())
        for a,b,t in repartir(cuadro-primero,siguiente-primero,lineas,fps):
            limpio = t.replace('|',' ')
            hablado = re.match(r'^(Inés|Beltrán|Sol|Elvira) · (.*)$',limpio)
            assert limpio in texto or hablado and all(k in texto for k in hablado.groups()), (nombre,limpio)
            ms = round(1000*a/fps)
            hasta = round(1000*b/fps)
            assert not resultado or resultado[-1]['fin_ms']<=ms
            cps = len(limpio)*1000/(hasta-ms)
            assert 1150 <= hasta-ms <= 6000 and cps <= 21.5, (nombre, limpio, hasta-ms, cps)
            assert len(t.split('|'))<=2 and max(map(len,t.split('|')))<=40, (nombre,t)
            assert all(k not in t for k in '<>&')
            resultado.append(dict(nombre=nombre,desde_ms=ms,fin_ms=hasta,cuadro=a,
                                  cps=round(cps,2),texto=t.replace('|','\n')))
    assert resultado and resultado[-1]['fin_ms']<=round(1000*ficha['cuadros']/fps)
    return resultado

def leer(f):
    return json.loads(f.read_text(encoding='utf-8'))

def sha(f):
    with f.open('rb') as src:
        return hashlib.file_digest(src,'sha256').hexdigest()

def escribir(master, copia, carpeta):
    ficha, entrega = map(lambda f:leer(f.with_suffix('.json')), (master,copia))
    assert sha(master)==ficha['sha256']==entrega['original_sha256']
    assert sha(copia)==entrega['sha256'] and copia.name==entrega['archivo']
    assert ficha['html']==entrega['juego_sha256'] and ficha['cuadros']==entrega['cuadros']
    registro = master.parent/'Recorrido.json'
    assert sha(registro)==ficha['registro']
    rotulos = preparar(leer(registro), ficha)
    cuerpo = ['WEBVTT','',
              'NOTE Lectura de textos en pantalla. Selección de la partida en español.',
              'Conversaciones ficticias sin locución. La pista se puede desactivar.',
              'Vídeo '+copia.name,'SHA-256 '+entrega['sha256'],'']
    for i, r in enumerate(rotulos,1):
        cuerpo.extend([str(i), tiempo(r['desde_ms'])+' --> '+tiempo(r['fin_ms'])+
                      ' line:69% position:29% size:56% align:center',r['texto'],''])
    carpeta.mkdir(exist_ok=True,parents=True)
    archivo = carpeta/(copia.stem+'.es.vtt')
    datos = ('\n'.join(cuerpo)+'\n').encode()
    if archivo.exists():
        assert archivo.read_bytes()==datos
    else:
        with archivo.open('xb') as f:
            f.write(datos)
    paquetes = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','s:0',
        '-show_packets','-show_entries','packet=pts_time,duration_time','-of','json',str(archivo)]))['packets']
    assert len(paquetes)==len(rotulos)
    for p,r in zip(paquetes,rotulos):
        assert round(float(p['pts_time'])*1000)==r['desde_ms']
        assert round(float(p['duration_time'])*1000)==r['fin_ms']-r['desde_ms']
    return dict(archivo=archivo.name,sha256=sha(archivo),video=entrega['sha256'],
                guion=sha(Path(__file__)),rotulos=len(rotulos),paquetes=len(paquetes),
                maxima_lectura_cps=max(k['cps'] for k in rotulos),
                minimo_ms=min(k['fin_ms']-k['desde_ms'] for k in rotulos),
                maximo_ms=max(k['fin_ms']-k['desde_ms'] for k in rotulos))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for opcion in ('master','copia','carpeta'):
        parser.add_argument(opcion,type=Path)
    opt=parser.parse_args()
    print(json.dumps(escribir(opt.master,opt.copia,opt.carpeta),ensure_ascii=False,indent=2))
