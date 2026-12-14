"""Transportar la visita íntegra sin pérdida de resolución.
Los datos comunes sirven también a las visitas previas que contengan
exactamente esos mismos ocho bloques. No se procesa ninguna instrucción
del archivo elegido. Tanto el origen como el resultado se verifican.
"""
from ampliar import raiz,plano,sha,b64
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED,ZIP_STORED
import hashlib,sys,json,base64,re,gzip
def paquete(dst,files):
    nombre=dst.name
    assert re.fullmatch(r'[A-Za-z0-9._-]{1,80}',nombre)
    files['CONTENIDO.sha256']=''.join(sha(v)+'  '+k+'\n'for k,v in files.items()).encode()
    dst.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(dst,'w')as z:
        for k,v in files.items():
            zi=ZipInfo(k,(2026,12,14,0,0,0));zi.create_system=3;zi.external_attr=0o100644<<16
            z.writestr(zi,v,compress_type=ZIP_STORED if k.endswith('.dat')else ZIP_DEFLATED,compresslevel=9)
    with ZipFile(dst)as z:
        assert z.testzip() is None
        assert files=={k:z.read(k)for k in z.namelist()}
    print(dst.name,dst.stat().st_size,sha(dst.read_bytes()))
def plantilla():
    original=(raiz/'Herramientas/ampliar.html').read_text(encoding='utf-8')
    inicio=original[:original.index('<h1>')]
    inicio=inicio.replace('Ampliar la visita','Abrir la visita')
    inicio=re.sub(r'body:before\{.*?\}', '''body{background:radial-gradient(ellipse at 95% 0%,#a83c57,transparent 55%),radial-gradient(ellipse at 83% 92%,#145861,transparent 54%),#100e1d}
.trama{width:90%;height:100%;position:fixed;right:-14%;top:0;z-index:-1;mask-image:linear-gradient(to right,transparent 0%,#0003 29%,#000 74%)}
@media(max-width:980px){.trama{opacity:.22;right:0;width:100%}}''',inicio)
    inicio=inicio.replace('<body><main>','<body>'+plano()+'<main>')
    inicio=inicio.replace('</style>',(raiz/'Herramientas/abrir.css').read_text(encoding='utf-8')+'</style>')
    for nombre in ['Manrope','BarlowCondensed']:
        inicio=inicio.replace('/*'+nombre+'*/',b64((raiz/'PrototipoWeb/Tipografia'/(nombre+'.woff2')).read_bytes()))
    return inicio+(raiz/'Herramientas/abrir.html').read_text(encoding='utf-8')
def crear(alta,base,actual):
    with ZipFile(alta)as z:
        h=z.read('Visitar.html')
        t=json.loads(z.read('Territorio.json'))
        assert t['ortofoto_cm']==25
        files={k:z.read(k)for k in z.namelist() if k not in ['Visitar.html','CONTENIDO.sha256']}
    lotes={m[0]:m.start()for m in re.finditer(rb'[a-zA-Z0-9+/=]{2000,}',h)}
    # Las seis imágenes IGN, la malla de 1,25 m y el lote base de luz.
    pedidos=set(t['sha256'].values())|{t['terreno']['sha256'],'0d47962e1738ee050dbd54dc324e918d98ac40a45cf4d672fdfbe3f8224adceb'}
    activos=[]
    for b,i in lotes.items():
        if len(b)<400000:continue
        k=base64.b64decode(b,validate=True)
        if sha(k) in pedidos:
            pedidos.remove(sha(k));activos.append((k,b,i))
    assert not pedidos,pedidos
    activos.sort(key=lambda p:-len(p[0]))
    assert len(set(len(b)for k,b,i in activos))==len(activos)==8
    ref=[[len(k),sha(b)] for k,b,i in activos]
    datos=b''.join(p[0]for p in activos)
    info={'formato':'Ocho bloques binarios contiguos, de mayor a menor, por su longitud en bytes. Seis imágenes JPEG del IGN y SCNE, el relieve y un bloque de oclusión en Zstandard. No se ejecuta código de este archivo.',
          'datos':[dict(formato='JPEG' if k[:2]==b'\xff\xd8' else 'Zstandard',bytes=len(k),sha256=sha(k))for k,b,i in activos]}
    paquete(base,{'Terreno.dat':datos,'Terreno.json':(json.dumps(info,ensure_ascii=False,indent=2)+'\n').encode(),
        'FUENTES.txt':('FUENTES\n'+files['VISITAR.txt'].decode().split('\nFUENTES\n')[-1]).encode(),
        'LEEME.txt':('SEPÚLVEDA · Datos comunes a las visitas de la villa\n\n'
          'Conserva este ZIP. Abre Abrir.html de la actualización y elige '+base.name+' o Terreno.dat.\n\n'
          'Ortofotos PNOA MA © IGN y SCNE. Vuelos de distintas fechas.\n'
          'Relieve derivado de LiDAR PNOA 2025 y datos de IGN y SCNE.\n'
          'La licencia, los créditos y los controles completos acompañan a la visita.\n').encode()})
    with ZipFile(base)as z:
        q=z.getinfo('Terreno.dat')
        assert q.header_offset==0 and q.compress_type==ZIP_STORED
        offset=30+len(q.filename)
        assert base.read_bytes()[offset:offset+len(datos)]==datos
    tramos=[]
    partes=bytearray()
    a=0
    for i,(k,b,j)in sorted(enumerate(activos),key=lambda p:p[1][2]):
        assert j>=a
        tramos.extend([[-1,j-a],[i,len(b)]])
        partes.extend(h[a:j]);a=j+len(b)
    tramos.append([-1,len(h)-a]);partes.extend(h[a:])
    etiquetas=dict(zip=sha(base.read_bytes()),dat=sha(datos),offset=offset,longitud=len(datos),ref=ref,tramos=tramos,n=len(h),sha=sha(h))
    pagina=plantilla().replace('/*BASE*/',base.name).replace('/*DATOS*/',json.dumps(etiquetas,separators=(',',':'))).replace('/*NUEVOS*/',b64(gzip.compress(partes,9,mtime=0)))
    abrir=('SEPÚLVEDA · VISITA LIBRE HD\n\n'
      '1. Extrae esta actualización y abre Abrir.html en Chrome o Edge de escritorio.\n'
      '2. Elige '+base.name+' directamente o su Terreno.dat si ya lo extrajiste. También puedes elegir el Visitar_HD.html de Ortigales.\n'
      '3. Pulsa Entrar en Sepúlveda o guarda Visitar_HD.html para abrir la visita de nuevo sin montar los archivos.\n\n'
      'El navegador coteja la imagen, el terreno y la luz. Solo se utilizan datos locales.\n'
      'Consulta los controles, fuentes y límites en VISITAR.txt.\n\n'
      'Firma SHA-256 de Visitar_HD.html\n'+sha(h)+'\n')
    paquete(actual,{'Abrir.html':pagina.encode(),'ABRIR.txt':abrir.encode(),**files})
    assert max(actual.stat().st_size,base.stat().st_size)<=10*1024*1024,'Excede el canal de archivos de 10 MiB'
if __name__=='__main__':crear(*map(Path,sys.argv[1:4]))
