"""Paquete independiente de la villa, sin partidas ni módulo narrativo."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import hashlib,sys,json
root=Path(__file__).resolve().parents[1]
dst=Path(sys.argv[1]).resolve();dst.parent.mkdir(parents=True,exist_ok=True)
web=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else root/'PrototipoWeb'
files={}
for f in ['Visitar.html','VISITAR.txt','THREE-LICENSE.txt','FZSTD-LICENSE.txt','geometria-visita.json','capas-visita.json']:
    files[f]=((web if f.endswith(('.html','.json')) else root/'PrototipoWeb')/f).read_bytes()
import base64
ign=root/'Arte/Referencias/IGN/Villa'
villa=root/'Arte/Villa/Exterior'
presentes=[f for f in sorted(ign.glob('*.jpg')) if base64.b64encode(f.read_bytes()) in files['Visitar.html']]
if presentes:
    mayor=any(f.name=='NO3016.jpg'for f in presentes)
    nombres=['NE3016','NO3016','SE3016','SO3016','Campo2500'] if mayor else ['1500','Campo750']
    assert sorted(f.stem for f in presentes)==sorted(nombres)
    files['VISITAR.txt']=files['VISITAR.txt'].replace(b'VISITA LIBRE',('VISITA LIBRE · '+('ALTA RESOLUCIÓN' if mayor else 'EDICIÓN LIGERA')).encode())
    contenido=dict(capa='PNOA MA, IGN / SCNE',ortofoto_cm=25 if mayor else 100,centro_cm=25,
      sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [*presentes,ign.parent/'PNOA_2023_07_25cm.jpg']},
      terreno=json.loads((villa/'Terreno.json').read_text(encoding='utf-8')),
      cubiertas=json.loads((villa/'Cobertura.json').read_text(encoding='utf-8'))['modelo'])
    if (villa.parent/'Faldones/Capa.json').exists():
        tabla=(villa.parent/'Faldones/Capa.json').read_bytes()
        resumen=json.loads((villa.parent/'Faldones/Resumen.json').read_text(encoding='utf-8'))
        assert hashlib.sha256(tabla).hexdigest()==resumen['sha256']
        assert all(bloque.encode()in files['Visitar.html'] for bloque in json.loads(tabla).values()),'Faltan planos de cubierta'
        contenido['faldones']=resumen
    if (villa.parent/'Vegetacion/Lecturas.json').exists():
        ramas=json.loads((villa.parent/'Vegetacion/Ramas.json').read_text(encoding='utf-8'))
        assert ramas['datos'].encode() in files['Visitar.html'],'No está la tabla de vegetación'
        contenido['vegetacion']=json.loads((villa.parent/'Vegetacion/Lecturas.json').read_text(encoding='utf-8'))
        contenido['alzados']=json.loads((villa/'Alzados.json').read_text(encoding='utf-8'))
        if any(i['lote']=='Castron_ensayo'for i in contenido['alzados']):
            corr=json.loads((villa.parent/'Castron/Copas.json').read_text(encoding='utf-8'))
            contenido['vegetacion']['grupos_en_visita']=contenido['vegetacion']['grupos']+1
            contenido['vegetacion']['ajuste_castron']=corr
            contenido['vegetacion']['ajuste_pena']=dict(copa=[-99.875,487.09375],pie=[-99.604489,486.352948],muestras=22)
        if any(i['lote']=='Ortigales_ensayo'for i in contenido['alzados']):
            calle=villa.parent/'Ortigales'
            leer=lambda k:json.loads((calle/(k+'.json')).read_text(encoding='utf-8'))
            datos=leer('Topografia')
            assert datos['lienzo'].encode() in files['Visitar.html'],'No está la rasante de las pasarelas'
            contenido['vegetacion']['ajuste_ortigales']=leer('Ramaje')
            contenido['ortigales']=dict(dominio=leer('Dominio'),pasos=leer('Accesos')['pasos'],contraste=leer('Apoyos'))
        if any(i['lote']=='Pares_ensayo'for i in contenido['alzados']):
            acera=villa.parent/'Pares'
            foto=lambda k:json.loads((acera/(k+'.json')).read_text(encoding='utf-8'))
            assert foto('Topografia')['lienzo'].encode() in files['Visitar.html'],'No está la rasante del frente par'
            acceso=foto('Paso')
            contenido['pares']=dict(dominio=foto('Dominio'),paso=acceso['escalera'],cierres=len(acceso['cierres']),contraste=foto('Control'))
            cobertura=foto('../Casco/Control')
            lotes={p['archivo'].split('/')[-1]:p for p in json.loads(files['geometria-visita.json'])}
            assert lotes['Casco_2025.glb']['sha256']==cobertura['sha256']
            assert lotes['Pares_ensayo.glb']['sha256']==hashlib.sha256((villa.parent/'Pares_ensayo.glb').read_bytes()).hexdigest()
            contenido['casco']={k:cobertura[k]for k in ('sha256','sha256_origen','sectores','retirados','partes','triangulos')}
            if (villa.parent/'Canales/Canales.json').exists():
                tonos=foto('../Casco/Orientaciones')
                canales=foto('../Canales/Estudio')
                assert tonos['geometria']==cobertura['sha256']
                assert all(lotes[Path(r['archivo']).name]['sha256']==r['sha256']for r in canales['modelos_origen'].values())
                for rubro,r,tabla,detalle in [('canales',canales,'Canales/Canales.json','modelos_origen'),('orientaciones',tonos,'Casco/Tonos.json','detalle')]:
                    datos=(villa.parent/tabla).read_bytes()
                    assert hashlib.sha256(datos).hexdigest()==r['sha256']
                    contenido[rubro]={k:v for k,v in r.items()if k!=detalle}
            for datos in contenido['alzados']:
                assert set(map(int,datos['cimas']))==set(datos['partes'])
                assert max(datos['cimas'].values())<=datos['cima']+.002
        nombres={f['archivo'].split('/')[-1] for f in json.loads(files['geometria-visita.json'])}
        assert all(alzado['lote']+'.glb' in nombres for alzado in contenido['alzados']),nombres
    files['Territorio.json']=(json.dumps(contenido,indent=2,ensure_ascii=False)+'\n').encode()
for f in ['Calles_OSM.json','Hitos_OSM.json']:
    files['Datos_OSM/'+f]=(root/'BaseOriginal/Base_Sepulveda'/f).read_bytes()
files['Datos_OSM/Atributos_OSM.json']=(root/'Arte/Calles/Atributos_OSM.json').read_bytes()
for f in ['BarlowCondensed-OFL.txt','Manrope-OFL.txt']:
    files['Tipografia/'+f]=(root/'PrototipoWeb/Tipografia'/f).read_bytes()
files['Datos_OSM/Cauces_OSM.json']=(root/'Arte/Calles/Cauces_OSM.json').read_bytes()
files['CONTENIDO.sha256']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in files.items()).encode()
with ZipFile(dst,'w') as z:
    for k,v in files.items():
        zi=ZipInfo(k,(2026,12,14,0,0,0));zi.create_system=3;zi.external_attr=0o100644<<16
        z.writestr(zi,v,compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(dst,'r') as z:
    assert z.testzip() is None
    for n in z.namelist():
        if n.endswith('.json'):json.loads(z.read(n))
    assert {n:z.read(n) for n in z.namelist()}==files
print(dst,dst.stat().st_size,hashlib.sha256(dst.read_bytes()).hexdigest())
