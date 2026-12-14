"""Publica los resultados numéricos de estaciones.cpp. Sin imágenes de Unreal."""
from pathlib import Path
import base64
import collections
import csv
import hashlib
import io
import json
import math
import struct
import sys
import zlib
sys.dont_write_bytecode=True
from capas import ajustes

destino=Path(__file__).resolve().parent
raiz=destino.parents[1]
datos=raiz/'Content'/'Datos'
w,h=320,180
n=w*h
def leer(path):return json.loads(path.read_text(encoding="utf-8"))
def huella(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def describir():
    estudios=leer(datos/'Ensayos.json')
    nombres={0:'Sin contacto',1:'Terreno',2090:'Huellas de El Salvador',2091:'Tabicas de El Salvador'}
    zonas={
        'Borde':'Talud de Barbacana','Pie0584':'Rasante de 0584','Pie0530B':'Rasante de 0530',
        'Desembarco':'Desembarco de El Salvador','Pie0817':'Rasante de 0817',
        'PiePretil':'Rasante del pretil','Pie0551':'Rasante del Ayuntamiento',
        'Perfil_2':'Lateral de El Salvador','Pie0583':'Rasante de 0583','Pie0591':'Pie de la jamba del Azogue',
        'PieFueros':'Calle de los Fueros','Rasante_estudio':'Acceso este de El Salvador',
        'Encaje_estudio':'Pie del acceso este','Pie0571':'Pie de Fernán González 12',
        'Pie0556':'Acceso del Vado 0556','Pie0762':'Rasante de España 18'}
    superficies={}
    materiales={}
    numero=10000
    for codigo,ruta in enumerate(ajustes(raiz/'Arte'),2000):
        assert codigo<3000
        if ruta.stem=='Calzada':
            nombres[codigo]={'Ortigales':'Galería de Ortigales','Pares':'Acera de Alfonso VI'}[ruta.parent.name]
        else:nombres[codigo]=zonas[ruta.stem]
        for cara in leer(ruta)['triangulos']:
            # El tramo 30000–47999 se usa para muros, superficies y materiales.
            id_cara=numero if numero<30000 else numero+18000
            assert id_cara<=65535 and id_cara not in superficies
            superficies[id_cara]=codigo
            if ruta.stem=='Borde' and cara[3] in (1,2):materiales[id_cara]=6
            numero+=1
    assert numero-10000 == struct.unpack_from('<I',(datos/'Borde.spl').read_bytes(),12)[0]
    numero=40000
    for codigo,f in enumerate((f for f in estudios['fuentes'] if f['parte']==2003),4300):
        assert codigo<5000
        pano=f['elementos'][0]['id']
        nombres[codigo]='Calzada de Barbacana BA01' if pano=='BA01' else 'Tono de la calzada '+pano if pano in ('LF02','BA02') else 'Jardín J01' if pano=='J01' else 'Pavimento '+pano
        for _ in f['materiales']:
            familia=f['elementos'][0].get('uv',{}).get('material')
            marca={'M_Adoquin_Losa':9,'M_Adoquin_Azogue':10,'M_Adoquin_Plaza':11}.get(familia,0)
            materiales[numero]={'P01':2,'P05':3,'T01':4,'ES01':7,'J01':8,'LF02':12,'BA02':12,'BA01':13,'T02':14}.get(pano,marca)
            superficies[numero]=codigo
            numero+=1
    equivalencias={
        'Castron':'Castrón','Figon':'El Figón','Pena':'La Peña','Pares':'Alfonso VI, números pares','Ortigales':'Plaza de Ortigales',
        'Fondo':'Cubiertas al sur','Ladera':'Ladera de Los Fueros','Levante':'Apoyo oriental del pórtico',
        'Casco_2025':'Cubiertas de 2025','Trigo':'Casa consistorial','Norte':'Frente norte',
        'Carcel':'Antigua cárcel','Castillo':'Castillo','Salvador_H06':'El Salvador','Teatro':'Teatro Bretón',
        'Museo':'Museo de los Fueros','Santos':'Santos Justo y Pastor','Fernan':'Fernán González',
        'Fernan12':'Fernán González 12','Cubierta571':'Cubierta de Fernán González 12',
        'Oeste':'Trigo · oeste','Sur':'Trigo · sur','Codo':'Codo de la Subida','Sur24':'España 20 a 24',
        'Esquina25':'España 25 / Trigo 8','Copas':'Copas de 2023','Vehiculos':'Vehículos de 2023','Azogue':'Puerta del Azogue',
        'Plaza821':'Frente 0821','Plaza834':'Frente 0834','Cruce':'Cruce de Santos',
        'Remate':'Remate 0585','Terraza':'Terraza en Barbacana','Soportales':'Soportales de España',
        'Moviles':'Mobiliario de las plazas','Encuentro':'Encuentro de Trigo 7 y 8',
        'Fueros':'Calle de los Fueros','Merlones':'Remate alto de Barbacana','Cierre':'Tapia de El Salvador','Ramaje_UE':'Ramaje de la Subida · 2025',
        'RamajeMargen_UE':'Copas del último tramo · 2025','Margen':'Murete de la Subida','Curva':'Pretil de Alfonso VI','Peana':'Peana de Alfonso VI',
        'Este9':'España 9','Este11':'España 11','Pretil':'Pretil de El Salvador',
        'Ala537':'Fernán González 4','Eulogio':'Plaza de Eulogio Horcajo','Fernan5':'Fernán González 5'
    }
    for f in estudios['fuentes']:
        if f['parte'] in (2003,2006):continue
        clave=Path(f['archivo']).stem.removesuffix('_ensayo')
        nombres[5000+f['parte']]=equivalencias.get(clave,'España '+clave[3:] if clave.startswith('Sur') else clave)
        for nombre in f['materiales']:
            if nombre in ('Sillería · Regidor','Mampostería · Castillo'):
                assert f['parte']==540
                regidor=nombre=='Sillería · Regidor'
                clave_pano=(45000 if regidor else 46000)+f['parte']
                superficies[clave_pano]=5000+f['parte']
                materiales[clave_pano]=15 if regidor else 16
                continue
            piedra=nombre.split(' · ')[0]
            if piedra not in ('Mampostería','Mampostería clara'):continue
            base=30000 if piedra=='Mampostería clara' else 35000
            assert base+f['parte'] not in superficies
            superficies[base+f['parte']]=5000+f['parte']
            materiales[base+f['parte']]=5 if base==30000 else 6 if clave in ('Merlones','Remate') else 1
    return nombres,superficies,materiales

def nombre(codigo,tabla):
    if 10<=codigo<1133:return f'Parte {codigo-10:04d}'
    if 3000<=codigo<4123:return f'Base {codigo-3000:04d}'
    return tabla[codigo]

def comprimir(bloque,acabados,alternativas):
    # Separar códigos de superficie y diferencias sucesivas de profundidad.
    # No se eliminan muestras ni se comprime la precisión de las cifras.
    capas=[]
    for plano in bloque:
        codigos,profundidades=zip(*plano)
        cambios=[(a-b)&65535 for a,b in zip(profundidades,(0,*profundidades))]
        capas.append(struct.pack(f'<{2*n}H',*codigos,*cambios))
    capas.append(struct.pack(f'<{n}H',*acabados))
    # La capa inicial tiene vegetación. Las variantes almacenan únicamente
    # diferencias de primer contacto con respecto a esa capa.
    for cambios in alternativas:
        assert len(cambios)<=n
        capas.append(struct.pack('<H',len(cambios)))
        capas.append(b''.join(struct.pack('<4H',*r) for r in cambios))
    return base64.b64encode(zlib.compress(b''.join(capas),6)).decode('ascii')

def distancia_al_prisma(e,r,cota,q):
    # Distancia euclídea al volumen cerrado en ENU. Se permite el error
    # proyectado del redondeo en profundidad a centímetros enteros.
    borde=math.inf
    dentro=False
    for a,b in zip(q['puntos'],q['puntos'][1:]+q['puntos'][:1]):
        u,v=b[0]-a[0],b[1]-a[1]
        t=min(1,max(0,((e-a[0])*u+(r-a[1])*v)/(u*u+v*v)))
        borde=min(borde,math.hypot(e-a[0]-t*u,r-a[1]-t*v))
        if (a[1]>r)!=(b[1]>r) and e<a[0]+(r-a[1])*u/v:dentro=not dentro
    z0,z1=q['Zinferior'],q['Zsuperior']
    return math.hypot(max(0,z0-cota,cota-z1),0. if dentro else borde)

def producir(archivo):
    camaras=leer(raiz/'PrototipoWeb'/'vistas.json')
    tabla,superficies,materiales=describir()
    filas=[]
    fichas=[]
    controles=[]
    opticas=leer(raiz/'Arte/Geometria/Opticas.json')
    puntos={m['camara'].split()[0]:m for m in leer(raiz/'Arte/Geometria/control_montaje.json')['composiciones']}
    # Blender comprueba el primer triángulo incluso cuando el material
    # tiene alfa cero. Guardar ambos contactos y contrastar el hueco con
    # la máscara de la hoja antes de usar la lectura sin ese triángulo.
    f_frondas=raiz/'Arte/Geometria/Portales/Revision/Frondas.json'
    f_alfa=raiz/'Arte/Subida/Ladera/Eje_copas.json'
    frondas=leer(f_frondas)
    alfa=leer(f_alfa)
    assert huella(raiz/'Arte/Geometria/Opticas.json')==frondas['sha256']['Opticas.json']
    for clave in ('C105','C106'):
        ficha=frondas['camaras'][clave]
        assert alfa[clave]==[] and ficha['completo']==ficha['sin_hojas']
    hojarasca=frondas['camaras']['C107']
    hoja=hojarasca['completo']
    assert len(alfa['C107'])==1
    calado=alfa['C107'][0]
    assert hoja['objeto']==calado['coleccion']+' · '+calado['malla']=='Ramaje · Follaje'
    assert hoja['indice']==calado['cara']==722
    assert abs(hoja['distancia_m']-calado['distancia'])<.00001
    assert math.dist(hoja['impacto_m'],calado['punto'])<.00001
    assert not calado['visible'] and calado['alfa']==0.
    assert hojarasca['sin_hojas']['objeto']=='Ensayo · Eulogio_ensayo · Piedra'
    ejes=[]
    errores_ojo=[]
    errores_frente=[]
    comprobacion_este=[]
    lote_este=next(f['parte'] for f in leer(datos/'Ensayos.json')['fuentes'] if f['archivo'].endswith('/Levante_ensayo.glb'))
    apoyos_este=[q for q in leer(datos/'mobiliario_lotes.json') if q['lote']==lote_este]
    assert len(apoyos_este)==6
    detalle=[]
    giro=[]
    paños=[]
    vuelos=[]
    total_cambios=[0,0]
    controles_vuelo={16:(160,90,'Plaza de Eulogio Horcajo','Ramaje de la Subida · 2025','Ramaje de la Subida · 2025'),
                     30:(178,128,'España 19','España 19','Vehículos de 2023'),
                     82:(100,47,'Pavimento P05','Pavimento P05','Vehículos de 2023'),
                     83:(78,19,'El Salvador','Ramaje de la Subida · 2025','Ramaje de la Subida · 2025'),
                     105:(197,31,'El Salvador','Copas del último tramo · 2025','Copas del último tramo · 2025'),
                     106:(225,38,'El Salvador','Copas del último tramo · 2025','Copas del último tramo · 2025'),
                     107:(187,36,'Sin contacto','Copas del último tramo · 2025','Copas del último tramo · 2025')}
    pruebas={
        1:[(104,153,14,'Pavimento T02')],
        2:[(44,160,9,'Pavimento LF01'),(72,140,12,'Tono de la calzada LF02')],
        29:[(203,168,0,'Cubiertas al sur')],
        3:[(133,157,9,'Pavimento P02')],
        6:[(251,162,12,'Tono de la calzada BA02')],
        65:[(284,151,13,'Calzada de Barbacana BA01')],
        7:[(63,169,11,'Pavimento A02')],
        5:[(108,97,6,'Talud de Barbacana'),(106,39,6,'Talud de Barbacana')],
        9:[(54,150,8,'Jardín J01')],10:[(286,153,8,'Jardín J01'),(112,161,10,'Pavimento A01')],
        13:[(136,153,7,'Pavimento ES01')],16:[(204,152,7,'Pavimento ES01')],
        47:[(126,150,7,'Pavimento ES01')],
        23:[(67,94,6,'Talud de Barbacana'),(113,17,6,'Talud de Barbacana')],
        71:[(57,57,16,'Castillo')],
        75:[(144,134,4,'Pavimento T01')],
        77:[(143,62,1,'Fernán González 4')],
        81:[(267,131,2,'Pavimento P01')],
        82:[(82,120,3,'Pavimento P05')],
        83:[(33,63,0,'Tapia de El Salvador'),(180,31,0,'Codo de la Subida'),
            (78,19,0,'Ramaje de la Subida · 2025'),(180,131,7,'Pavimento ES01')],
        84:[(99,66,5,'Castillo'),(21,84,5,'Encuentro de Trigo 7 y 8'),(117,16,16,'Castillo')],
        85:[(209,83,5,'Antigua cárcel')],
        86:[(16,35,6,'Talud de Barbacana'),(138,26,6,'Remate alto de Barbacana')],
        87:[(271,159,11,'Pavimento A02')],
        88:[(200,154,1,'Barbacana')],
        89:[(28,51,6,'Remate 0585')],
        90:[(223,94,0,'Ladera de Los Fueros')],
        91:[(84,106,5,'Ladera de Los Fueros')],
        92:[(275,63,0,'Bajada'),(184,130,5,'Ladera de Los Fueros')],
        93:[(176,164,0,'Apoyo oriental del pórtico'),(24,166,0,'Pretil de El Salvador'),
            (236,177,0,'Acceso este de El Salvador'),(202,85,0,'El Salvador')],
        94:[(145,29,0,'Cubierta de Fernán González 12'),(205,94,0,'Fernán González 12'),
            (57,147,1,'Fernán González 12')],
        95:[(242,64,0,'Alfonso'),(141,132,0,'Acceso del Vado 0556')],
        96:[(24,72,0,'El Salvador')],
        97:[(284,49,0,'Fernán González 12'),(159,108,1,'Fernán González 12')],
        98:[(101,148,1,'Fernán González 12'),(156,171,0,'Pie de Fernán González 12')],
        99:[(146,25,5,'Alfonso'),(141,23,0,'Alfonso'),(20,54,0,'Puerta del Azogue')],
        100:[(153,56,0,'Castillo'),(168,60,16,'Castillo'),(123,106,5,'Castillo'),
             (162,150,9,'Pavimento P02'),(184,161,0,'Mobiliario de las plazas')],
        101:[(141,51,0,'Castillo'),(148,59,16,'Castillo'),(121,103,5,'Castillo'),(184,159,2,'Pavimento P01')],
        102:[(149,47,0,'Castillo'),(163,57,16,'Castillo'),(117,104,5,'Castillo'),(220,112,0,'Barbacana')],
        103:[(160,90,5,'Pretil de Alfonso VI'),(121,102,5,'Pretil de Alfonso VI'),(178,130,0,'Terreno')],
        104:[(160,119,0,'Peana de Alfonso VI'),(150,41,0,'Santos Justo y Pastor'),
             (46,33,0,'Puerta del Azogue'),(23,93,11,'Pavimento A02')],
        105:[(116,133,7,'Pavimento ES01'),(197,31,0,'Copas del último tramo · 2025'),
             (255,139,0,'Murete de la Subida'),(164,37,0,'El Salvador'),(102,151,0,'Tabicas de El Salvador')],
        106:[(160,90,7,'Pavimento ES01'),(225,38,0,'Copas del último tramo · 2025'),
             (272,152,0,'Murete de la Subida'),(184,91,0,'Desembarco de El Salvador')],
        107:[(160,90,0,'Plaza de Eulogio Horcajo'),(159,90,0,'Ramaje de la Subida · 2025'),
             (187,36,0,'Copas del último tramo · 2025'),(202,151,7,'Pavimento ES01'),
             (88,155,0,'Murete de la Subida')],
        108:[(129,99,15,'Castillo'),(160,90,0,'Castillo'),(206,174,9,'Pavimento P02')],
        109:[(160,90,0,'Castillo'),(94,45,5,'Castillo')],
        110:[(160,90,14,'Pavimento T02')],
        111:[(160,90,13,'Calzada de Barbacana BA01')],
        112:[(160,90,13,'Calzada de Barbacana BA01')],
        113:[(160,90,13,'Calzada de Barbacana BA01')],
        114:[(160,90,0,'España 18')]}
    nombres_acabado=['','Junta profunda','Adoquín P01','Adoquín P05','Losas T01','Junta enrasada','Muralla de Barbacana','Canal de la Subida','Suelo de jardín','Losa clara','Adoquín del Azogue','Adoquín regular','Tono intermedio','Adoquín de Barbacana','Losas de la Cárcel','Sillería del Regidor','Torreones del Castillo']
    prismas=leer(raiz/'Arte/Subida/Frentes/Bordes/prismas_cierre.json')
    referencias_muro={
        'Pretil de Alfonso VI':leer(raiz/'Arte/Referencias/mobiliario_curva.json'),
        'Peana de Alfonso VI':leer(raiz/'Arte/Referencias/mobiliario_peana.json'),
        'Murete de la Subida':leer(raiz/'Arte/Subida/Ladera/prismas_ladera.json')}
    control_muro={103:('Pretil de Alfonso VI',14),104:('Peana de Alfonso VI',1),
                  105:('Murete de la Subida',19),106:('Murete de la Subida',7),
                  107:('Murete de la Subida',32)}
    bordes=[]
    with archivo.open('rb') as f:
        for v in camaras:
            (i,pieza,dist_eje,pieza_sin,dist_sin,pieza_equiv,dist_equiv,
             norte,este,z,rumbo,pitch,hfov,vfov)=struct.unpack('<iHdHdHd7d',f.read(90))
            if i>=18:
                centro_eje=nombre(superficies.get(pieza,pieza),tabla)
                ref=puntos[v['id']]
                separacion=abs(dist_eje-ref['distancia_optica_m'])
                # El visor conserva la primera intersección real de cada versión.
                # La tercera medida aísla las vistas de firme con otra elevación
                # gráfica. No desplaza ninguna cara de juego ni de colisión.
                ajuste=3.5 if i in (83,105,106) else -6. if i in (75,81,82,110,111,112,113) else 0.
                control=ref['distancia_optica_m']
                if i==107:
                    assert ref['primer_impacto']==hoja['objeto'] and abs(hoja['distancia_m']-control)<.0006
                    assert centro_eje=='Plaza de Eulogio Horcajo'
                    control=hojarasca['sin_hojas']['distancia_m']
                ejes.append(dict(camara=v['id'],superficie=centro_eje,distancia_m=round(dist_eje,7),
                      impacto_blender=ref['primer_impacto'],distancia_blender_m=ref['distancia_optica_m'],
                      desviacion_mm=round(separacion*1000,4),
                      sin_vegetacion=nombre(superficies.get(pieza_sin,pieza_sin),tabla),distancia_sin_m=round(dist_sin,7),
                      correccion_vertical_de_control_mm=ajuste,distancia_misma_lamina_m=round(dist_equiv,7),
                      distancia_comparable_blender_m=round(control,7),
                      desviacion_misma_lamina_mm=round(1000*abs(dist_equiv-control),4)))
                if i==107:
                    ejes[-1].update(hoja=calado,control_sin_hojas=hojarasca['sin_hojas'])
                assert abs(dist_equiv-control)<.0006,ejes[-1]
                assert pieza_sin==pieza_equiv
            assert v['id']==f'C{i:02d}'
            assert math.dist((este*.01,norte*.01),v['p'])<.00001
            assert abs(math.degrees(2*math.atan(18/v['focal']))-hfov)<1.e-5
            optica=math.dist([este*.01,norte*.01,z*.01],v['objetivo'])
            assert optica>1.
            ficha=opticas[v['id']]
            az0,el0=map(math.radians,(rumbo,pitch))
            eje=(math.cos(el0)*math.sin(az0),math.cos(el0)*math.cos(az0),math.sin(el0))
            errores_ojo.append(math.dist((este*.01,norte*.01,z*.01),ficha['xyz']))
            errores_frente.append(math.degrees(2*math.asin(.5*math.dist(eje,ficha['frente']))))
            assert abs(math.degrees(2*math.atan(18/ficha['focal_mm']))-hfov)<1.e-5
            a=[(superficies[c] if c>=10000 else c,d) for c,d in struct.iter_unpack('<HH',f.read(4*n))]
            origen=list(struct.iter_unpack('<HH',f.read(4*n)))
            b=[(superficies[c] if c>=10000 else c,d) for c,d in origen]
            acabado=[materiales.get(c,0) for c,d in origen]
            alternativas=[]
            for variante in (0,2):
                cambios=[]
                for indice,(codigo,prof) in enumerate(struct.iter_unpack('<HH',f.read(4*n))):
                    if (codigo,prof)==origen[indice]:continue
                    id_base,prof_base=b[indice]
                    if variante==0:
                        assert id_base in (7004,7009,7010) and (prof==0 or prof>=prof_base)
                    else:
                        assert codigo==7005 and prof and (prof_base==0 or prof_base>=prof)
                    cambios.append((indice,superficies.get(codigo,codigo),prof,materiales.get(codigo,0)))
                total_cambios[variante//2]+=len(cambios)
                alternativas.append(cambios)
            if i in controles_vuelo:
                x,y,*nombres=controles_vuelo[i]
                muestra=x+y*w
                base=(*b[muestra],acabado[muestra])
                def alternativo(cambios):
                    return next((r[1:] for r in cambios if r[0]==muestra),base)
                serie=[alternativo(alternativas[0]),base,alternativo(alternativas[1])]
                assert [nombre(r[0],tabla) for r in serie]==nombres
                vuelos.append(dict(camara=v['id'],muestra=[x,y],superficies=nombres,
                                    profundidades_m=[r[1]/100 for r in serie],grupos=[r[2] for r in serie]))
            estadistica=collections.Counter(acabado)
            assert sum(estadistica.values())==n and set(estadistica)<=set(range(len(nombres_acabado)))
            assert len(a)==len(b)==n
            j=w*(h//2)+w//2
            c,k=a[j],b[j]
            cantidades=collections.Counter(obj for obj,d in b)
            def retroproyectar(x,y,cm):
                fpx=w*v['focal']/36
                u,t=(x+.5-w/2)/fpx,(h/2-y-.5)/fpx
                az,el=map(math.radians,(rumbo,pitch))
                horizontal=math.cos(el)-t*math.sin(el)
                e=este*.01+.01*cm*(horizontal*math.sin(az)+u*math.cos(az))
                r=norte*.01+.01*cm*(horizontal*math.cos(az)-u*math.sin(az))
                cota=z*.01+.01*cm*(math.sin(el)+t*math.cos(el))
                return e,r,cota
            if i==93:
                for pos,(codigo,cm) in enumerate(b):
                    if codigo!=5000+lote_este:continue
                    assert cm>0
                    q=retroproyectar(pos%w,pos//w,cm)
                    error,indice=min((distancia_al_prisma(*q,a),k) for k,a in enumerate(apoyos_este))
                    comprobacion_este.append((error,indice))
                assert len(comprobacion_este)>4000 and max(comprobacion_este)[0]<.008
                assert len({k for _,k in comprobacion_este})==6
            if i in control_muro:
                titulo,n_prismas=control_muro[i]
                piezas=referencias_muro[titulo]
                ident=next(c for c,nombre0 in tabla.items() if nombre0==titulo)
                rayos=[]
                for pos,(codigo,cm) in enumerate(b):
                    if codigo!=ident:continue
                    assert cm>0
                    q=retroproyectar(pos%w,pos//w,cm)
                    error,indice=min((distancia_al_prisma(*q,a),k) for k,a in enumerate(piezas))
                    rayos.append((error,indice,pos%w,pos//w))
                assert len(rayos)>2000 and max(rayos)[0]<.006
                visibles=sorted({indice+1 for _,indice,_,_ in rayos})
                assert len(visibles)==n_prismas
                error,indice,x,y=max(rayos)
                bordes.append(dict(camara=v['id'],superficie=titulo,muestras=len(rayos),
                                   prismas_visibles=visibles,maxima_salida_del_volumen_mm=round(1000*error,4),
                                   muestra_extrema=[x,y],prisma_mas_cercano=indice+1))
            for x,y,tipo,etiqueta in pruebas.get(i,[]):
                j0=y*w+x
                codigo,cm=b[j0]
                assert cm>0 and nombre(codigo,tabla)==etiqueta and acabado[j0]==tipo,(i,x,y,cm,nombre(codigo,tabla),etiqueta,acabado[j0],tipo)
                e,r,cota=retroproyectar(x,y,cm)
                bruto=origen[j0][0]
                cantidad=sum(a==bruto for a,_ in origen)
                paños.append(dict(camara=v['id'],muestra=[x,y],superficie=etiqueta,
                                   codigo=f'F{x}_{y}',grupo=tipo,acabado=nombres_acabado[tipo],
                                   profundidad_m=cm/100,este_m=round(437250+e,3),norte_m=round(4572050+r,3),
                                   cota_m=round(900+cota,3),muestras_de_la_seccion=cantidad))
            if i in (47,78,79):
                # Comparar la cara visible del cierre y su sección de colisión.
                x,y,tramo={47:(64,99,39),78:(305,119,47),79:(305,128,46)}[i]
                codigo,cm=b[y*w+x]
                superficie=nombre(codigo,tabla)
                assert cm and superficie=='Tapia de El Salvador'
                e,r,cota=retroproyectar(x,y,cm)
                ficha=prismas[tramo]
                (a0,b0),(a1,b1)=ficha['puntos'][:2]
                u,vv=a1-a0,b1-b0
                t=((e-a0)*u+(r-b0)*vv)/(u*u+vv*vv)
                distancia=math.hypot(e-a0-t*u,r-b0-t*vv)
                assert 0.<t<1. and ficha['Zinferior']<cota<ficha['Zsuperior'] and distancia<.015
                giro.append(dict(camara=v['id'],muestra=[x,y],superficie=superficie,codigo='M'+str(tramo),
                                 tramo=tramo,profundidad_m=cm/100,este_m=round(437250+e,3),
                                 norte_m=round(4572050+r,3),cota_m=round(900+cota,3),
                                 distancia_mm=round(1000*distancia,3),muestras_del_lote=cantidades[codigo]))
            if i in (81,82):
                # El centro de C81 cae en la franja de losas. La muestra
                # inferior discrimina la superficie de adoquín y el banco E3.
                objetivos=[(160,90,'Pavimento P02'),(160,130,'Pavimento P01'),
                           (190,73,'Mobiliario de las plazas')] if i==81 else [(160,90,'Pavimento P05')]
                for x,y,esperado in objetivos:
                    codigo,cm=b[y*w+x]
                    assert cm and nombre(codigo,tabla)==esperado
                    e,r,cota=retroproyectar(x,y,cm)
                    if esperado.startswith('Pavimento'):
                        id=esperado.split()[-1]
                        poligono=next(o['puntos'] for o in leer(datos/'firmes.json') if o['id']==id)
                    else:
                        id='E3'
                        objetos=leer(raiz/'Arte/Referencias/mobiliario_moviles.json')
                        poligono=next(o['puntos'] for o in objetos if o['elemento']==id)
                    assert sum(1 for (i0,j0),(i1,j1) in zip(poligono,poligono[1:]+poligono[:1])
                               if (j0>r)!=(j1>r) and e<i0+(i1-i0)*(r-j0)/(j1-j0))%2==1
                    detalle.append(dict(camara=v['id'],muestra=[x,y],superficie=esperado,codigo=id,
                        profundidad_m=cm/100,este_m=round(437250+e,3),norte_m=round(4572050+r,3),
                        cota_m=round(900+cota,3),muestras_del_lote=cantidades[codigo]))
            for obj in cantidades: nombre(obj,tabla)
            cierres=sum(total for obj,total in cantidades.items() if 3000<=obj<4123)
            fichas.append(dict(**v,z=round(z*.01,5),rumbo=round(rumbo,5),inclinacion=round(pitch,5),datos=comprimir([a,b],acabado,alternativas)))
            def porcentaje(x):return round(x*100/n,4)
            validas=[(da,db) for (_,da),(_,db) in zip(a,b) if da and db]
            antes=sum(db+50<da for da,db in validas)
            despues=sum(da+50<db for da,db in validas)
            aparece=sum(not da and db>0 for (_,da),(_,db) in zip(a,b))
            pierde=sum(not db and da>0 for (_,da),(_,db) in zip(a,b))
            perfil=porcentaje(aparece+pierde)
            dif=porcentaje(antes+despues)
            lotes=sorted(((r,m) for m,r in cantidades.items() if m>=5000 and m not in (7004,7009,7010)),reverse=True)
            mayor=lotes[0] if lotes else (0,0)
            filas.append(dict(id=v['id'],nombre=v['nombre'],este_m=round(437250+este*.01,4),norte_m=round(4572050+norte*.01,4),
                cota_ojo_m=round(900+z*.01,4),focal_mm=v['focal'],sensor_horizontal_mm=36,
                azimut_deg=round(rumbo%360,4),inclinacion_deg=round(pitch,4),
                campo_horizontal_deg=round(hfov,4),campo_vertical_16_9_deg=round(vfov,4),
                muestra_160_90_A=nombre(c[0],tabla),profundidad_A_m=c[1]/100 if c[1] else '',
                muestra_160_90_B=nombre(k[0],tabla),profundidad_B_m=k[1]/100 if k[1] else '',
                B_principal_arquitectura=nombre(mayor[1],tabla),B_arquitectura_principal_pct=porcentaje(mayor[0]),
                B_copas_pct=porcentaje(cantidades[7004]+cantidades[7009]+cantidades[7010]),B_apoyos_pct=porcentaje(cierres),
                B_ramaje_pct=porcentaje(cantidades[7009]+cantidades[7010]),B2_vehiculos_pct=porcentaje(len(alternativas[1])),
                B_sin_contacto_pct=porcentaje(cantidades[0]),B_aparece_pct=porcentaje(aparece),B_desaparece_pct=porcentaje(pierde),
                B_mas_cerca_050_pct=porcentaje(antes),B_mas_lejos_050_pct=porcentaje(despues),
                cambio_total_pct=porcentaje(antes+despues+aparece+pierde),
                B_caliza=estadistica[1],B_enrasada=estadistica[5],B_P01=estadistica[2],
                B_P05=estadistica[3],B_T01=estadistica[4],B_muralla=estadistica[6],
                B_ES01=estadistica[7],B_J01=estadistica[8],B_tono=estadistica[12],B_BA01=estadistica[13],
                B_T02=estadistica[14],B_silleria=estadistica[15],B_torreones=estadistica[16]))
            fichas[-1].update(cambio=dif,silueta=perfil,base=porcentaje(cierres))
            if i<=16:
                controles.append((v['id'],z*.01))
        assert f.read(1)==b''
    assert len(vuelos)==len(controles_vuelo) and min(total_cambios)>0
    print(f'83 OK  P · {2*n*len(fichas)} muestras adicionales de profundidad. '
          f'Al ocultar la vegetación cambian {total_cambios[0]} y al añadir los vehículos {total_cambios[1]}. '
          'C16, C30, C82, C83 y C105 a C107 cotejadas con las tres combinaciones.')
    with (raiz/'Arte/Geometria/Camaras.csv').open(encoding='utf-8-sig',newline='') as f:
        referencias=list(csv.DictReader(f,delimiter=';'))
    desviaciones=[abs(z-float(p['Z'])) for (id,z),p in zip(controles,referencias)]
    assert len(desviaciones)==16 and max(desviaciones)<.005
    assert len(errores_ojo)==len(camaras) and max(errores_ojo)<.0001 and max(errores_frente)<.0002
    print(f'120 OK  Los {len(camaras)} ojos y frentes de Blender difieren como máximo {max(errores_ojo)*1000:.6f} mm y '
          f'{max(errores_frente):.7f}° del cálculo CAM1 a 1,65 m. Error numérico entre modelos.')
    centros={r['id']:(r['muestra_160_90_A'],r['muestra_160_90_B']) for r in filas}
    assert centros['C73']==('Parte 0542','Encuentro de Trigo 7 y 8')
    assert centros['C74']==('Parte 0747','Encuentro de Trigo 7 y 8')
    assert centros['C75']==('Rasante del Ayuntamiento','Pavimento T01')
    assert centros['C05']==('Talud de Barbacana','Remate 0585')
    print('61 OK  Muestras centrales de C73 y C74 en Trigo 7 y 8, C75 en T01 y C05 en el remate 0585.')
    assert centros['C78']==('Parte 0506','Plaza de Eulogio Horcajo')
    assert centros['C79']==('Parte 0507','Plaza de Eulogio Horcajo')
    assert centros['C80']==('Parte 0527','Fernán González 5')
    assert len(giro)==3
    print(f"77 OK  C47, C78 y C79 · tapia del giro. Distancia máxima en planta a la cara del prisma {max(t['distancia_mm'] for t in giro)} mm. Profundidad redondeada al cm.")
    assert len(detalle)==4 and [m['codigo'] for m in detalle]==['P02','P01','E3','P05']
    assert centros['C83']==('Terreno','Pavimento ES01')
    assert centros['C84']==('Parte 0542','Castillo')
    assert centros['C85']==('Parte 0542','Antigua cárcel')
    assert len(paños)==sum(map(len,pruebas.values())) and {o['grupo'] for o in paños}==set(range(len(nombres_acabado)))
    assert centros['C49']==('Parte 0544','Trigo · oeste'),centros['C49']
    for id,parte in [('C90','0489'),('C91','0490'),('C92','0490')]:
        assert centros[id]==('Parte '+parte,'Ladera de Los Fueros')
    assert centros['C93']==('Parte 0396','El Salvador')
    assert centros['C94']==('Parte 0571','Fernán González 12')
    assert centros['C95']==('Parte 0556','Alfonso')
    assert centros['C96']==('Parte 0396','El Salvador')
    assert centros['C97']==('Pie de Fernán González 12','Fernán González 12')
    assert centros['C98']==('Pie de Fernán González 12','Pie de Fernán González 12')
    assert centros['C99']==('Parte 0556','Alfonso')
    assert all(centros[k]==('Sin contacto','Castillo') for k in ('C100','C101','C102'))
    assert centros['C103']==('Terreno','Pretil de Alfonso VI')
    assert centros['C104']==('Terreno','Terreno')
    assert centros['C105']==('Lateral de El Salvador','Pavimento ES01')
    assert centros['C106']==('Desembarco de El Salvador','Pavimento ES01')
    assert centros['C107']==('Parte 0507','Plaza de Eulogio Horcajo')
    assert centros['C108']==('Parte 0540','Castillo')
    assert centros['C109']==('Parte 0542','Castillo')
    assert centros['C110']==('Terreno','Pavimento T02')
    for i in range(111,114): assert centros[f'C{i}']==('Terreno','Calzada de Barbacana BA01')
    assert centros['C114']==('Parte 0759','España 18')
    print("150 OK  C110 a C113 · T02 y Barbacana. C114 · bajo el soporte de España 18.")
    assert [q['camara'] for q in ejes if q['superficie']!=q['sin_vegetacion']]==['C19']
    assert [q['camara'] for q in ejes if q['desviacion_mm']>.6]==['C19','C75','C81','C82','C83','C105','C106','C107','C110','C111','C112','C113']
    assert len(ejes)==len(camaras)-16
    max_error=max(q['desviacion_misma_lamina_mm'] for q in ejes)
    assert max_error<.6,max_error
    print(f'137 OK  {len(ejes)} ejes de Blender frente al cliente. C19 con copas, C107 entre las frondas y diez vistas de firmes con cota de presentación distinta. '
          f'Al aislar estas diferencias la mayor desviación axial es {max_error:.4f} mm.')
    print('138 OK  C99, hastial de Alfonso VI. C100 a C102, frente del Reloj desde tres posiciones de la plaza.')
    assert len(bordes)==5
    print(f'140 OK  C103 a C107 · {sum(q["muestras"] for q in bordes)} reproyecciones sobre el pretil, la peana '
          f'y el murete. Salida máxima del volumen {max(q["maxima_salida_del_volumen_mm"] for q in bordes)} mm.')
    print('141 OK  C107 · Cara 722 con alfa cero. Eulogio a 32,928 m. C108 y C109 · portada y placa del Castillo.')
    print('131 OK  C94 a C98. Centros y diez muestras de Fernán González 12, Vado, El Salvador y tres rasantes.')
    print(f'121 OK  C90 a C92 · Ladera. C93 · {len(comprobacion_este)} muestras del acceso este '
          f'contra los 6 prismas. Máximo {max(comprobacion_este)[0]*1000:.3f} mm fuera del volumen.')
    assert centros['C86']==('Talud de Barbacana','Talud de Barbacana')
    for vista,parte in [('C87','0585'),('C88','0809'),('C89','0584')]:
        assert centros[vista]==('Parte '+parte,'Barbacana')
    print('101 OK  Estaciones C86 a C89. Paramento y merlones, fondos en Barbacana y alzado 0585.')
    print('80 OK  C83 a C85. Centros en ES01, el enlace del Castillo y la Cárcel. '
          f'{len(paños)} puntos de control comprueban sectores y las {len(nombres_acabado)-1} asignaciones de textura en {len(pruebas)} vistas.')
    print('67 OK  C78 a C80 en Eulogio y Fernán González. En C81 y C82 se contrastan las superficies P02, P01, el banco E3 y P05 con sus contornos.')
    stream=io.StringIO()
    salida=csv.DictWriter(stream,fieldnames=filas[0],delimiter=';',lineterminator='\n')
    salida.writeheader()
    salida.writerows(filas)
    digest={f:huella(datos/f) for f in ('Maqueta.spl','Ensayos.spl','Suelo2025.spl','Borde.spl','Camaras.spl','mobiliario_lotes.json','Recorte.spl','Sustituidas.json')}
    info=dict(vistas=len(fichas),ancho=w,alto=h,muestras=2*n*len(fichas),sha256=digest,
              cotejo_hojas_sha256={p.name:huella(p) for p in (f_frondas,f_alfa)},
              ejes=ejes,muestras_adicionales=2*n*len(fichas),comprobaciones_vuelo=vuelos,
              cambios_al_ocultar_vegetacion=total_cambios[0],cambios_al_anadir_coches=total_cambios[1],
              comprobaciones_plaza=detalle,comprobaciones_tapia=giro,comprobaciones_acabados=paños,
              comprobaciones_muretes=bordes,
              maxima_diferencia_ojos_c01_c16_blender_m=round(max(desviaciones),7),
              maxima_diferencia_xyz_blender_mm=round(max(errores_ojo)*1000,6),
              maxima_diferencia_eje_blender_grados=round(max(errores_frente),7),
              levante_c93=dict(muestras=len(comprobacion_este),maxima_distancia_mm=round(max(comprobacion_este)[0]*1000,4),
                               por_prisma=[sum(i==k for _,i in comprobacion_este) for k in range(len(apoyos_este))]),
              metodo='Comparación catastral A y estudios B a igual cota de rasante 2025 y ojo a 1,65 m. Sensor 36 mm. Caras opacas por ambas caras, centro de celda, umbral >0,5 m de cambio axial o contacto que aparece o desaparece. Intervalo de registro 0,04 a 655,35 m, se satura la profundidad en el límite superior. Se identifican los sectores con mapas de piedra y pavimento. Sin render, evaluación de materiales, personajes ni aceptación topográfica.')
    html=(destino/'visibilidad.plantilla').read_text(encoding='utf-8')
    data=json.dumps(dict(tabla=tabla,fichas=fichas,ejes=ejes),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    html=html.replace('/*RESULTADOS*/',data)
    for nombre_archivo,contenido in [('Visibilidad.csv',stream.getvalue()),('Visibilidad.json',json.dumps(info,ensure_ascii=False,indent=2)),('Visibilidad.html',html)]:
        path=destino/nombre_archivo
        if '--comprobar' in sys.argv:
            assert path.read_text(encoding='utf-8')==contenido,f'Regenerar {nombre_archivo}'
        else:path.write_text(contenido,encoding='utf-8')
    print(f'Vistas · C01–C16 a 1,65 m, discrepancia máxima frente a las cotas redondeadas de Blender {max(desviaciones)*1000:.3f} mm. Sin comprobación de campo.')

if __name__=='__main__':producir(Path(sys.argv[1]))
