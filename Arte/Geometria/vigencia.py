"""Comprobación local de entrega. Python y NumPy. Las rutas parten de Sepulveda."""
from pathlib import Path
from collections import Counter
import csv, hashlib, json, re, struct, math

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
        v = opticas[r['camara'][:3]]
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
    assert not control['errores'] and control['camaras']==len(opticas)
    assert control['con_vista']==vis['con_dos_o_mas_puntos_en_vista']
    terreno = leer('control_terreno.json')
    from recortes import stairs
    piezas = {k:p.relative_to(root.parent) for k,p in stairs.items()}
    assert set(piezas)=={'0817','0584','0530','desembarco','pretil','0551','perfil_2','0583','0591','fueros','levante','encaje'}
    assert set(control['recortes'])==set(piezas)
    for k,p in piezas.items():
        assert sha(root.parent/p)==terreno['pie_'+k]['sha256'],k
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
            p,=root.parent.glob('*/'+k+'_ensayo.glb')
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
    assert len(portales['marcas'])==6
    assert len(tabla('Portales/Censo.csv'))==sum(portales['relacion'].values())
    def comprobar_huellas(rel,base,especiales=None):
        datos=leer(rel)
        for k,digest in datos['sha256'].items():
            archivo_actual=(especiales or {}).get(k,base/k)
            assert sha(archivo_actual)==digest,(rel,k)
        return datos
    reg_optico=comprobar_huellas('Portales/Revision/Control.json',root,
        {k:root/'Portales/Revision'/k for k in ('Previas.json','Alturas_previas.json')})
    assert set(reg_optico['calibradas_conservadas'])=={'C48','C76'}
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
        materiales=root.parent/('Calzada'if k=='BA01'else'Precision/Fueros/Tono')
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
    for k,nombre_datos in [('C91P','Nodos_prueba'),('C91P_Estrecha','Nodos_estrecha')]:
        ref=root.parent/'Referencias/Entrada/Segunda'
        toma=leer(ref/(k+'.json'))
        assert toma['escena_sha256']==sha('Estudio_Sepulveda.blend')
        assert toma['esquina_sha256']==sha(ladera/(nombre_datos+'.json'))
        assert all(sha(ref/n)==h for n,h in toma['archivos'].items())

    def verificar_render(local,nombre,subcarpeta=''):
        d=root/local
        estado=leer(d/nombre)
        if 'sha256_montaje'in estado:assert estado['sha256_montaje']==sha('control_glb.json')
        for r in estado['tomas']:
            assert sha(d/subcarpeta/r['archivo'])==r['sha256'],r['archivo']
    verificar_render('Bajada/Anclajes','Encuadre.json')
    for v in ('A','B'):verificar_render('Portales/Testero','Encuadres_'+v+'.json','Vistas')
    carpeta='Portales/Soportales/'
    for k in ['Pilares','Luces','Pasos19','Largos19']:
        comprobar_huellas(carpeta+k+'.json',root.parent/'Referencias',{
          'volumenes':original/'Base_Sepulveda/Volumenes_Catastro.json',
          'suelo':root.parent/'Nube/suelo2025.json','contornos':proyecto/'PrototipoWeb/contornos.json'})
    visor19=leer(carpeta+'Visibilidad.json')
    comprobar_huellas(carpeta+'Visibilidad.json',root/carpeta,{
        'control_glb.json':root/'control_glb.json','Perfiles.csv':root/'Perfiles.csv',
        'control_terreno.json':root/'control_terreno.json',
        'tomas.json':proyecto/'Pruebas/Web/Lectura'/visor19['origen']/'tomas.json'})
    for k in ['Guardados_8','Extremos_8','Sueltos_8','Testera_8']:
        prueba=comprobar_huellas(carpeta+k+'.json',proyecto/'PrototipoWeb')
        assert prueba['plano']==8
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
    assert Counter(m['mapa']for m in enrasada.values())==Counter(Caliza=3,Enrasada=3+sum(('Fueros_ensayo · ' in k or 'Ladera_ensayo · ' in k) for k in enrasada),Muro=2)
    for m in enrasada.values():
        if m['mapa']=='Muro':
            assert m['sha256']==[sha(root/'Barbacana/Muro'/(k+'.png'))for k in ['Color','Altura']]
        else:assert m['sha256']==[sha(root.parent/'Luz/Caliza'/(m['mapa']+'_'+k+'.png')) for k in ['Color','Altura']]
    assert glb['Cierre']['partes_sustituidas']==[]
    assert glb['Castillo']['sha256_glb']==leer('Planeamiento/Control_cables.json')['sha_propuesta']==sha('Planeamiento/Castillo29G.glb')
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
    for documento in [guia]+[root/d/'LEEME.md' for d in ['Planeamiento','Portales','Portales/Soportales','Portales/Testero','Portales/Ladera','Bajada/Anclajes','Barbacana/Muro','Barbacana/Nueve']]:
        for p in re.findall(r'\]\(((?!https?://)[^)]+)\)',documento.read_text(encoding='utf-8')):
            assert (documento.parent/p.split('#')[0]).exists(),p
            enlaces.append(p)
    catalogo={'sistema':'ETRS89 / UTM 30N. Coordenadas locales en m. Este menos 437250, norte menos 4572050 y cota menos 900.',
              'guia':nombre(guia),'montaje_vigente':archivo('Estudio_Sepulveda.blend'),
              'referencia':archivo('Copia.blend'),
              'frentes':{**reg['estados'],'total':len(ids),'tomas_prioritarias':len(tomas),
                         'archivos':[archivo(p) for p in ['Frentes.csv','Tomas.csv','Tramos_DGC.csv','registro.json','Presencia/Primer_tramo.csv','Presencia/Sectores.csv','Planeamiento/Contraste.csv','Planeamiento/Fuentes.csv']]},
              'camaras':{'perspectivas':len(opticas),'ortografica':'C17','ida_y_vuelta':len(directa),
                         'tramos_con_vista':vis['con_dos_o_mas_puntos_en_vista'],
                         'archivos':[archivo(p)for p in ['Camaras.csv','Opticas.json','Visibilidad.csv','control_visibilidad.json','control_C76.json']]},
              'consulta':[archivo(p)for p in ['Atlas.html','Restitucion.html','Planeamiento/Comparar.html','Planeamiento/LEEME.md','Portales/LEEME.md','Portales/Soportales/Comparar.html','Portales/Ladera/Perfil.html']],
              'control':[archivo(p)for p in ['control_glb.json','control_montaje.json','control_terreno.json','Presencia/control.json','Presencia/Sectores.json','Planeamiento/Prueba_lector.json','Planeamiento/Control_537.json','Planeamiento/Pulsos_537.json','Planeamiento/Encuadres.json','Planeamiento/Verificacion_B1.json','Planeamiento/Verificacion_B6.json','control_T01.json','control_P01_P05.json','control_ES01.json','Jardin/Texturas.json','Barbacana/Muro/Mapas.json','Barbacana/Muro/Medidas.json','Barbacana/Muro/Union.json','Barbacana/Nueve/Junta.json','Barbacana/Nueve/Cambio.json','Bajada/control_ecos.json','Bajada/Anclajes/Control.json','Portales/Control.json','Portales/Revision/Control.json','Portales/Soportales/Control_panel.json','Portales/Soportales/Visibilidad.json','Portales/Testero/Medidas.json','Portales/Ladera/Control_lector.json','Portales/Ladera/Contraste.json','Barbacana/Muro/Continuidad/Lectura.json','Barbacana/Muro/Papelera.json']],
              'lotes_y_casco_comprobados':len(glb),'enlaces_locales_comprobados':len(enlaces),
              'aviso':'Solo el montaje de ensayo 03 usa las propuestas de arquitectura. Castillo/Control.* es el antecedente y no se debe cargar en el juego. La verificación de archivos no sustituye al levantamiento en calle.'}
    (root/'Entrega.json').write_text(json.dumps(catalogo,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Integridad correcta. Véase Arte/Geometria/Entrega.json')

if __name__=='__main__':
    comprobar()
