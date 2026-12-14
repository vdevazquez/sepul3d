"""Comparador HTML local. La opción de presentación transporta siempre los PNG originales."""
from pathlib import Path
import argparse,base64,csv,hashlib,io,json,zipfile,html
D=Path(__file__).resolve().parent
def leer(p):return json.loads((D/p).read_bytes())
def coma(x,n=2):return f'{x:.{n}f}'.replace('.',',')
def enlaces():
    def datos(p):return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter=';'))
    fuentes=datos(D.parent.parent/'Referencias/Fotografias.csv')
    camaras=datos(D.parent/'Frentes/Bordes/Pavimento/OpticaPuertas/Fuentes.csv')
    pos=[(q['titulo'],q['autor'],q['origen'],q['licencia'],q['condiciones'])for q in fuentes if q['archivo'].split('/')[-1]in ['salv2011.jpg','portico.jpg','abside.jpg','sanabside.jpg','sanexterior.jpg','vista2017.jpg']]
    pos.extend((q['titulo'],q['autor'],q['ficha'],q['licencia'],q['licencia_url'])for q in camaras if int(q['id'])in [4,25,28,41])
    txt=['<a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>','<a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>','<a href="https://centrodedescargas.cnig.es/CentroDescargas/detalleArchivo?sec=12911462">LiDAR del CNIG</a>']
    for t,a,f,l,u in pos:
        assert f.startswith('https://commons.wikimedia.org/')and u.startswith('https://creativecommons.org/')
        txt.append(f'<a href="{html.escape(f)}" title="{html.escape(t)}">{html.escape(a)}</a> · <a href="{html.escape(u)}">{html.escape(l)}</a>')
    return '<details><summary>Créditos y enlaces de consulta</summary>'+'<br>'.join(txt)+'</details>'
vistas=[
 ('Paseo_9','Subida','Marcha en primera persona','A 77,73 m del teatro, la guía de marcha se mantiene en el costado de la calle. El ensayo afecta solo a los fragmentos con datos de altura a sus dos lados.'),
 ('Bota_15','Talón','Primera línea de piedra','Vista a ras de bota con luz de tarde. El cuerpo conserva la trayectoria anterior mientras la suela se apoya sobre la cara alta del canto.'),
 ('Bota2_9','Puntera','Tercera línea de piedra','La puntera queda sobre el borde y el talón baja hacia la pendiente inferior. La sombra de contacto sigue la superficie dibujada.'),
 ('Vuelta_15','Bajada','Marcha de regreso','Al descender, buena parte de la cara vertical queda oculta por la piedra superior. La diferencia entre las dos imágenes se aprecia mejor en primer término.'),
 ('Centro_15','Centro','Vista hacia la iglesia','La cámara de inspección está a 1,65 m del suelo. La esquina del cuarto fragmento se interrumpe al agotarse los datos. Los dos laterales requieren observación de campo.'),
 ('Bota_9','Talón · mañana','Primera línea de piedra','Misma cámara de la primera línea de piedra con la iluminación de la mañana. Comprueba el encuentro entre el talón, el canto y su sombra.'),
 ('Centro_9','Centro · mañana','Vista hacia la iglesia','Misma cámara de inspección con luz de mañana. El final de la canaleta y la extensión real de los peldaños siguen sin medir.')]
def contenido(embebido=False,n=7):
    d=leer('Vistas_apoyo.json')['variantes']
    e=leer('Respaldo.json')['estimacion'];p=leer('Prueba_visible.json')['piezas']
    rows=[]
    for k,(c,z,m)in enumerate(zip(e['centros'],e['altura'],p)):
        a,b=m['intervalo_d']
        rows.append(f'<tr><td>{k+1}</td><td>{coma(c)} m</td><td>{coma(z*100,1)} cm</td><td>{coma(b-a)} m</td></tr>')
    def src(u):
        f=D/'Apoyo'/u['nombre'];raw=f.read_bytes()
        assert hashlib.sha256(raw).hexdigest()==u['sha256']
        if embebido:return 'data:image/png;base64,'+base64.b64encode(raw).decode('ascii')
        return f.relative_to(D).as_posix()
    q=[]
    for k,b,t,z in vistas[:n]:
        a,r=[d[k1]['imagenes'][k]for k1 in ['Prueba','Perfil']]
        assert all(a[x]==r[x]for x in ('camara','p','sol','hora_solar','fov','progresiva','rumbo'))
        q.append(dict(boton=b,nombre=t,nota=z,hora=a['hora_solar'],punto=coma(a['progresiva']),cantos=src(a),perfil=src(r)))
    out=(D/'comparador.htm').read_text().replace('@@FILAS@@',''.join(rows)).replace('@@DATOS@@',json.dumps(q,ensure_ascii=False)).replace('@@CREDITOS@@',enlaces())
    return out.encode()
def paquete(ruta):
    for n in (7,6,5,4):
        out=contenido(True,n)
        file=io.BytesIO()
        with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
            item=zipfile.ZipInfo('Subida.html',(2026,12,14,6,0,0));item.compress_type=zipfile.ZIP_DEFLATED;item.external_attr=0o644<<16
            z.writestr(item,out)
        raw=file.getvalue()
        print(n,'parejas',len(raw),'bytes')
        if len(raw)<9900000:
            ruta.write_bytes(raw)
            with zipfile.ZipFile(ruta)as z:assert z.testzip()is None and z.read('Subida.html')==out
            print(ruta,hashlib.sha256(raw).hexdigest())
            return
    raise RuntimeError('Tamaño de archivo no previsto')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--zip',type=Path)
    a=p.parse_args()
    (D/'Comparar.html').write_bytes(contenido())
    if a.zip:paquete(a.zip)
