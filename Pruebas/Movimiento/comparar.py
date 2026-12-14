"""Comparación a escala y tiempo nativos de dos recorridos de teclado.

Se rotulan las franjas superior e inferior. Ningún texto pisa los dos
lienzos. Se leen las pulsaciones y la velocidad de cada paso grabado.
"""
import argparse,hashlib,json,subprocess,tempfile
from pathlib import Path
from itertools import groupby

def firma(b):
    return hashlib.sha256(b).hexdigest()

def leer(ruta):
    v=json.loads((ruta/'Registro.json').read_text(encoding='utf-8'))
    h=hashlib.sha256()
    a=v['inicio']['ajustes']
    cfg=v['inicio']['guion']
    assert cfg['cuadros_s']==30 and cfg['hz']==60
    assert a['resolucion']==[608,672]
    assert v['errores']==[]
    teclas=[s for n,s in cfg['pasos'] for _ in range(n)]
    assert len(v['fotogramas'])==a['n']==len(teclas)//2
    for i,f in enumerate(v['fotogramas']):
        bloque=(ruta/f'f{i:04}.jpg').read_bytes()
        assert firma(bloque)==f['jpeg'],(ruta,i)
        h.update(bloque)
        assert f['i']==2*i+2 and f['teclas']==teclas[f['i']-1]
        assert abs(f['t']-(i+1)/30)<1e-6 and 0<=f['v']<=4.201
    assert h.hexdigest()==v['firmasConcatenadas']
    return v

def cod(i):
    # ASS en centésimas. Cambiar el rótulo entre dos tiempos de presentación.
    t=max(0,round((i-.5)*100/30))
    return f'0:{t//6000:02}:{t//100%60:02}.{t%100:02}'

def comparar(a,b,salida,limite=None):
    v=[leer(a),leer(b)]
    i,j=[m['inicio']for m in v]
    for k in ('guion','ajustes','metodo','entorno'):
        assert i[k]==j[k],k
    filas=[m['fotogramas']for m in v]
    for p,q in zip(*filas):
        for k in ('i','t','teclas'):
            assert p[k]==q[k]
    n=len(filas[0])
    if limite:n=min(limite,n)
    # Lienzo final de 1248 x 840, dos vistas de 608 x 672 sin reescalar.
    base='132521'
    tinta='FFF4DC'
    oro='F0C67D'
    verde='2B423C'
    ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1248','PlayResY: 840',
        'ScaledBorderAndShadow: yes','YCbCr Matrix: TV.709','[V4+ Styles]',
        'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
        'Style: t,Noto Sans,28,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1',
        '[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    def texto(x,y,valor,tam=28,color=tinta,bold=0,an=5,ini=0,fin=None,fuente='Noto Sans'):
        c=color[4:]+color[2:4]+color[:2]
        alineacion=rf'{{\an{an}\pos({x},{y})\fn{fuente}\fs{tam}\b{bold}\1c&H{c}&}}'
        ass.append(f'Dialogue: 0,{cod(ini)},{cod(n if fin is None else fin)},t,,0,0,0,,{alineacion}{valor}')
    filtros=[]
    def caja(x,y,an,al,c,si=None):
        f=f'drawbox=x={x}:y={y}:w={an}:h={al}:color=0x{c}:t=fill'
        if si:f+=":enable='"+si+"'"
        filtros.append(f)
    for k,l in enumerate(('A','B')):
        x=12+616*k
        caja(x,12,42,38,oro)
        texto(x+21,30,l,32,base,1)
        texto(x+58,30,'Plaza del Trigo',31,tinta,0,4,fuente='Noto Serif')
        texto(x+596,31,'m/s',23,oro,0,6)
    tecla=[(508,784,40,'a','A'),(556,738,40,'w','W'),(556,784,40,'s','S'),
           (604,784,40,'d','D'),(660,784,96,'+','Mayús')]
    for x,y,an,c,k in tecla:
        caja(x,y,an,40,verde)
        tramos=[]
        a0=0
        for activa,seg in groupby(filas[0][:n],lambda u:c in u['teclas']):
            a1=a0+len(list(seg))
            if activa:
                tramos.append(f'between(n,{a0},{a1-1})')
            texto(x+an//2,y+19,k,25,base if activa else tinta,1,5,a0,a1)
            a0=a1
        if tramos:caja(x,y,an,40,oro,'+'.join(tramos))
    texto(24,765,'SEPÚLVEDA',26,oro,1,4)
    texto(24,799,'El peso del agua',31,tinta,0,4,fuente='Noto Serif')
    texto(1224,799,'Teclas compartidas',23,oro,0,6)
    for z in range(n):
        for k in range(2):
            s=f"{filas[k][z]['v']:.2f}".replace('.',',')
            texto(555+616*k,30,s,31,tinta,1,6,z,z+1,'DejaVu Sans Mono')
        texto(1224,765,(f'{(z+1)/30:05.2f} s').replace('.',','),29,tinta,1,6,z,z+1,'DejaVu Sans Mono')
    graph='[0:v]pad=620:840:12:60:0x'+base+'[a];[1:v]pad=628:840:8:60:0x'+base+'[b];[a][b]hstack=inputs=2:shortest=1,setsar=1,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,'+','.join(filtros)+',ass=bandas.ass[v]'
    salida=salida.absolute()
    salida.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory()as d:
        (Path(d)/'bandas.ass').write_text('\n'.join(ass)+'\n',encoding='utf-8')
        inicio=['ffmpeg','-nostdin','-v','error','-y','-filter_complex_threads','1']
        for carpeta in (a,b):
            inicio+=['-threads','1','-framerate','30','-i',str(carpeta.absolute()/'f%04d.jpg')]
        subprocess.run(inicio+['-filter_complex',graph,'-map','[v]','-frames:v',str(n),
           '-c:v','libx264','-preset','medium','-crf','18','-maxrate','5200k','-bufsize','5400k',
           '-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
           '-pix_fmt','yuv420p','-an','-movflags','+faststart',str(salida)],cwd=d,check=True)
    s=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate,nb_frames,duration,pix_fmt','-of','json',str(salida)]))
    assert len(s['streams'])==1
    p=s['streams'][0]
    assert p['codec_name']=='h264'and p['width']==1248 and p['height']==840 and p['pix_fmt']=='yuv420p'
    assert int(p['nb_frames'])==n and p['avg_frame_rate']=='30/1' and abs(float(p['duration'])-n/30)<1e-5
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(salida),'-f','null','-'],check=True)
    nota={'tomas':[dict(inicio=u['inicio'],jpegConcatenados=u['firmasConcatenadas'])for u in v],
          'video':p,'bytes':salida.stat().st_size,'sha256':firma(salida.read_bytes())}
    salida.with_suffix('.json').write_text(json.dumps(nota,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(nota['video'],nota['bytes'],nota['sha256'])
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for k in ('izquierda','derecha','salida'):a.add_argument(k,type=Path)
    a.add_argument('--limite',type=int)
    args=a.parse_args()
    comparar(args.izquierda,args.derecha,args.salida,args.limite)
