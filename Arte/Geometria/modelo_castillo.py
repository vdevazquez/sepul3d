"""Instala la coronación E, conservando el control G y la envolvente 0542.
Desde Arte/Geometria, Blender en segundo plano con -P modelo_castillo.py.
La opción -- --rehacer-remate vuelve a ejecutar el modelado por piezas.
"""
from pathlib import Path
import bpy, hashlib, json, os, runpy, shutil, sys
sys.dont_write_bytecode=True
g=Path(__file__).resolve().parent
r=g/'Castillo'/'Mirada'
v=r/'Corona'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def leer(p):return json.loads(p.read_text(encoding='utf-8'))
def activar():
    e=v/'Reloj_E'
    if '--rehacer-remate' in sys.argv:
        os.environ['REVISION_RELOJ']='E'
        inicial=sys.argv[:]
        sys.argv=sys.argv[:sys.argv.index('--')]
        try:runpy.run_path(str(r/'cima.py'),run_name='__main__')
        finally:sys.argv=inicial
        bpy.ops.wm.open_mainfile(filepath=str(e.with_suffix('.blend')))
        runpy.run_path(str(r/'apoyo.py'),run_name='__main__')
    glb=e.with_suffix('.glb')
    h=sha(glb)
    d=leer(e.with_suffix('.json'))
    control=leer(r/'Anterior'/'Castillo_G.json')
    assert control['sha256_glb']==d['sha256_control']==sha(r/'Anterior'/'Castillo_G.glb')
    assert d['sha256_glb']==h==d['sha256_variante']
    assert d['variante']=='Reloj_E'
    for k in ('sustituye_visual','sobre_parte','frente_29','cubiertas','fachada','material','remate'):
        assert d[k]==control[k]
    medidas=leer(v/'Contraste.json')
    assert medidas['archivos']['Reloj_E.glb']==h
    assert medidas['archivos']['Castillo_G.glb']==d['sha256_control']
    assert not any(e['triangulos_diferentes_fuera'] for e in medidas['materiales'].values())
    assert all(f['foto']['error_variante'][1]<f['foto']['error_G'][1] for f in medidas['comparaciones'].values())
    apoyo=leer(v/'Apoyo_Reloj_E.json')
    assert apoyo['sha256']==sha(e.with_suffix('.blend'))
    assert apoyo['componentes']==apoyo['unidos_por_caras']
    assert leer(v/'Vuelo.json')['sha256_glb']==h
    for prueba,campo in [('perfil','sha_ensayo'),('uv','sha_glb'),('secciones','sha_glb')]:
        assert leer(v/f'control_{prueba}.json')[campo]==h
    # El segundo control mantiene el remate de E y corrige señales y numeral.
    detalle=r.parent/'Portal1'
    ficha=leer(detalle/'Casa_del_Regidor.json')
    union=leer(detalle/'Contraste.json')
    assert union['sha256_e']==ficha['control_e']==h
    assert union['diferencias']['eliminados']==dict(cuatro=36,calle=0,inscripcion=0,uno=0)
    assert sum(union['diferencias']['altas'].values())==2528
    assert union['calidad_altas']['coseno_min_normal']>.996
    assert ficha['lectura']==sha(detalle/'Lectura.json') and ficha['esfera']==sha(detalle/'Esfera.json')
    glb=detalle/'Casa_del_Regidor.glb'
    h=sha(glb)
    assert ficha['sha256_glb']==union['sha256_glb']==h
    assert ficha['sha256_blend']==sha(glb.with_suffix('.blend'))
    for prueba,campo in [('perfil','sha_ensayo'),('uv','sha_glb'),('secciones','sha_glb')]:
        assert leer(detalle/f'control_{prueba}.json')[campo]==h
    d.update(sha256_remate_E=d['sha256_glb'],sha256_variante=h,sha256_glb=h,malla=ficha['malla'],
             detalle_portada='Castillo/Portal1/Casa_del_Regidor.json',placa=ficha['placa'],
             contraste_portada='Castillo/Portal1/Contraste.json',inscripciones=ficha['inscripciones'],cuatro=ficha['reloj'])
    # Tercer control. El despiece y la tonalidad solo alteran material, UV y COLOR_0.
    carpeta=r.parent/'Materiales'
    acabado=leer(carpeta/'Fabrica.json')
    revision=leer(carpeta/'Contraste.json')
    assert h==acabado['portal']==revision['portal']
    assert all(t['altas']==t['bajas']==0 for t in revision['triangulos'].values())
    assert revision['total']==ficha['malla']['triangulos']==acabado['malla']['triangulos']
    assert all(t['error_uv_max_px']<.001 for t in revision['desarrollo'].values())
    glb=carpeta/'Fabrica.glb'
    h=sha(glb)
    assert h==acabado['sha256_glb']==revision['fabrica']
    assert sha(glb.with_suffix('.blend'))==acabado['sha256_blend']
    for prueba,campo in [('perfil','sha_ensayo'),('uv','sha_glb'),('secciones','sha_glb')]:
        assert leer(carpeta/f'control_{prueba}.json')[campo]==h
    d.update(sha256_portal=d['sha256_glb'],sha256_variante=h,sha256_glb=h,malla=acabado['malla'],
             acabado_regidor='Castillo/Materiales/Fabrica.json',contraste_acabado='Castillo/Materiales/Contraste.json',
             material='Mampostería · Castillo con período de 4 m. U longitudinal con una costura posterior y V de glTF igual a (80 − Z local)/4. Sillería · Regidor sobre un atlas de 9,9381 × 10,53 m sin repetición. Ver ambas fichas Mapas.json en Castillo/Materiales.')
    # Cuarto control. Portada modifica solo la madera y seis bandas del zócalo.
    # El ensayo de tendidos es independiente y queda fuera del lote del juego.
    carpinteria=r.parent/'Carpinteria'
    portada=leer(carpinteria/'Portada.json')
    malla=leer(carpinteria/'Malla.json')
    assert h==portada['antecedente']==malla['antecedente']
    assert sha(carpinteria/'control.py')==malla['script']
    for nombre,firma in portada['fuentes'].items():assert sha(carpinteria/nombre)==firma
    assert malla['triangulos_antes_y_despues']==[acabado['malla']['triangulos'],portada['malla']['triangulos']]
    assert sum(malla['intactos'].values())==59968 and malla['intactos']['Metal']==6948
    assert malla['error_caja_madera_m']<.000015
    assert len(malla['bandas'])==6 and all(q['error_caja_m']<.00006 for q in malla['bandas'])
    glb=carpinteria/'Portada.glb'
    h=sha(glb)
    assert h==portada['sha256_glb']==malla['modelo']
    assert sha(glb.with_suffix('.blend'))==portada['sha256_blend']
    for prueba,campo in [('perfil','sha_ensayo'),('uv','sha_glb'),('secciones','sha_glb')]:
        antes=leer(carpeta/f'control_{prueba}.json')
        ahora=leer(carpinteria/f'control_{prueba}.json')
        assert ahora[campo]==h
        assert {k:q for k,q in antes.items()if k!=campo}=={k:q for k,q in ahora.items()if k!=campo},prueba
    d.update(sha256_fabrica=d['sha256_glb'],sha256_variante=h,sha256_glb=h,malla=portada['malla'],
             carpinteria='Castillo/Carpinteria/Portada.json',contraste_carpinteria='Castillo/Carpinteria/Malla.json',
             tendidos_opcionales=False)
    bpy.ops.wm.open_mainfile(filepath=str(glb.with_suffix('.blend')))
    objetos=[o for o in bpy.data.objects if o.name.startswith('Castillo_ensayo · ')]
    assert len(objetos)==d['malla']['primitivas']
    assert sum(len(o.data.loop_triangles) for o in objetos)==d['malla']['triangulos']
    origen=g.parent/'Luz/Caliza'
    paleta={'Enrasada_'+k+'.png':origen/('Enrasada_'+k+'.png') for k in ('Color','Altura')}
    paleta.update({n+' · '+k:carpeta/n/(k+'.png') for n in ('Regidor','Torreones')for k in ('Color','Altura')})
    assert {im.name for im in bpy.data.images if im.packed_file}==set(paleta)
    for nombre,ruta in paleta.items():
        im=bpy.data.images[nombre]
        assert hashlib.sha256(im.packed_file.data).hexdigest()==sha(ruta),nombre
        im.filepath_raw='//'+Path(os.path.relpath(ruta,g)).as_posix()
    s=bpy.context.scene
    s['coronacion']='Espadaña E y nido estacional. Contraste provisional desde Plaza de España. Ver Castillo/Mirada/LEEME.md'
    s['carpinteria']='Puerta de dos hojas y juntas provisionales del zócalo. Ver Castillo/Carpinteria/LEEME.md'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(g/'Castillo_ensayo.blend'),compress=True,relative_remap=False)
    for im in bpy.data.images:
        if im.name in paleta:
            assert Path(bpy.path.abspath(im.filepath_raw)).resolve()==paleta[im.name].resolve()
    d.update(version='Espadaña E, materiales de la Plaza de España y puerta del Regidor con cuarterones',estado=control['estado']+' La coronación se ensaya con la lectura de dos campanas y una envolvente de nido. Numeral IIII y señales de la puerta según tomas de febrero de 2025. Cuarterones y juntas de piedra aproximados con dos vistas de 2025 y contraste de 2016. Acabados de los paños de la Plaza de España pendientes de comprobación en campo.',
             coronacion=dict(antecedente='Castillo/Mirada/Anterior/Castillo_G.glb',
                             contraste='Castillo/Mirada/Corona/Contraste.json',
                             eco='Castillo/Mirada/Corona/Vuelo.json',apoyo='Castillo/Mirada/Corona/Apoyo_Reloj_E.json',
                             limites='Fecha de permanencia del nido, herrajes, alturas y fondo del remate pendientes de medida independiente.'))
    (g/'Castillo_ensayo.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for prueba in ('perfil','uv','secciones'):
        shutil.copyfile(carpinteria/f'control_{prueba}.json',r.parent/f'control_{prueba}.json')
    shutil.copyfile(glb,g/'Castillo_ensayo.glb')
    assert sha(g/'Castillo_ensayo.glb')==h
    print('Castillo',d['malla'],h)
if __name__=='__main__':activar()
