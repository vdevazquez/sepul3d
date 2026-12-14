"""Polígonos de apariencia, nunca de navegación. Límites aproximados por PNOA 2023 y fotografías."""
from pathlib import Path
import json
from shapely import Polygon,LineString,unary_union
from shapely.geometry.polygon import orient
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
P=read(root.parents[1]/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
huellas=[Polygon(r[0],r[1:]) for i,(floors,r) in enumerate(P) if i!=591 and any(-50<x<105 and -70<y<130 for x,y in r[0])]
jardin=unary_union([Polygon(r['puntos']) for r in read(root/'mobiliario_santos.json') if r['elemento'].startswith('arranque del muro')])
def ocupacion(archivo):return unary_union([unary_union(huellas+[Polygon(r) for r in read(root/archivo)]),jardin])
v=ocupacion('azogue_pies.json')
v_visual=ocupacion('azogue_pies_visuales.json')
# Límites del paño central, muy diferenciados en vuelo. Orientación del aparejo leída desde la plaza.
out=[];masks=[]
def add(key,kind,p,ang,source):
    g=Polygon(p)
    assert g.is_valid
    g=g.difference(v).difference(unary_union(masks))
    for poly in getattr(g,'geoms',[g]):
        if poly.area<.15:continue
        assert not len(poly.interiors)
        q=orient(poly,sign=1)
        w=[[round(x,4),round(y,4)] for x,y in q.exterior.coords[:-1]]
        obj=dict(id=key,tipo=kind,puntos=w,azimut=ang,fuente=source,estado='Apariencia provisional. Límites y módulos por medir.')
        out.append(obj);masks.append(poly)
source='Castillo y Casa del Regidor · febrero 2025 · PNOA MA julio 2023'
study=read(root.parent/'Referencias'/'Ajuste_P04.json')
trigo=read(root.parent/'Referencias'/'Ajuste_Trigo.json')
cross={r['id']:r for r in trigo['propuesta']}
study['propuesta']=[cross.get(row['id'],row) for row in study['propuesta']]
for row in study['propuesta']:
    note=source if row['id']=='P03' else source+' · contraste de intensidad LiDAR 13/09/2025 y fotografía norte de 2012. Referencias/Ajuste_P04.json'
    if row['id']=='P03':note+=' · Afinado con intensidad de LiDAR 2025 en Ajuste_Trigo.json. Cruza el eje al llegar a la plaza. No designa un cambio de circulación.'
    if row['id']=='P05':note+=' · El límite occidental está parcialmente oculto.'
    if row['id']=='P06':note+=' · Se corta antes de los soportales sin retorno fiable.'
    add(row['id'],row['tipo'],row['puntos'],row['azimut'],note)
# La cámara C48 y la matriz de 2025 permiten una aproximación más localizada
# a las cuatro transiciones visibles en el primer plano de azogue2025.jpg.
# Posiciones en la foto y discrepancias de reproyección en control_umbrales.json.
azogue='azogue2025.jpg · Jl FilpoC · 18/02/2025 · CC BY-SA 4.0 · Intersección visual con la rasante de ensayo. OSM indica paving_stones desde 08/12/2023.'
A=(4.5142,70.8044);B=(5.5409,74.1384);C=(3.0676,74.8179)
D=(5.5043,70.3255);E=(5.0268,68.7923);F=(8.0883,73.5487)
add('A01','adoquin_azogue',[A,(4.37,70.69),(1.21,71.82),(-4.01,73.69),(-5.65,75.03),(-9.68,81.89),(-6.54,83.37),(-4.17,79.09),(-1.98,78.06),(2.15,76.27),(2.81,76.04),C,B],23,
    azogue+' ecce.jpg · 2017 y galería municipal de murallas 07 y 08. Alcance limitado a umbral y aproximación.')
add('A02','adoquin_plaza',[A,D,E,(8.1011,69.4966),(9.0578,72.2975),F,B],17,
    azogue+' Adoquín oscuro de módulo relativamente regular.')
add('A03','losa_clara',[(2.81,76.04),(3.85,78.81),(5.16,78.35),(5.24,76.80),(6.32,75.86),(8.44,74.53),F,B,C],17,
    azogue+' Banda de la fuente y papelera, limitada a la parte visible del ensanche.')
add('A05','losa_clara',[(4.37,70.69),A,D,E,(3.71,68.77)],17,
    azogue+' Encuentro con el testero de 0583.')
add('A04','adoquin_azogue',[(-7.38,101.65),(-5.99,100.44),(-9.99,92.37),(-12.29,93.64),(-11.82,96.61),(-10.49,99.36),(-8.41,101.96)],335,
    'Calle de los Santos Justo y Pastor 2 y 2A · DGC 13/04/2015 · comprobación visual, sin imagen en el paquete. Adoquín del rincón de los bancos. Límite por verificar.')
# Bandas conservadoras sobre el lado claro de la transición de tono. En 2023
# la vía se distingue del suelo adyacente, pero no se resuelve su despiece.
for key,where in [('T01','casa.jpg · Rastrojo · 11/10/2025 · CC BY-SA 4.0'),
                  ('T02','carcel.jpg · Benjamín Núñez González · 02/07/2016 · CC BY-SA 4.0'),
                  ('T03','Encuentro de la franja clara con el remate de plaza')]:
    row=cross[key]
    add(key,row['tipo'],row['puntos'],row['azimut'],where+
        ' · PNOA MA julio 2023 y contraste de intensidad LiDAR 2025 en Referencias/Ajuste_Trigo.json. OSM registra asfalto en la calzada desde 27/01/2021. Se conserva despejado el corredor oscuro entre franjas.')
# Calzada vista desde las inmediaciones del Museo. La sombra en la ortofoto
# impide trazar el límite con el pavimento cálido del zaguán, que se omite.
add('M01','adoquin_azogue',[(-26.05,110.14),(-24.29,109.48),(-22.50,106.68),(-20.69,105.49),(-19.09,104.46),(-20.58,103.12),(-22.42,103.88),(-24.37,106.88)],57,
    'principal.jpg y lateral.jpg · Arinaga · 25/09/2024 · CC0 · solo adoquín gris frente al murete. Acceso rebajado excluido.')
# Bandas estrechas de plaza, en los tramos laterales legibles. No extender
# la textura histórica a la calzada OSM ni llevarla al frente ciego del muro.
def band(code,points,width,angle,dates):
    p=LineString(points).buffer(-width,single_sided=True,join_style='mitre')
    add(code,'losa_clara',list(p.exterior.coords[:-1]),angle,
        'Contraste de la banda clara al pie del edificio. DGC, Barbacana '+dates+
        '. Límite lateral de ensayo. La calzada muestra piezas oscuras en 2015 y figura como asphalt en OSM desde 27/01/2021.')
band('B01',[(46.2,-4.12),(43.41,5.76),(41.16,9.05)],.365,344,'1, 13/04/2015')
band('B03',[(40.99,11.30),(32.65,18.98),(27.37,25.03)],.435,316,'3 y 5, 13/04/2015')
band('B04',[(35.37,25.75),(40.36,19.96),(46.78,12.55),(48.60,9.99)],.38,139,'2, 4 y 6, 14/04/2015')
band('B08',[(15.29,57.32),(18.94,51.57),(29.57,34.86),(35.37,25.75)],.39,148,'8, 10 y 12, 14/04/2015')
streets=read(root.parents[1]/'BaseOriginal/Base_Sepulveda/Calles_OSM.json')
road=unary_union([LineString(r[2]) for r in streets if r[-1] in ('292739224','32451203')])
barbacana=next(LineString(r[2]) for r in streets if r[-1]=='32451172')
wall=unary_union([Polygon(r) for r in read(root.parent/'Referencias/mobiliario_museo.json')])
assert len(out)==len({r['id'] for r in out})
# La superficie de adoquín llega al arranque visible de las dos jambas.
# Se conserva la máscara de colisión, también para los demás parches de apariencia.
zona=root.parent/'Precision'/'Paso591'
i=next(i for i,row in enumerate(out)if row['id']=='A01')
assert out[i]==read(zona/'Referencia_A01.json')
out[i]=read(zona/'A01.json')
assert out[i]['id']=='A01'
checks=[]
for i,G in enumerate(out):
    g=Polygon(G['puntos']);assert g.is_valid
    assert g.intersection(v_visual if G['id']=='A01' else v).area<.002
    assert all(g.intersection(Polygon(h['puntos'])).area<.002 for h in out[:i])
    check={'id':G['id'],'superficie_m2':round(g.area,2)}
    if G['id'].startswith('T'):
        check['margen_eje_trigo_espana_m']=round(g.distance(road),3)
        measured=cross[G['id']]['margen_eje_m']
        assert abs(g.distance(road)-measured)<.002 and g.distance(road)>0
        check['margen_referencia_m']=measured
    elif G['id']=='M01':
        check['margen_murete_y_anexos_m']=round(g.distance(wall),3)
        assert g.distance(wall)>.15
    elif G['id'].startswith('B'):
        check['margen_eje_barbacana_m']=round(g.distance(barbacana),3)
        assert g.distance(barbacana)>1.65
    checks.append(check)
    print(check)
# Comparación de forma con el ajuste por intensidad. Se controla todo el
# recinto, incluidos los remates exteriores y las uniones entre paños.
meeting=[]
raw=[]
for record in study['propuesta']:
    old=Polygon(record['puntos']);raw.append(old)
    placed=Polygon(next(t['puntos']for t in out if t['id']==record['id']))
    delta=placed.symmetric_difference(old.difference(v)).area
    assert delta<.002
    meeting.append(dict(id=record['id'],original_m2=round(old.area,6),recortado_m2=round(placed.area,6),
                        ajuste_a_huellas_m2=round(old.area-placed.area,6),residuo_xy_m2=round(delta,7)))
combined=unary_union(raw)
placed=unary_union([Polygon(t['puntos'])for t in out if t['id'].startswith('P')])
assert len(combined.interiors)==0 and len(placed.interiors)==0
report=dict(panos=meeting,superficie_m2=round(placed.area,5),interiores_sin_cubrir=len(placed.interiors),
            solape_m2=round(sum(Polygon(t['puntos']).area for t in out if t['id'].startswith('P'))-placed.area,7),
            diferencia_simetrica_tras_recorte_m2=round(placed.symmetric_difference(combined.difference(v)).area,7),
            criterio='Contorno común de los seis paños. Se descuenta la huella DGC, manteniendo el nivel del suelo.')
(root/'control_plaza.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
(root/'control_firmes.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
(root/'firmes.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
