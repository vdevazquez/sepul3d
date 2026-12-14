"""Edición HD descargable como ampliación de la visita ligera sin duplicar mallas ni terreno.
python Herramientas/ampliar.py Ligera.zip Alta.zip Ampliar.zip [--revision] [--compacto]
Se cambia la resolución de una misma visita. --revision permite cambios en las mallas
y la programación. En ambos casos se verifica el HTML binario final.
"""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import base64,gzip,sys,json,hashlib,re
raiz=Path(__file__).resolve().parents[1]
def sha(a):return hashlib.sha256(a).hexdigest()
def b64(a):return base64.b64encode(a).decode('ascii')
def diferencias(a,b,base=32):
    """Tramos exactos del original, con las posiciones en bytes sobre el HTML.
    Los datos largos (Glb, fotos y cotas) se resuelven por igualdad completa.
    Las cadenas cortas permiten reutilizar geometría y código entre revisiones.
    Sólo se guardan referencias al documento de origen, nunca se ejecuta.
    """
    rx=re.compile(b'[a-zA-Z0-9+/=]{2000,}')
    bloques={m[0]:m.start()for m in rx.finditer(a)}
    def huecos(a):
        x=0
        for m in rx.finditer(a):
            yield x,m.start()
            x=m.end()
        yield x,len(a)
    i=0
    z=bytearray()
    instrucciones=[]
    dic={a[j:j+base]:j for p,q in huecos(a)for j in range(p,q-base+1,3)}
    def emitir(fin,desde,n):
        nonlocal i
        if i<fin:
            instrucciones.append([1,len(z),fin-i])
            z.extend(b[i:fin])
        if n:instrucciones.append([0,desde,n])
        i=fin+n
    def texto(p,q):
        j=p
        while j<=q-base:
            x=dic.get(b[j:j+base])
            if x is None:
                j+=1
                continue
            n=base
            while j+n+512<=q and a[x+n:x+n+512]==b[j+n:j+n+512]:n+=512
            while j+n<q and x+n<len(a) and a[x+n]==b[j+n]:n+=1
            while j>i and x and a[x-1]==b[j-1]:
                x-=1
                j-=1
                n+=1
            emitir(j,x,n)
            j=i
    j=0
    for m in rx.finditer(b):
        texto(j,m.start())
        x=bloques.get(m[0])
        if x is not None:emitir(m.start(),x,len(m[0]))
        j=m.end()
    texto(j,len(b))
    emitir(len(b),0,0)
    assert b''.join([a,z][k][p:p+n]for k,p,n in instrucciones)==b
    return instrucciones,z
def plano():
    """Fondo vectorial de la pantalla de ampliación, oblicuo y sin rotulación."""
    base=raiz/'BaseOriginal/Base_Sepulveda'
    def leer(p):return json.loads(p.read_bytes())
    def puntos(lista):
        return 'M'+' '.join('%d %d'%(round(x),round(-y))for x,y in lista)
    edificios=[]
    for _,p in leer(base/'Volumenes_Catastro.json'):
        x,y=p[0][0]
        if -496<x<410 and -375<y<708:edificios.extend(puntos(t)+'Z'for t in p)
    grises=[];trazas=[]
    for _,clase,t,*_ in leer(base/'Calles_OSM.json'):
        (grises if clase in ['path','footway','steps','track']else trazas).append(puntos(t))
    agua=''.join(puntos(h['nodos'])for h in leer(raiz/'Arte/Calles/Cauces_OSM.json')['cauces'])
    hitos=leer(base/'Hitos_OSM.json')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" class="trama" viewBox="-505 -540 980 840" preserveAspectRatio="xMidYMid slice">',
         '<g transform="rotate(19)"><path fill="#ffc48e" fill-opacity=".29" fill-rule="evenodd" d="'+''.join(edificios)+'"/>',
         '<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path stroke="#7cf9f0" stroke-opacity=".38" stroke-width="10" d="'+agua+'"/>',
         '<path stroke="#ffbac5" stroke-width="1.7" stroke-opacity=".55" stroke-dasharray="4 4" d="'+''.join(grises)+'"/>',
         '<path stroke="#ffe0bd" stroke-width="3.3" stroke-opacity=".75" d="'+''.join(trazas)+'"/></g>']
    for i,tono in [(8,'#ffb36b'),(5,'#66fff0'),(11,'#ff639d'),(4,'#ff639d')]:
        _,x,y,_=hitos[i]
        svg.append(f'<g transform="translate({x} {-y})" fill="{tono}"><circle r="33" fill-opacity=".22"/><circle r="17" stroke="#1b1528" stroke-width="3"/><circle r="8" fill="#151326"/></g>')
    return ''.join(svg)+'</g></svg>'
