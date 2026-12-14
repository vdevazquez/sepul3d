"""Marcas de navegación de la toma. El primer fotograma de cada hito fija su hora."""
from pathlib import Path
import hashlib

SILENCIO={
    '01_Regreso':'Elvira vuelve al puesto de Inés en la Plaza del Trigo.',
    '02_Puesto':'Cinco hogazas para tres personas.',
    '03_Ines':'Inés recuerda que salieron ocho sacos. Domingo solo contó seis.',
    '04_Las_tres_vias':'En el diario aparecen la queja pública, el pacto y el silencio.',
    '06_Antes_de_elegir':'Elvira abre Descanso y sopesa callar hasta mañana.',
    '07_Amanece':'A la mañana siguiente quedan tres hogazas para siete personas.',
    '08_Menos_pan':'Inés se queda con el adelanto.',
    '08_Junto_al_cantero':'Desde los ojos de Elvira se ve a Beltrán junto al puesto.',
    '08_Beltran':'Beltrán cuenta cómo le afecta la falta de pan.',
    '09_Memoria_guardar':'Elvira guarda una copia y se aleja del puesto.',
    '09_Memoria_recuperada':'La copia recupera el lugar y la mañana.',
    '10_Oido':'El diario conserva las palabras del cantero.',
    '11_Aun_hay_salida':'Queda la posibilidad de volver a hablar con Martín.',
}
PACTO={
    '01_Antes':'Elvira encuentra a Sol en la Plaza de España.',
    '02_Oferta':'Sol propone que Elvira se haga cargo del porte.',
    '03_Deuda':'Elvira firma. Debe un viaje a Sol y todavía tiene que devolver ambos sacos.',
    '05_Ramal':'Elvira toma el ramal de la mula y parte hacia el corral.',
    'Viaje_1_cargar_inicio':'El primer saco pasa del carro a la albarda.',
    'Viaje_1_entregar_inicio':'Inés recibe el primer saco.',
    '07_Primera_entrega_guardar':'Elvira guarda una copia entre entregas y da unos pasos.',
    '08_Tras_recuperar':'Tras recuperar la copia, el diario sitúa el primer saco en el horno y el segundo en el corral.',
    'Viaje_2_cargar_inicio':'Elvira carga el segundo saco en el otro costado de la mula.',
    'Viaje_2_entregar_oferta':'En el puesto de Inés se puede entregar el segundo saco.',
    'Viaje_2_entregar_inicio':'Elvira lleva el segundo saco de la albarda a la mesa.',
    'Viaje_2_entregar_fin':'Se completa la entrega y empieza el segundo día.',
    '09_Alba':'Doce hogazas para dos personas en la Plaza del Trigo.',
    '10_Ines':'Inés tiene listas las dos hornadas.',
    '11_En_la_plaza':'El diario indica a quién buscar para cumplir el pacto.',
    '12_Junto_a_Sol':'De vuelta junto a Sol cambia la indicación del diario.',
    '13_Turno':'Sol ofrece confirmar el turno del viaje pendiente.',
    '14_Confirmado':'Elvira confirma el turno.',
    '15_El_viaje_que_queda':'El viaje sigue pendiente después de la confirmación.',
}

def reloj(cuadro,fps):
    minutos,ms=divmod(round(1000*cuadro/fps),60000)
    segundos,ms=divmod(ms,1000)
    return f'{minutos:02}:{segundos:02}.{ms:03}'

def lecturas(ficha,registro):
    """Conservar el texto del HTML grabado, aun cuando el fragmento empiece a mitad de partida."""
    if registro is None:return []
    assert registro['html']==ficha['html'] and registro['fps_salida']==ficha['fps_salida']
    primero=ficha['primero']
    marcas={(e['nombre'],e['cuadro']) for e in ficha['eventos']}
    paneles=[]
    for e in registro['eventos']:
        cuadro=e['cuadro']-primero
        if e['menu']!='talk' or not 0<=cuadro<ficha['cuadros']:continue
        assert (e['nombre'],cuadro) in marcas
        cabecera,*parrafos,botones=e['panel'].split('\n\n')
        titulo=cabecera.splitlines()[-1]
        if titulo=='Descanso':continue
        if not (parrafos and 'Seguir andando' in botones):continue
        paneles.append((cuadro,titulo,parrafos))
    return paneles

def indice(ficha,copia,destino,registro=None):
    if ficha.get('piloto'):return None
    fps=ficha['fps_salida']
    n=ficha['cuadros']
    pacto=ficha['ruta']=='pacto'
    mensajes=PACTO if pacto else SILENCIO
    instantes=[]
    if ficha.get('tramo')=='descarga':instantes.append((0,'Elvira y la mula llegan al puesto de Inés con el segundo saco.'))
    if ficha.get('tramo')=='viaje':instantes.append((0,'Elvira vuelve al corral en busca del segundo saco.'))
    for evento in ficha['eventos']:
        nombre=evento['nombre']
        if nombre not in mensajes:continue
        if not pacto and not ficha.get('beltran') and nombre in ('08_Junto_al_cantero','08_Beltran','10_Oido'):continue
        cuadro=evento['cuadro']
        assert 0<=cuadro<n
        instantes.append((cuadro,mensajes[nombre]))
    assert instantes[0][0]==0
    assert instantes==sorted(instantes,key=lambda o:o[0])
    lineas=[copia['titulo'],copia['archivo'],'Duración '+reloj(n,fps),'',
        'Marcas de la partida en minutos, segundos y milésimas','']
    for cuadro,mensaje in instantes:
        lineas.append(reloj(cuadro,fps)+'  '+mensaje)
    textos=lecturas(ficha,registro)
    if textos:
        lineas.extend(['','Conversaciones y avisos del corral',
            'Texto de los paneles de juego. Contiene detalles del desenlace.'])
        for cuadro,titulo,parrafos in textos:
            lineas.extend(['',reloj(cuadro,fps)+'  '+titulo,*parrafos])
    lineas.extend(['','Controles predeterminados del juego','',
        'W, A, S y D para caminar. Arrastra el ratón para mirar y usa la rueda para acercar la cámara.',
        'V alterna la vista. E permite interactuar y Esc cierra el panel abierto.',
        'J abre el diario, M el mapa, T el descanso y H los ajustes y las partidas.',
        'R permite tomar o soltar el ramal junto a la mula.',
        'Durante un traslado, Esc cancela el movimiento y devuelve el saco a su origen.',''])
    if pacto:
        lineas.extend(['La marcha entre destinos está guiada por el juego.',
            'El aviso «Fin del recorrido» indica que Elvira ha llegado al final de un trayecto. La misión continúa.'])
    else:
        lineas.append('Desde el regreso al puesto se emplean el teclado y el ratón.')
    lineas.extend(['Se muestran acciones del prototipo Three.js a paso fijo. La velocidad del vídeo es independiente del rendimiento real.',
        'Las conversaciones y la disputa son ficticias. La reconstrucción del pueblo sigue en estudio.',
        'Créditos en '+copia['atribucion']['archivo']+' y en los metadatos de la película.',
        'SHA-256 del MP4',''+copia['sha256'],''])
    datos='\n'.join(lineas).encode('utf-8')
    destino=Path(destino)
    with destino.open('xb') as f:f.write(datos)
    return dict(archivo=destino.name,sha256=hashlib.sha256(datos).hexdigest(),
        paneles=[dict(cuadro=i,hora=reloj(i,fps),titulo=t) for i,t,_ in textos],
        horas=[dict(cuadro=i,hora=reloj(i,fps)) for i,_ in instantes])
