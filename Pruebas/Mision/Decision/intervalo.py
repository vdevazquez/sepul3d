"""Elegir imágenes contiguas de una partida ya comprobada."""
def elegir(plan,op):
    fps=plan['fps_salida']
    n=plan['cuadros']
    a,b=0,n
    assert plan['ruta'] in ('silencio','pacto')
    nombre='El_pacto' if plan['ruta']=='pacto' else 'El_silencio'
    if op.piloto:
        nombre='Piloto'
        assert not op.tramo and 3<=op.piloto<=5
        a=plan['cambios'][0]['cuadro']-round(1.5*fps)
        b=a+op.piloto*fps
    elif op.tramo:
        assert plan['ruta']=='pacto','El intervalo de carga requiere una partida de pacto.'
        tiempos={e['nombre']:e['cuadro'] for e in plan['eventos']}
        nombre='La_descarga' if op.tramo=='descarga' else 'El_ultimo_viaje'
        inicio='Viaje_2_entregar_oferta' if op.tramo=='descarga' else 'Viaje_2_cargar_oferta'
        a=tiempos[inicio]-7*fps
        b=tiempos['11_En_la_plaza']+6*fps
        assert tiempos['Viaje_2_ida']<a<tiempos['Viaje_2_entregar_inicio']
        assert tiempos['Viaje_2_entregar_fin']<tiempos['09_Alba']<b<tiempos['13_Turno']
    assert 0<=a<b<=n
    return nombre,a,b

def opciones(p):
    op=p.add_mutually_exclusive_group()
    op.add_argument('--piloto',type=int,choices=[3,4,5],help='Estos segundos en torno a la primera decisión.')
    op.add_argument('--tramo',choices=['descarga','viaje'],help='Desde la llegada al puesto o el regreso al corral hasta la lectura del diario tras entregar el segundo saco.')