def separar(b):
    """Los grandes tramos base64 ya corresponden a binarios comprimidos.
    Se almacenan tal cual y la parte de texto se comprime una sola vez.
    """
    s=bytearray();r=bytearray();j=0;mapa=[]
    for m in re.finditer(rb'[a-zA-Z0-9+/=]{2000,}',b):
        if j<m.start():
            mapa.append([1,len(s),m.start()-j])
            s.extend(b[j:m.start()])
        mapa.append([0,len(r),len(m[0])])
        r.extend(m[0])
        j=m.end()
    if j<len(b):
        mapa.append([1,len(s),len(b)-j])
        s.extend(b[j:])
    assert b''.join([r,s][k][i:i+n]for k,i,n in mapa)==b
    return json.dumps(mapa,separators=(',',':')),r.decode('ascii'),b64(gzip.compress(s,9,mtime=0))
def crear(origen,fin,destino,revision=False,compacto=False,juego=None):
    with ZipFile(origen) as z,ZipFile(fin)as f:
        inicial=z.read('Visitar.html')
        alta=f.read('Visitar.html')
        assert json.loads(f.read('Territorio.json'))['ortofoto_cm']==25
        assert json.loads(z.read('Territorio.json'))['ortofoto_cm']==100
        if not revision:
            assert z.read('geometria-visita.json')==f.read('geometria-visita.json')
            assert z.read('capas-visita.json')==f.read('capas-visita.json')
        persistir={k:f.read(k) for k in f.namelist() if k not in ['Visitar.html','CONTENIDO.sha256']}
    bloques,nuevos=diferencias(inicial,alta)
    paquete=origen.read_bytes()
    with ZipFile(origen)as z:
        h=z.getinfo('Visitar.html')
        assert h.compress_type==ZIP_DEFLATED
        l=h.header_offset
        offset=l+30+int.from_bytes(paquete[l+26:l+28],'little')+int.from_bytes(paquete[l+28:l+30],'little')
        tam=h.compress_size
    nombre=Path(origen).name
    assert re.fullmatch(r'[A-Za-z0-9._-]{1,80}',nombre)
    cabecera=dict(bytes=max(len(paquete),len(inicial)),origen=sha(inicial),final=sha(alta),zip=sha(paquete),n=len(alta),tramos=bloques,desplazar=offset,longitud=tam)
    if juego:
        with ZipFile(juego) as a:
            ejecutable=a.read('Jugar.html')
            assert a.read('geometria.json')==persistir['geometria-visita.json']
            assert a.read('capas.json')==persistir['capas-visita.json']
            for k in a.namelist():
                if k!='Jugar.html':persistir['Jugar/'+k]=a.read(k)
        partes,extras=diferencias(alta,ejecutable)
        cabecera['juego']=dict(inicio=len(nuevos),tramos=partes,n=len(ejecutable),final=sha(ejecutable))
        nuevos.extend(extras)
        with ZipFile(fin)as f:persistir['Visita/CONTENIDO.sha256']=f.read('CONTENIDO.sha256')
    tip=raiz/'PrototipoWeb/Tipografia'
    plantilla=(raiz/'Herramientas/ampliar.html').read_text(encoding='utf8')
    foto=raiz/'Arte/Referencias/IGN/Villa/Campo750.jpg'
    if compacto:
        # Diferenciales en bytes sobre el origen. Los tramos nuevos son siempre contiguos.
        def comprimir(m):
            out=bytearray()
            def var(n):
                assert n>=0
                while n>127:
                    out.append((n&127)|128)
                    n>>=7
                out.append(n)
            u=v=0
            for k,p,n in m['tramos']:
                var(2*n+k)
                if k:
                    assert p==v
                    v+=n
                else:
                    d=p-u
                    var(2*abs(d)-(d<0))
                    u=p+n
            m['tramos']=b64(gzip.compress(out,9,mtime=0))
        comprimir(cabecera)
        if juego:comprimir(cabecera['juego'])
        plantilla=plantilla.replace('const origen=',"""async function expandir(lineas){
 const r=await descomprimir(Uint8Array.from(atob(lineas),c=>c.charCodeAt(0)),'gzip')
 let i=0,u=0,v=0
 function tomar(){
   let num=0,w=1
   while(i<r.length){const b=r[i++];num+=(b&127)*w;if(b<128)return num;w*=128}
   throw Error('Índice truncado')
 }
 const m=[]
 while(i<r.length){
   const h=tomar(),n=Math.floor(h/2)
   if(h&1){m.push([1,v,n]);v+=n}
   else{const delta=tomar(),p=u+(delta&1?-(delta+1)/2:delta/2);m.push([0,p,n]);u=p+n}
 }
 return m
}
const origen=""").replace('of origen.tramos)', 'of await expandir(origen.tramos))')
        mapa,largo,corto=separar(nuevos)
        plantilla=plantilla.replace('/*PAISAJE*/','').replace('/*NUEVOS*/',corto)
        plantilla=plantilla.replace('const origen=',"const tramos="+mapa+",literal='"+largo+"'\nconst origen=")
        plantilla=plantilla.replace("const datos=[a,await descomprimir(z,'gzip')]",'''const txt=await descomprimir(z,'gzip'),bruto=new TextEncoder().encode(literal)
 const nuevos=new Uint8Array(txt.length+bruto.length)
 let j=0
 for(const [k,p,n]of tramos){nuevos.set((k?txt:bruto).subarray(p,p+n),j);j+=n}
 const datos=[a,nuevos]''')
        plantilla=re.sub(r'body:before\{.*?\}', '''body{background:radial-gradient(ellipse at 98% 0%,#b84452,transparent 58%),radial-gradient(ellipse at 78% 96%,#184357,transparent 50%),#100e1d}
.trama{width:89%;height:100%;position:fixed;right:-18%;top:0;z-index:-1;mask-image:linear-gradient(to right,transparent 0%,#0004 24%,#000 56%)}
@media(max-width:980px){.trama{opacity:.23;right:0;width:100%}}''',plantilla)
        plantilla=plantilla.replace('<body><main>', '<body>'+plano()+'<main>')
        plantilla=plantilla.replace('Ortofoto del IGN y SCNE.','Plano en segundo término del Catastro y © OpenStreetMap, ODbL 1.0. Ortofoto del IGN y SCNE.')
    if juego:
        plantilla=plantilla.replace('</style>', '''#alternativa{display:block;color:#cecedf;font-size:13px;margin:6px 0 23px}
#alternativa a{background:transparent;color:#9beadd;font:750 14px Manrope;min-height:44px;padding:0 6px;text-decoration:underline;text-underline-offset:4px}
</style>''')
        plantilla=plantilla.replace('<small>', '''<div id="alternativa" hidden>Acceso opcional al juego con la misma cartografía. <a id="guardarJuego" download="Jugar.html">Guardar Jugar.html</a></div>
<small>''',1)
        plantilla=plantilla.replace(' enlace.href=',""" const juego=origen.juego,parte=datos[1].subarray(juego.inicio),copia=new Uint8Array(juego.n)
 let posicion=0
 for(const [k,p,n]of juego.tramos){copia.set((k?parte:html).subarray(p,p+n),posicion);posicion+=n}
 if(posicion!==juego.n||await firma(copia)!==juego.final)throw Error('El segundo archivo no coincide. Vuelve a descargar la ampliación.')
 document.getElementById('guardarJuego').href=URL.createObjectURL(new Blob([copia],{type:'text/html;charset=utf-8'}))
 document.getElementById('alternativa').hidden=false
 enlace.href=""")
    if compacto:plantilla=plantilla.replace('of juego.tramos)','of await expandir(juego.tramos))')
    html=(plantilla.replace('/*EDICION*/',nombre).replace('/*CABECERA*/',json.dumps(cabecera,separators=(',',':')))
     .replace('/*NUEVOS*/',b64(gzip.compress(nuevos,compresslevel=9,mtime=0)))
     .replace('/*PAISAJE*/',b64(foto.read_bytes())))
    if revision:
        html=html.replace('Amplía la ortofoto a 25 cm por píxel en toda la villa.','Actualiza el modelo 3D de la villa y amplía la ortofoto a 25 cm por píxel.').replace('El relieve, los modelos y los controles son los mismos que en la edición ligera.','El resultado integra los cambios de geometría, accesos y materiales.')
    for fuente in ['Manrope','BarlowCondensed']:
        html=html.replace('/*'+fuente+'*/',b64((tip/(fuente+'.woff2')).read_bytes()))
    files={'Ampliar.html':html.encode('utf8'),'ABRIR.txt':(
      'SEPÚLVEDA · VISITA LIBRE EN ALTA RESOLUCIÓN\n\n'
      '1. Extrae este ZIP. Abre Ampliar.html en Chrome o Edge de escritorio.\n'
      '2. Elige '+nombre+' o el Visitar.html que contiene.\n'
      '3. Guarda y abre Visitar_HD.html. Puedes utilizarlo sin conexión.\n\n'
      'Se verifican el origen y el resultado mediante SHA-256. No hace falta instalar nada.\n'
      'La siguiente vez puedes abrir directamente Visitar_HD.html.\n\n'
      'ZIP ligero   '+cabecera['zip']+'\n'
      'Visitar.html '+cabecera['origen']+'\n'
      'Versión HD   '+cabecera['final']+'\n').encode(),**persistir}
    if juego:files['ABRIR.txt']+='\nPuedes guardar también Jugar.html con el mapa de esta edición. Ambas descargas son independientes tras la ampliación.\n'.encode()
    files['CONTENIDO.sha256']=''.join(sha(v)+'  '+k+'\n'for k,v in files.items()).encode()
    destino.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(destino,'w')as z:
        for nombre,data in files.items():
            zi=ZipInfo(nombre,(2026,12,14,0,0,0));zi.create_system=3;zi.external_attr=0o100644<<16
            z.writestr(zi,data,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(destino)as z:assert z.testzip() is None
    print(destino.name,destino.stat().st_size,sha(destino.read_bytes()),len(bloques),len(alta)-len(nuevos))
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    for n in ('origen','fin','destino'):parser.add_argument(n,type=Path)
    parser.add_argument('--revision',action='store_true')
    parser.add_argument('--compacto',action='store_true',help='Fondo vectorial y almacenamiento directo de los tramos largos en base64')
    parser.add_argument('--juego',type=Path,help='Añadir el otro ejecutable de la misma edición, reutilizando la villa')
    crear(**vars(parser.parse_args()))
