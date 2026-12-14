"""Comprobación local de entrega. Python y NumPy. Las rutas parten de Sepulveda."""
from pathlib import Path
from collections import Counter
import csv, hashlib, json, re, struct, math, sys, subprocess

root = Path(__file__).resolve().parent
proyecto = root.parents[1]
original = proyecto/'BaseOriginal'

def nombre(p):
    return p.relative_to(proyecto).as_posix()

def leer(p):
    return json.loads((root/p).read_text(encoding='utf-8'))

def tabla(p):
    with (root/p).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter=';'))

def sha(p):
    with (root/p).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def archivo(p):
    p = root/p
    return {'ruta':nombre(p),'sha256':sha(p),'bytes':p.stat().st_size}

def comprobar():
    if not __debug__:
        raise RuntimeError('Ejecutar Python sin la opción de optimización')
    visor = leer('control_blender.json')
    assert sha(original/'Base_Sepulveda/Sepulveda.blend') == sha('Copia.blend') == visor['copia_sha256']
    assert sha(original/'Mapa_Sepulveda.html') == visor['visor_sha256']
    frentes = tabla('Frentes.csv')
    tomas = tabla('Tomas.csv')
    ids = {x['id'] for x in frentes}
    reg = leer('registro.json')
    assert len(frentes) == len(ids) == reg['frentes_candidatos']
    assert len(tabla('Tramos_DGC.csv')) == reg['aristas']
    assert Counter(r['estado'] for r in frentes) == Counter(reg['estados'])
    assert len(tomas) == reg['tomas_prioritarias']
    assert {r['id'] for r in tomas} <= ids
    vis = leer('control_visibilidad.json')
    vistas = tabla('Visibilidad.csv')
    opticas = leer('Opticas.json')
    directa = tabla('Camaras.csv')
    assert len(opticas) == vis['camaras_perspectiva']
    assert {v['camara'] for v in vistas} <= opticas.keys()
    assert {r['id'] for r in frentes if r['estado']=='aproximado'} <= {v['id'] for v in vistas}
    assert len({v['id']for v in vistas}) == vis['con_dos_o_mas_puntos_en_vista']
    assert len(directa) == 16
    for r in directa:
        v = opticas[r['camara'].partition(' · ')[0]]
        assert abs(v['altura_m']-1.65)<.001 and abs(v['focal_mm']-26)<.001
        assert all(abs(a-float(r[k]))<.001 for a,k in zip(v['xyz'],'XYZ'))
    for code in set(opticas) | {'C17'}:
        with (root/'Capturas'/f'Piloto_{code}.png').open('rb') as f:
            data=f.read(24)
        assert data[:8]==b'\x89PNG\r\n\x1a\n'
        w,h=struct.unpack_from('>II',data,16)
        assert w*h>100000 and (code!='C48' or (w,h)==(960,1280))
        if code=='C76':assert (w,h)==(1280,721)
    c76=leer('control_C76.json')
    assert c76['sha256_optica']==sha(root.parent/'Trigo/Firme/Optica.json')
    assert c76['error_conversion_max_px']<.02 and len(c76['controles'])>=4
    t01=leer('control_T01.json')
    for f,d in t01['archivos'].items():
        assert d==sha(root.parent/'Trigo/Firme'/f)
    assert t01['ancla']['error_m']<1e-5 and t01['error_uv_max_px']<.002
    assert t01['piezas_apoyadas']==33
    plaza=leer('control_P01_P05.json')
    for f,d in plaza['archivos'].items():
        assert d==sha(root.parent/'Plaza'/f)
    for k,periodo in [('P01',[3.84,3.84]),('P05',[3.6,3.52])]:
        assert plaza[k]['repeticion_en_m']==periodo and plaza[k]['error_uv_max_px']<.002
    assert plaza['relieve_m']==.0075 and plaza['empaquetados']=={'Color':'sRGB','Rugosidad':'Non-Color','Altura':'Non-Color'}
    control = leer('control_atlas.json')
    assert not control['errores'] and control['camaras']==control['galeria']==len(opticas)
    assert control['con_vista']==vis['con_dos_o_mas_puntos_en_vista']
    terreno = leer('control_terreno.json')
    from recortes import stairs
    piezas = {k:p.relative_to(root.parent) for k,p in stairs.items()}
    assert set(piezas)=={'0817','0584','0530','desembarco','pretil','0551','perfil_2','0583','0591','fueros','levante','encaje','0571','0556','0762'}
    assert set(control['recortes'])==set(piezas)
    for k,p in piezas.items():
        assert sha(root.parent/p)==terreno['pie_'+k]['sha256'],k
    pie18=terreno['pie_0762']
    assert [pie18[k]for k in ('celdas_excluidas','vertices_reutilizados','vertices_añadidos','triangulos','actualizados_solo_interiores','area_horizontal_m2')]==[62,84,202,528,32,15.5]
    assert 0<pie18['intervalo_diferencias_m'][0]<pie18['intervalo_diferencias_m'][1]<.519
    assert pie18['minimo_componente_Z_normalizada']>.32
    assert sha(root.parent/'Nube/suelo2025.json')==terreno['sha256_suelo_2025']
    assert sha(root.parent/'Nube/Borde.json')==terreno['rotura_barbacana']['sha256_borde']
    for i in ['0566','0585']:
        assert sha(root.parent/'Nube'/f'bajo{i}.json')==terreno['presentacion_'+i]['sha256']
    glb = leer('control_glb.json')
    from recortes import apoyo0583,apoyos_vigentes
    assert sha(apoyo0583)==glb['Casco']['apoyo_0583_sha256']
    assert apoyos_vigentes()['583']==76.16
    assert not leer('control_montaje.json')['apoyo_neutro_corregido']['incidencias']
    for k,v in glb.items():
        if k=='Casco':
            p=root/'Techos/Casco_2025.glb'
        else:
            from variantes import fuente
            p=fuente(k).with_suffix('.glb')
            base={'Merlones':root.parent/'Precision/Paso591/Merlones','Fueros':root.parent/'Precision/Fueros'}.get(k,p.parent)
            assert (base/p.name).with_suffix('.blend').is_file() and p.with_suffix('.json').is_file()
            assert sha(base/p.name)==sha(p)
        assert sha(p)==v['sha256_glb'],k
    assert glb['Casco']['partes_reemplazadas']+glb['Casco']['piezas_neutras_restantes']+len(glb['Casco']['ids_con_sustitucion_singular'])==visor['partes']
    presencia = leer('Presencia/control.json')
    for k,p in {'tomas':proyecto/presencia['tomas'],'glb_control':'control_glb.json',
                'terreno_control':'control_terreno.json','frentes':'Frentes.csv'}.items():
        assert sha(p)==presencia['sha256_'+k],k
    assert {v['id']for v in tomas}<={v['id'] for v in tabla('Presencia/Primer_tramo.csv')}
    sectores=leer('Presencia/Sectores.json')
    for k,p in {'perfiles':'Perfiles.csv','glb_control':'control_glb.json',
               'terreno_control':'control_terreno.json','frentes':'Frentes.csv'}.items():
        assert sha(p)==sectores['sha256_'+k],k
    assert sectores['triangulos']==presencia['triangulos_procesados']
    toma_sectores=tabla('Presencia/Sectores_camaras.csv')
    muestras=tabla('Presencia/Sectores_muestras.csv')
    assert sectores['vistas']==len(toma_sectores)==len({r['vista']for r in toma_sectores})
    assert Counter(r['via']for r in toma_sectores)==Counter({k:v['vistas']for k,v in sectores['rutas'].items()})
    assert len(muestras)==sectores['pares_vista_arista']
    assert len({r['id']for r in muestras})==sectores['aristas_distintas']
    assert {r['id']for r in muestras}<={r['id']for r in tabla('Tramos_DGC.csv')}
    assert {r['vista']for r in muestras}<={r['vista']for r in toma_sectores}
    assert {(r['via'],r['id']) for r in muestras}=={(r['via'],r['id']) for r in tabla('Presencia/Sectores.csv')}
    ensayos=leer('Planeamiento/Prueba_lector.json')
    assert len(ensayos)>=3 and not any(q['errores']or q['enlaces_pendientes']or q['peticiones_externas']for q in ensayos)
    claves={r['clave']for r in tabla('Planeamiento/Fuentes.csv')}
    assert all(set(r['claves_fuentes'].split())<=claves for r in tabla('Planeamiento/Contraste.csv'))
    assert sha('Planeamiento/Faldon_537.json')==leer('Planeamiento/Pulsos_537.json')['sha256_faldon']
    assert sha(root.parent/'Subida/formas_teatro.json')==leer('Planeamiento/Control_537.json')['entrada_SHA256']['forma_535']
    assert glb['Ala537']['partes_sustituidas']==[537]
    assert glb['Ala537']['sha256_glb']==leer('Ala537_ensayo.json')['sha256_glb']
    assert not any(i['sin_impacto']or i['encuentros_sobre_3cm'] for i in leer('control_montaje.json')['apoyo_detalle']['Ala537'])
    for lote in ['B1','B6']:
        informe=leer(f'Planeamiento/Verificacion_{lote}.json')
        assert informe['sha256_control']==sha('Barbacana/Control.glb')
        assert informe['sha256_candidata']==sha('Planeamiento/Barbacana'+lote[1:]+'.glb')
        if lote=='B1':assert informe['sha256_candidata']==sha('Barbacana/Nueve/Control/Barbacana.glb')
    montaje=leer('control_montaje.json')
    portales=leer('Portales/Control.json')
    for k,digest in portales['huellas'].items():
        base={'Censo.csv':root/'Portales','Direcciones.csv':root.parent/'Referencias',
              'Enlace_direcciones.csv':root.parent/'Subida'}.get(k,root)
        assert digest==sha(base/k),k
    for marca in portales['marcas']:
        assert sha(root.parent/marca['archivo'])==marca['sha256']
    assert len(portales['marcas'])==8
    assert len(tabla('Portales/Censo.csv'))==sum(portales['relacion'].values())
    def comprobar_huellas(rel,base,especiales=None):
        datos=leer(rel)
        for k,digest in datos['sha256'].items():
            archivo_actual=(especiales or {}).get(k,base/k)
            assert sha(archivo_actual)==digest,(rel,k)
        return datos
    t02=montaje['T02']
    for k,digest in t02['archivos'].items():
        assert digest==sha(root.parent/'Referencias/Pavimentos'/k),k
    assert t02['error_uv_max_px']<.002 and t02['bucles_uv']==3*t02['triangulos']
    assert abs(t02['desarrollo_m2']-t02['malla_xy_m2'])<.0001
    assert 'T02' not in montaje['calzadas']
    calzada=comprobar_huellas('control_miradas_calzada.json',root)
    assert set(calzada['vistas'])=={f'C{i}'for i in range(110,114)}
    for k,toma in calzada['vistas'].items():
        assert math.dist(toma['origen_m'],opticas[k]['xyz'])<.00001
        assert toma['fraccion_ponderada_alfa']>.20 and toma['alfa_centro']>.99
        assert toma['rayos']==2304
        assert toma['objeto']==next(m['primer_impacto']for m in montaje['composiciones']if m['camara']==opticas[k]['nombre'])
    firmes=root/'Calzadas'
    pares=comprobar_huellas(firmes/'Vistas.json',root)
    rayos=leer(firmes/'Rayos.json')
    lector_firme=comprobar_huellas(firmes/'Prueba_lector.json',firmes)
    assert not lector_firme['fallos']and not lector_firme['peticiones_externas']
    assert len(lector_firme['interfaz'])==4 and all(len(q['pares'])==4 for q in lector_firme['interfaz'])
    reabierto=comprobar_huellas(firmes/'Reapertura.json',firmes)
    assert reabierto['estudio']==sha('Estudio_Sepulveda.blend')
    assert reabierto['base']==pares['base']['Estudio_Sepulveda.blend']
    assert set(rayos['vistas'])==set(pares['vistas'])==set(calzada['vistas'])==set(reabierto['camaras'])
    for zona in ('T02','BA01'):
        origen=leer(firmes/('Control_'+zona+'.json'))
        assert origen['control']==montaje[zona] and origen['base']==origen['escena']==reabierto['base']
        assert all(origen[q]==reabierto[q]for q in ('mallas','camaras'))
    for k,toma in pares['vistas'].items():
        puntos=rayos['vistas'][k]
        assert toma['celdas']==calzada['vistas'][k]['primer_impacto']==len(puntos)
        assert len({int(t[0])for t in puntos})==len(puntos)
        assert all(0<=t[0]<2304 and -.001<t[6]<1.001 for t in puntos)
        assert toma['opacas']==sum(t[6]>.999 for t in puntos)
        assert toma['error_reproyeccion_max_px']<.03 and toma['error_interpolacion_max_m']<(.00001 if k=='C110'else .008)
        for lado in ('A','B'):
            registro=toma[lado]
            assert registro['muestras']==8 and registro['tamano_px']==[936,526]
            assert registro['sha256']==sha(firmes/'Vistas'/registro['captura'])
    reg_optico=comprobar_huellas('Portales/Revision/Control.json',root,
        {k:root/'Portales/Revision'/k for k in ('Previas.json','Alturas_previas.json')})
    assert set(reg_optico['calibradas_conservadas'])=={'C48','C76'}
    frondas=comprobar_huellas('Portales/Revision/Frondas.json',root)
    ejes=leer(root.parent/'Subida/Ladera/Eje_copas.json')
    for k,v in frondas['camaras'].items():
        assert abs(v['completo']['distancia_m']-reg_optico['vistas'][k]['vigente']['centro']['distancia_m'])<.0002
        if not ejes[k]:
            assert v['completo']==v['sin_hojas']
            continue
        inter,=ejes[k]
        assert inter['alfa']==0 and not inter['visible']
        assert v['completo']['indice']==inter['cara'] and v['completo']['objeto']==inter['coleccion']+' · '+inter['malla']
        assert math.dist(v['completo']['impacto_m'],inter['punto'])<.00002
        assert 'Eulogio_ensayo' in v['sin_hojas']['objeto'] and abs(v['sin_hojas']['distancia_m']-32.92826)<.00002

    assert {a['id'] for a in reg_optico['caminables']}==set(opticas)-{'C48','C76'}
    assert all(abs(c['altura_comprobada_m']-1.65)<.001 for c in reg_optico['caminables'])
    assert not any(v['vigente']['impactos_antes_de_25cm'] for v in reg_optico['vistas'].values())
    assert all(v['vigente']['centro']['distancia_m']>1 for v in reg_optico['vistas'].values())
    traza=leer('Barbacana/Muro/Continuidad/Lectura.json')
    assert traza['sha256_paramento']==sha('Barbacana/Muro/paramento.js')
    for k,lote in traza['lotes'].items():
        assert lote['sha256_glb']==glb[k]['sha256_glb'] and lote['error_metrico_mm']<.004,k
    papelera=leer('Barbacana/Muro/Papelera.json')
    for k,digest in papelera['ficheros_de_colision'].items():
        assert sha(root.parent/k)==digest,k
    for k,sector in montaje['calzadas'].items():
        ref={'losa_clara':'Losa','adoquin_plaza':'Plaza','adoquin_azogue':'Azogue'}[sector['tipo']]
        b=root.parent/'Luz/Calzadas'
        ficha=leer(b/(ref+'.json'))
        assert sector['mapas']==[sha(b/ficha['imagen_'+t])for t in ('color','altura')]
        assert sector['error_uv_max_px']<.002 and sector['periodo_m']==ficha['periodo']
        assert sector['banda']==(k=='LF01')
    for k in ['LF02','BA01','BA02']:
        sector=montaje[k]
        cartografia=root.parent/('Precision/Fueros'if k=='LF02'else'Calzada')
        materiales=root.parent/('Calzada/Adoquin'if k=='BA01'else'Precision/Fueros/Tono')
        if k=='BA01':
            banda=sector['desarrollo']
            assert sector['sha256_hiladas']==sha(materiales/'Hiladas.json')
            assert leer(materiales/'Hiladas.json')['secciones_sha256']==sha(cartografia/'Secciones.csv')
            assert banda['caras_invertidas']==0 and banda['error_inverso_m'][-1]<.00001
            assert banda['error_centro_max_m']<.004 and banda['periodo_m']==2.16
            assert banda['triangulos']==sector['triangulos'] and banda['vertices']==sector['vertices']
            assert abs(banda['planta_m2']-leer(cartografia/'BA01.json')['superficie_m2'])<.001
        assert sector['error_uv_max_px']<.002 and sector['error_rgba_max']<1e-6
        assert sector['sha256'][k+'.json']==sha(cartografia/(k+'.json'))
        assert sector['sha256']['Texturas.json']==sha(materiales/'Texturas.json')
        assert sector['sha256']['mezcla.js']==sha(proyecto/'PrototipoWeb/mezcla.js')
        for textura,digest in sector['mapas'].items():
            assert digest==sha(materiales/(textura.title()+'.png'))
    estudio=leer('Bajada/Anclajes/Control.json')
    assert estudio['propuesta_y_activa_mismos_triangulos'] and len(estudio['anclajes'])==3
    for k,digest in estudio['sha256'].items():
        assert digest==sha((root if (root/k).is_file()else root/'Bajada/Anclajes')/k),k
    comprobar_huellas('Portales/Testero/Medidas.json',proyecto)
    ladera=root/'Portales/Ladera'
    diagnostico=comprobar_huellas('Portales/Ladera/Contraste.json',proyecto)
    assert diagnostico['nodos_comunes_con_otra_prueba_0490']==0
    assert not any(v['cambios_superficie'] for v in diagnostico['apoyos_2025'].values())
    lector=comprobar_huellas('Portales/Ladera/Control_lector.json',ladera)
    for prueba in lector['ventanas']:
        assert prueba['secciones']==101 and prueba['sha256']==sha(ladera/prueba['captura'])
    # La exposición fotográfica de H05 es un control histórico de esa escena exacta.
    # C91P, su versión estrecha y los dos pares de Testero permanecen archivados.
    archivo_h05='Portales/Revision/H05.json'
    assert sha(archivo_h05)=='d46719382e0e3bb88207b0e2250ab2674128b3a355d78eac899954f3b3d3d4de'
    h05=leer(archivo_h05)
    for k,h in h05['archivos'].items():assert sha(k)==h,k
    for k,nombre_datos in [('C91P', 'Nodos_prueba'),('C91P_Estrecha','Nodos_estrecha')]:
        ref=root.parent/'Referencias/Entrada/Segunda'
        toma=leer(ref/(k+'.json'))
        assert toma['escena_sha256']==h05['montaje']['sha256']
        assert toma['esquina_sha256']==sha(ladera/(nombre_datos+'.json'))
        assert all(sha(ref/n)==h for n,h in toma['archivos'].items())

    def verificar_render(local,nombre,subcarpeta=''):
        d=root/local
        estado=leer(d/nombre)
        if 'sha256_montaje'in estado:
            firma=h05['control_glb']['sha256']if local=='Portales/Testero' else sha('control_glb.json')
            assert estado['sha256_montaje']==firma
        for r in estado['tomas']:
            assert sha(d/subcarpeta/r['archivo'])==r['sha256'],r['archivo']
    verificar_render('Bajada/Anclajes','Encuadre.json')
    for v in ('A','B'):verificar_render('Portales/Testero','Encuadres_'+v+'.json','Vistas')
    carpeta='Portales/Soportales/'
    for k in ['Pilares','Luces','Pasos19','Largos19']:
        comprobar_huellas(carpeta+k+'.json',root.parent/'Referencias',{
          'volumenes':original/'Base_Sepulveda/Volumenes_Catastro.json',
          'suelo':root.parent/'Nube/suelo2025.json','contornos':proyecto/'PrototipoWeb/contornos.json'})
    for serie in ['Pasos19','Largos19']:
        prueba=leer(carpeta+serie+'.json')
        assert {'motor.js','viraje.js','distancia.js','../Arte/Referencias/Sur18/techo.js'}<=prueba['huellas'].keys()
        for k,h in prueba['huellas'].items():assert sha(proyecto/'PrototipoWeb'/k)==h,(serie,k)
        assert not any(prueba['totales'][k] for k in ('invasiones','choques_camara','ocultos'))
    pie18=comprobar_huellas(carpeta+'Umbral18.json',root/carpeta)
    assert pie18['muestras']==4*pie18['triangulos']==2112
    assert pie18['error_max_m']<1.e-6 and pie18['error_respecto_a_165_cm_m']<.000015
    assert pie18['xyz']==opticas['C114']['xyz'] and 'Sur18_ensayo' in pie18['primer_impacto']
    visor19=leer(carpeta+'Visibilidad.json')
    comprobar_huellas(carpeta+'Visibilidad.json',root/carpeta,{
        'control_glb.json':root/'control_glb.json','Perfiles.csv':root/'Perfiles.csv',
        'control_terreno.json':root/'control_terreno.json',
        'tomas.json':proyecto/'Pruebas/Web/Lectura'/visor19['origen']/'tomas.json'})
    plano=int(re.search(r'export const PLANO=(\d+)',(proyecto/'PrototipoWeb/continuidad.js').read_text(encoding='utf8'))[1])
    soportal_actual=[k+'_'+str(plano)for k in ('Guardados','Extremos','Sueltos','Testera')]
    for k in soportal_actual:
        prueba=comprobar_huellas(carpeta+k+'.json',proyecto/'PrototipoWeb')
        assert prueba['plano']==plano
        if 'totales'in prueba:
            assert not any(prueba['totales'][campo] for campo in ('invade','pared','pareja','contacto','tenso',
                'pared_hilo','sobre_escalera','animal','reabrir','mision','perdida','excepcion'))
    panel=leer(carpeta+'Control_panel.json')
    assert panel['sha256']==sha(carpeta+'Comparar.html')
    assert all(t['imagenes']==4 and t['selecciones']==12 for t in panel['ventanas'])
    es01=leer('control_ES01.json')
    for k,digest in es01['archivos'].items():
        assert digest==sha(root.parent/'Subida/Frentes/Bordes/Pavimento'/k)
    assert es01['error_uv_max_px']<.002 and es01['mascara_sha256']==sha(root.parent/'Subida/firme.json')
    assert es01['relieve_m']==.018 and es01['bucles_uv']==3*es01['triangulos']
    for k,digest in montaje['jardin']['sha256'].items():
        assert digest==sha(root.parent/'Precision/Paso591'/k)
    assert montaje['jardin']['UV_max_px']<.002 and 'Jardin' not in glb
    j01=leer('Jardin/Texturas.json')
    for k in ['Color','Altura']:
        assert j01[k.lower()]==sha(root/'Jardin'/(k+'.png'))
    for k,digest in montaje['barbacana']['mapas'].items():
        assert digest==sha(root/'Barbacana/Muro'/k)
    assert montaje['barbacana']['caras']==324 and montaje['barbacana']['error_uv_max_px']<.002
    union=leer('Barbacana/Muro/Union.json')
    assert union['apoyo']['malla_m'][0]>.075 and union['techo']['malla_m'][1]<-.299
    assert union['fuentes']['Borde.json']==sha(root.parent/'Nube/Borde.json')
    assert union['fuentes']['Merlones_ensayo.glb']==glb['Merlones']['sha256_glb']
    junta=leer('Barbacana/Nueve/Junta.json')
    for k,digest in junta['sha256'].items():
        assert digest==sha(root.parent/('Precision/Barbacana' if k=='roturas.json'else'Nube')/k)
    assert junta['contacto']['z_min_max_m'][0]>76.87 and junta['contacto']['inclinacion_minima_grados']>63
    visuales=leer('Barbacana/Nueve/Cambio.json')
    assert visuales['resumen']['casi_coplanares']==0 and visuales['resumen']['minimo_frontal_mm']>7
    for n in ('Barbacana','Remate'):
        h=glb[n]['sha256_glb']
        assert visuales['B'][n+'_estudio.glb']==h==sha('Barbacana/Nueve/'+n+'_estudio.glb')
        assert union['mallas_de_estudio'][n]['sha256']==h
        assert visuales['A'][n+'.glb']==sha('Barbacana/Nueve/Control/'+n+'.glb')
    assert {f'C{i}' for i in range(86,90)}<=set(opticas)
    enrasada=montaje['acabado_mamposteria']
    assert Counter(m['mapa']for m in enrasada.values())==Counter(Caliza=3,Torreones=1,Regidor=1,Enrasada=3+sum(('Fueros_ensayo · ' in k or 'Ladera_ensayo · ' in k or 'Alfonso_ensayo · ' in k or 'Curva_ensayo · ' in k) for k in enrasada),Muro=2)
    for m in enrasada.values():
        if m['mapa']in ('Torreones','Regidor'):
            assert m['sha256']==[sha(root/'Castillo/Materiales'/m['mapa']/(k+'.png'))for k in ['Color','Altura']]
        elif m['mapa']=='Muro':
            assert m['sha256']==[sha(root/'Barbacana/Muro'/(k+'.png'))for k in ['Color','Altura']]
        else:assert m['sha256']==[sha(root.parent/'Luz/Caliza'/(m['mapa']+'_'+k+'.png')) for k in ['Color','Altura']]
    assert glb['Cierre']['partes_sustituidas']==[]
    # G es el antecedente con el vano y los cables de 0542. E sustituye solo el remate.
    mirada=root/'Castillo'/'Mirada'
    corona=mirada/'Corona'
    propuesta=sha(corona/'Reloj_E.glb')
    portal=mirada.parent/'Portal1'
    mod=leer(portal/'Contraste.json')
    principal=glb['Castillo']['sha256_glb']
    fabrica=mirada.parent/'Materiales'
    acabado=leer(fabrica/'Fabrica.json')
    revision=leer(fabrica/'Contraste.json')
    carpinteria=mirada.parent/'Carpinteria'
    portada=leer(carpinteria/'Portada.json')
    control_fachada=leer(carpinteria/'Malla.json')
    vigente=leer('Castillo_ensayo.json')
    assert principal==vigente['sha256_glb']==portada['sha256_glb']==control_fachada['modelo']==sha(carpinteria/'Portada.glb')
    assert not vigente['tendidos_opcionales'] and principal!=sha(carpinteria/'Tendidos/Tendido.glb')
    assert vigente['carpinteria']=='Castillo/Carpinteria/Portada.json'
    assert vigente['malla']==portada['malla'] and vigente['malla']['primitivas']==glb['Castillo']['primitivas']==10
    assert portada['malla']['triangulos']==glb['Castillo']['triangulos']==64676
    assert vigente['sha256_fabrica']==control_fachada['antecedente']==portada['antecedente']
    assert portada['antecedente']==acabado['sha256_glb']==revision['fabrica']==sha(fabrica/'Fabrica.glb')
    assert sum(control_fachada['intactos'].values())==59968 and control_fachada['intactos']['Metal']==6948
    assert control_fachada['error_caja_madera_m']<.000015
    assert len(control_fachada['bandas'])==6 and all(q['error_caja_m']<.00006 for q in control_fachada['bandas'])
    assert all(q['area_uv_sobre_malla'][0]>.997 and q['area_uv_sobre_malla'][1]<1.003 for q in control_fachada['bandas'])
    assert leer(carpinteria/'Vistas.json')['opticas']['C108']==opticas['C108']
    subprocess.run([sys.executable,'-B',str(carpinteria/'vigencia.py')],check=True)
    assert acabado['portal']==revision['portal']==mod['sha256_glb']==sha(portal/'Casa_del_Regidor.glb')
    assert acabado['sha256_blend']==sha(fabrica/'Fabrica.blend')
    assert acabado['malla']['triangulos']==revision['total']==62368
    assert acabado['malla']['primitivas']==10 and acabado['bloques_0540']==354
    assert sum(acabado['molduras'].values())==116
    assert not any(t['altas'] or t['bajas']for t in revision['triangulos'].values())
    escala=revision['desarrollo']['Sillería']['escala_lineal_molduras']
    assert escala[0]>.988 and escala[-1]<1.001
    for f,h in acabado['sha256_fuentes'].items():assert h==sha(fabrica/f)
    inf=comprobar_huellas(fabrica/'Lectura.json',fabrica)
    assert inf['primitivas']==10 and inf['triangulos']==revision['total']
    for m,det in acabado['mapas'].items():
        carpeta=fabrica/det['directorio']
        mapa=comprobar_huellas(carpeta/'Mapas.json',carpeta)
        assert det['sha256_ficha']==sha(carpeta/'Mapas.json')==revision['desarrollo'][m]['sha256_ficha']
        for f,h in mapa['entradas'].items():assert h==sha(fabrica/f)
        assert revision['desarrollo'][m]['error_uv_max_px']<.001
        modelo=inf['materiales'][det['nombre']]
        assert modelo['texeles_desde_arriba']==mapa['texeles_desde_arriba']
        assert modelo['error_matriz_px']==0 and modelo['diferencia_color_lineal']<1.e-6
        ligera=modelo['ligera']
        assert all(ligera[q]['correlacion']>.90 for q in ('color','altura'))
        assert 4*sum(ligera[q]['memoria_bytes']for q in ('color','altura'))==modelo['memoria_bytes']
    normales=leer(fabrica/'Normales.json')
    assert normales['script']==sha(fabrica/'normales.py')
    for k,t in normales['mapas'].items():
        assert t['ficha']==sha(fabrica/k/'Mapas.json') and t['altura']==sha(fabrica/k/'Altura.png')
        assert t['z_nula']==0 and t['z_reconstruida_minima']>0 and t['error_grados'][-1]<2.
    lector=comprobar_huellas(fabrica/'Prueba_lector.json',fabrica)
    assert not lector['fallos']and not lector['peticiones_externas']
    assert len(lector['interfaz'])==4 and all(len(q['pares'])==6 for q in lector['interfaz'])
    anota=comprobar_huellas(fabrica/'Hiladas.json',root.parent)
    obs=comprobar_huellas(fabrica/'Observacion.json',root.parent)
    assert anota['original']==obs['fotos']['regidor']['sha256']
    assert sum(len(g['muestras'])for f in obs['fotos'].values()for g in f['paños'].values())==26
    for k,f in obs['fotos'].items():
        assert f['sha256']==leer(portal/'Lectura.json')['fotos'][k]['original_sha256']
    vistas_par=comprobar_huellas(fabrica/'Vistas.json',root)
    assert vistas_par['opticas']=={k:opticas[k]for k in ('C108','C100')}
    a,b=(vistas_par['lotes'][v]for v in ('A','B'))
    assert a['modelo']==sha(portal/'Casa_del_Regidor.blend') and b['modelo']==acabado['sha256_blend']
    assert all(a[t]==b[t]for t in ('muestras','semilla','entorno'))
    assert set(a['vistas'])==set(b['vistas'])=={'Baja','Altas','Central','Derecho','C108','C100'}
    for t,u in a['vistas'].items():
        assert all(u[f]==b['vistas'][t][f]for f in ('xyz','mira','giro','focal_mm','ancho_m','tamano_px'))
        for v in (u,b['vistas'][t]):assert v['sha256']==sha(fabrica/'Vistas'/v['captura'])
    medidas=leer(fabrica/'Medidas.json')
    for k,f in [('observacion','Observacion.json'),('vistas','Vistas.json'),('contraste','Contraste.json'),('script','medidas.py')]:
        assert medidas['entradas'][k]==sha(fabrica/f)
    assert medidas['medianas']['fotografia']==obs['medianas']
    for cuerpo in ('0540','torreones'):
        for atributo in ('contraste_3cm','contraste_8cm','luma_mediana'):
            assert medidas['resumen']['B'][cuerpo][atributo]<medidas['resumen']['A'][cuerpo][atributo]
    perspectiva=comprobar_huellas(fabrica/'Perspectiva/Optica.json',fabrica)
    doble_luz=comprobar_huellas(fabrica/'Perspectiva/Medidas.json',fabrica)
    assert set(doble_luz['grupos'])=={'torreon_central','torreon_derecho'}
    aparejo=comprobar_huellas(fabrica/'Perspectiva/Aparejo.json',fabrica)
    assert set(aparejo['series'])==set(aparejo['medianas'])=={'regidor','castillo','Octubre_A','Octubre_B','Febrero_A','Febrero_B'}
    for codigo,serie in aparejo['series'].items():
        assert {k:len(v)for k,v in serie.items()}==dict(torreon_central=2,torreon_derecho=1)
        for grupo,ventanas in serie.items():
            for ventana in ventanas:
                por=ventana['por_umbral']
                assert por['60']['oscuro']<=por['70']['oscuro']<=por['80']['oscuro']
                assert all(0<=valor<=1 for t in por.values()for valor in t.values())
    assert len(perspectiva['tomas'])==8
    for grupo in doble_luz['grupos']:
        for estacion in ('Octubre','Febrero'):
            pareja=[]
            for variante in ('A','B'):
                k=grupo+'_'+estacion+'_'+variante
                toma=perspectiva['tomas'][k]
                assert toma['sha256']==sha(fabrica/'Perspectiva'/(k+'.png'))
                assert toma['error_max_px']<.01 and all(t['mamposteria']==t['rayos']for t in toma['muestras'])
                pareja.append(toma)
            assert all(pareja[0][q]==pareja[1][q]for q in ('caja_px','sol','energia','muestras','focal_mm','descentrado'))
    assert mod['sha256_e']==propuesta
    assert mod['diferencias']['altas']==dict(cuatro=72,uno=64,inscripcion=1788,calle=604)
    assert mod['diferencias']['eliminados']==dict(cuatro=36,uno=0,inscripcion=0,calle=0)
    assert sum(t['antes']-t['retirados']for t in mod['materiales'].values())==59840
    assert mod['calidad_altas']['coseno_min_normal']>.999
    assert all(len(q)==4 for q in mod['cortes_IIII_en_m'].values())
    lect=comprobar_huellas(portal/'Lectura.json',root.parent)
    assert leer(portal/'Esfera.json')['sha256_lectura']==sha(portal/'Lectura.json')
    ficha=leer('Castillo_ensayo.json')['placa']
    placa=next(q for q in portales['marcas'] if (q['via'],q['numero'])==('PZ ESPAÑA','1'))
    assert placa['frente_placa']==ficha['arista']=='F0540-00-010'
    assert math.dist(placa['centro_XYZ_plan_m'],ficha['centro_xyz_m'])<.00001
    serie=leer(portal/'Vistas.json')
    assert serie['suelo']==sha(root.parent/'Nube/suelo2025.json')
    for letra,malla in [('A',corona/'Reloj_E.blend'),('B',portal/'Casa_del_Regidor.blend')]:
        lote=serie['lotes'][letra]
        assert lote['modelo']==sha(malla)
        assert set(lote['vistas'])=={'Uno','Calle','Inscripcion','Horas','Portada'}
        for nombre_toma,prueba in lote['vistas'].items():
            assert prueba['sha256']==sha(portal/'Vistas'/prueba['captura'])
            assert all(prueba[k]==serie['lotes']['A']['vistas'][nombre_toma][k]for k in ('xyz','mira','focal_mm','giro','tamano_px'))
    assert {('F0540-00-010','C108'),('F0542-00-029','C109')}<={(r['id'],r['camara'])for r in vistas}
    prismas=leer('Portales/Revision/Prismas.json')['lotes']
    assert {k:d['prismas']for k,d in prismas.items()}==dict(Margen=43,Curva=14,Peana=1)
    for k,d in prismas.items():
        assert d['maximo_fuera_xy_m']<.00001 and max(map(abs,d['min_max_diferencia_tramos_m']))<.002
        assert d['triangulos']==glb[k]['triangulos']
        for f,h in d['archivos'].items():assert sha(root.parent/f)==h
    copas=leer('control_ramaje_margen.json')
    assert copas['sha256_blend']==sha(proyecto/copas['modelo'])
    for f,h in copas['sha256_fuentes'].items():assert sha(root.parent/'Subida/Ladera'/f)==h
    assert copas['triangulos']==sum(t['triangulos']for t in copas['mallas'].values())==59764
    assert max(t['delta_max_xyz_m']for t in copas['mallas'].values())<.00001

    anterior=sha(mirada/'Anterior/Castillo_G.glb')
    assert anterior==leer('Planeamiento/Control_cables.json')['sha_propuesta']==sha('Planeamiento/Castillo29G.glb')
    contraste=leer(corona/'Contraste.json')
    assert contraste['variante']=='E'
    assert contraste['archivos']['Castillo_G.glb']==anterior
    assert propuesta==contraste['archivos']['Reloj_E.glb']==sha(corona/'Reloj_E.glb')
    assert contraste['archivos']['Proyeccion.json']==sha(mirada/'Proyeccion.json')
    assert not any(t['triangulos_diferentes_fuera'] for t in contraste['materiales'].values())
    assert sum(t['triangulos_fuera']for t in contraste['materiales'].values())==54622
    assert all(f['foto']['error_variante'][1]<f['foto']['error_G'][1]for f in contraste['comparaciones'].values())
    apoyo=leer(corona/'Apoyo_Reloj_E.json')
    assert apoyo['sha256']==sha(corona/'Reloj_E.blend')
    assert not apoyo['posibles_aislados'] and apoyo['componentes']==apoyo['unidos_por_caras']==435
    for prueba,campo in [('perfil','sha_ensayo'),('uv','sha_glb'),('secciones','sha_glb')]:
        fichero='control_'+prueba+'.json'
        assert leer(corona/fichero)[campo]==propuesta and leer(mirada.parent/fichero)[campo]==principal
        assert leer(portal/fichero)[campo]==mod['sha256_glb']
        assert leer(fabrica/fichero)[campo]==acabado['sha256_glb']
        assert sha(carpinteria/fichero)==sha(mirada.parent/fichero)
        antes,ahora=leer(fabrica/fichero),leer(carpinteria/fichero)
        assert {k:q for k,q in antes.items()if k!=campo}=={k:q for k,q in ahora.items()if k!=campo},prueba
    assert leer(mirada/'Vuelo.json')['sha256_glb']==anterior
    assert leer(corona/'Vuelo.json')['sha256_glb']==propuesta
    ojos=leer(mirada/'Ojos_actuales.json')
    for f,h in ojos['control'].items():assert sha(f)==h,f
    inicial=leer(mirada/'Ojos.json')
    assert inicial==leer(mirada/'Anterior/Ojos_G.json')
    assert inicial['control']['control_terreno.json']==sha(mirada/'Anterior/Terreno_G.json')
    assert inicial['control']['Castillo_ensayo.glb']==anterior
    for ano,actual in ojos['ojos'].items():
        assert abs(actual['z_ojo_m']-inicial['ojos'][ano]['z_ojo_m'])<.000015
    escena=leer(corona/'Escena.json')
    for f,h in escena['archivos'].items():assert sha(f)==h,f
    assert {k:v['anio'] for k,v in escena['camaras'].items()}=={'C100':'2025','C101':'2016','C102':'2018'}
    for t in escena['camaras'].values():
        assert t['error_maximo_px']<.002 and len(t['marcas'])==7
        assert all(sum(m['cobertura_25_rayos'].values())==25 for m in t['marcas'].values())
        for modo in ('detalle','elevar','giro'):
            registro=[]
            for base in (mirada,corona):
                nombre_vista=t['anio']+'_'+modo
                plano=leer(base/'Vistas'/(nombre_vista+'.json'))
                assert plano['archivo']==nombre_vista+'.png'
                assert sha(base/'Vistas'/plano['archivo'])==plano['sha256']
                assert plano['error_maximo_px']<.002
                registro.append(plano)
            assert all(registro[0][q]==registro[1][q]for q in ('dimensiones','focal_mm','factor','origen_recorte_uv'))
    revision=root/'Portales'/'Revision'
    lectores=leer(revision/'Lectores.json')
    for k,digest in lectores['origen'].items():assert sha(k)==digest,k
    assert not lectores['fallos'] and not lectores['peticiones_externas']
    assert len(lectores['lecturas'])==12 and sum(v['pares']for v in lectores['lecturas'])==52
    corral=root/'Portales'/'Corral'
    cambio=leer(corral/'Cambio_reja.json')
    assert cambio['anterior']==sha(corral/'Control/Alfonso_H05.glb')
    union_556=leer(root.parent/'Referencias/Alfonso/Integracion.json')
    assert cambio['actual']==sha(corral/'Control/Alfonso_H06.glb')==union_556['sha256_anterior']
    assert union_556['sha256_actual']==glb['Alfonso']['sha256_glb']
    assert union_556['actual'][0]-union_556['antes'][0]==union_556['nuevas']==2772
    assert union_556['minimo_sobre_rejilla_en_vuelos_m']>2.9
    assert all(not any(t['diferencias'].values()) for t in union_556['miembros'].values() if t['antes'])
    for k,v in leer(corral/'Piloto.json')['pares'].items():
        assert v['sha256']==sha(corral/'Vistas'/(k+'.png'))
    for version in ('Pie0556','Estrecha'):
        marcha=leer(corral/('Marcha_'+version+'.json'))
        assert marcha['sha256']==sha(corral/(version+'.json'))
        for f,h in marcha['archivos'].items():assert sha(proyecto/f)==h,f
    poniente=leer(revision/'Poniente.json')
    assert poniente['glb']==glb['Salvador']['sha256_glb']
    assert poniente['terreno']==sha('control_terreno.json') and poniente['opticas']==sha('Opticas.json')
    assert poniente['otros_perfiles']==sha(root.parent/'Subida/Poniente/Conjunto_poniente.json')
    assert poniente['verificacion_vertices_glb_y_blender']
    bordes=leer(revision/'Tabicas_04.json')
    for f,h in bordes['fuentes'].items():assert sha(root.parent/f)==h,f
    assert bordes['derivado']==sha(revision/'Empedrado_04.npz')
    assert leer(revision/'Contraste_04.json')['unica_copia_de_objetos_restantes']
    imagenes=leer(revision/'Vistas_04.json')
    assert imagenes['blend']==sha('Estudio_Sepulveda.blend')
    assert imagenes['poses']==sha(root.parent/'Subida/Tabicas/Vistas_apoyo.json')
    assert len(imagenes['vistas'])==4
    for k,v in imagenes['vistas'].items():assert v['sha256']==sha(revision/k),k
    assert glb['Carcel']['sha256_glb']==sha('Planeamiento/Carcel31F.glb')
    c83=opticas['C83']
    assert abs(math.degrees(2*math.atan(.5*c83['alto_px']/c83['focal_px']))-56)<.001
    arboles=leer('control_ramaje.json')
    assert sha(proyecto/arboles['modelo'])==arboles['sha256_blend']
    assert all(sha((proyecto/arboles['modelo']).with_name(k))==v for k,v in arboles['sha256_fuentes'].items())
    assert arboles['mascara_rgba_incrustada_px']==[256,256]
    assert next(t for t in leer('firmes.json')if t['id']=='A01')==leer('../Precision/Paso591/A01.json')
    cuadro=leer('Planeamiento/Encuadres.json')
    assert cuadro['control_glb_sha256']==sha('control_glb.json')
    assert cuadro['control_terreno_sha256']==sha('control_terreno.json')
    assert cuadro['barbacana_f001350']['camara']['sha256_toma']==sha(root.parent/'Precision/PieAzogue/f001350.jpg')
    guia=proyecto/'Docs/Geometria.md'
    enlaces=[]
    for documento in [guia]+[root/d/'LEEME.md' for d in ['Planeamiento','Portales','Portales/Soportales','Portales/Testero','Portales/Ladera','Bajada/Anclajes','Barbacana/Muro','Barbacana/Nueve','Portales/Corral','Castillo/Mirada','Portales/Revision','Techos/Fernan12','Calzadas','Castillo/Portal1','Castillo/Materiales','Castillo/Carpinteria','Castillo/Carpinteria/Tendidos']]:
        for p in re.findall(r'\]\(((?!https?://)[^)]+)\)',documento.read_text(encoding='utf-8')):
            assert (documento.parent/p.split('#')[0].split('?')[0]).exists(),p
            enlaces.append(p)
    catalogo={'sistema':'ETRS89 / UTM 30N. Coordenadas locales en m. Este menos 437250, norte menos 4572050 y cota menos 900.',
              'guia':nombre(guia),'montaje_vigente':archivo('Estudio_Sepulveda.blend'),
              'referencia':archivo('Copia.blend'),
              'frentes':{**reg['estados'],'total':len(ids),'tomas_prioritarias':len(tomas),
                         'archivos':[archivo(p) for p in ['Frentes.csv','Tomas.csv','Tramos_DGC.csv','registro.json','Presencia/Primer_tramo.csv','Presencia/Sectores.csv','Planeamiento/Contraste.csv','Planeamiento/Fuentes.csv']]},
              'camaras':{'perspectivas':len(opticas),'ortografica':'C17','ida_y_vuelta':len(directa),
                         'tramos_con_vista':vis['con_dos_o_mas_puntos_en_vista'],
                         'archivos':[archivo(p)for p in ['Camaras.csv','Opticas.json','Visibilidad.csv','control_visibilidad.json','control_C76.json']]},
              'consulta':[archivo(p)for p in ['Atlas.html','Restitucion.html','Planeamiento/Comparar.html','Planeamiento/LEEME.md','Portales/LEEME.md','Portales/Soportales/Comparar.html','Portales/Ladera/Perfil.html','Castillo/Mirada/Comparar.html','Portales/Corral/Comparar.html','Castillo/Mirada/LEEME.md','Portales/Corral/LEEME.md','Portales/Revision/LEEME.md','Techos/Fernan12/LEEME.md','Calzadas/LEEME.md','Calzadas/Comparar.html','Castillo/Portal1/LEEME.md','Castillo/Materiales/LEEME.md','Castillo/Materiales/Comparar.html']],
              'control':[archivo(p)for p in ['control_glb.json','control_montaje.json','control_terreno.json','Presencia/control.json','Presencia/Sectores.json','Planeamiento/Prueba_lector.json','Planeamiento/Control_537.json','Planeamiento/Pulsos_537.json','Planeamiento/Encuadres.json','Planeamiento/Verificacion_B1.json','Planeamiento/Verificacion_B6.json','control_T01.json','control_P01_P05.json','control_ES01.json','Jardin/Texturas.json','Barbacana/Muro/Mapas.json','Barbacana/Muro/Medidas.json','Barbacana/Muro/Union.json','Barbacana/Nueve/Junta.json','Barbacana/Nueve/Cambio.json','Bajada/control_ecos.json','Bajada/Anclajes/Control.json','Portales/Control.json','Portales/Revision/Control.json','Portales/Soportales/Control_panel.json','Portales/Soportales/Visibilidad.json','Portales/Soportales/Umbral18.json','Portales/Testero/Medidas.json','Portales/Ladera/Control_lector.json','Portales/Ladera/Contraste.json','Barbacana/Muro/Continuidad/Lectura.json','Barbacana/Muro/Papelera.json','Castillo/Mirada/Corona/Apoyo_Reloj_E.json','Castillo/Mirada/Corona/Contraste.json','Castillo/Mirada/Corona/Vuelo.json','Castillo/Mirada/Corona/Escena.json','Castillo/Mirada/Ojos_actuales.json','Castillo/Portal1/Lectura.json','Castillo/Portal1/Esfera.json','Castillo/Portal1/Contraste.json','Castillo/Portal1/Vistas.json','Castillo/Materiales/Observacion.json','Castillo/Materiales/Hiladas.json','Castillo/Materiales/Fabrica.json','Castillo/Materiales/Contraste.json','Castillo/Materiales/Lectura.json','Castillo/Materiales/Normales.json','Castillo/Materiales/Prueba_lector.json','Castillo/Materiales/Vistas.json','Castillo/Materiales/Medidas.json','Castillo/Materiales/Regidor/Mapas.json','Castillo/Materiales/Torreones/Mapas.json','Castillo/Materiales/Perspectiva/Optica.json','Castillo/Materiales/Perspectiva/Medidas.json','Castillo/Materiales/Perspectiva/Aparejo.json','control_miradas_calzada.json','Calzadas/Control_T02.json','Calzadas/Control_BA01.json','Calzadas/Reapertura.json','Calzadas/Vistas.json','Calzadas/Rayos.json','Calzadas/Prueba_lector.json','control_ramaje_margen.json','Portales/Revision/Prismas.json','Portales/Revision/Frondas.json','Portales/Revision/Lectores.json','Portales/Revision/Tabicas_04.json','Portales/Revision/Contraste_04.json','Portales/Revision/Vistas_04.json','Portales/Revision/Poniente.json','Portales/Corral/Piloto.json','Portales/Corral/Marcha_Pie0556.json','Portales/Corral/Marcha_Estrecha.json']]+[archivo(root.parent/'Referencias/Alfonso/Integracion.json'),archivo(root.parent/'Subida/Ladera/Eje_copas.json')],
              'lotes_y_casco_comprobados':len(glb),'enlaces_locales_comprobados':len(enlaces),
              'aviso':'03 incluye la arquitectura activa. 04 comparte los edificios y ensaya cinco tabicas en la Subida. Castillo/Control.* es el antecedente y no se debe cargar en el juego. La verificación de archivos no sustituye al levantamiento en calle.'}
    catalogo['consulta'].extend(archivo(carpinteria/p)for p in ['LEEME.md','Comparar.html','Tendidos/LEEME.md'])
    catalogo['control'].extend(archivo(carpinteria/p)for p in ['Portada.json','Malla.json','Medidas.json','Reserva.json',
        'Zocalo.json','Vistas.json','Prueba_lector.json','control_perfil.json','control_uv.json','control_secciones.json',
        'Tendidos/Origen.json','Tendidos/Malla.json','Tendidos/Encuentros.json','Tendidos/Faroles.json',
        'Tendidos/Lectura.json','Tendidos/Nube.json','Tendidos/Calle.json'])
    catalogo['aviso']+=' La puerta con cuarterones forma parte de Castillo_ensayo. Los tendidos de Carpinteria/Tendidos son una comparación aparte.'
    (root/'Entrega.json').write_text(json.dumps(catalogo,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Integridad correcta. Véase Arte/Geometria/Entrega.json')

if __name__=='__main__':
    comprobar()
