"""Empaqueta un año del cotejo o los dos portales en un HTML sin dependencias.
Desde Arte/Geometria, python3 Portales/Revision/portable.py 2025 destino.html
Los PNG y la miniatura con licencia se incluyen sin modificar.
"""
from pathlib import Path
import argparse, base64, json, mimetypes, re, hashlib, csv, html
D=Path(__file__).resolve().parent
G=D.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def empaquetar(cual,p):
    castillo=cual!='corral'
    local=G/('Castillo/Mirada' if castillo else 'Portales/Corral')
    pagina=(local/'Comparar.html').read_text(encoding='utf-8')
    ini=pagina.index('const grupos=')+len('const grupos=')
    fin=pagina.index(';\nconst e=id',ini)
    g,=[q for q in json.loads(pagina[ini:fin]) if q['nombre']==(cual if castillo else 'Alfonso VI')]
    fotos={}
    for par in g['pares']:
        for lado in ('izq','der'):
            ruta=par[lado][0]
            fichero=(local/ruta).resolve()
            assert fichero.is_relative_to(G.parent) and fichero.suffix in ('.png','.jpg')
            if fichero.suffix=='.jpg':
                with (G.parent/'Referencias/Fotografias.csv').open(encoding='utf-8-sig',newline='')as f:
                    control,=[r for r in csv.DictReader(f,delimiter=';')if (G.parent/'Referencias'/r['archivo']).resolve()==fichero]
                assert control['sha256']==sha(fichero) and control['licencia']=='CC BY-SA 4.0'
            if ruta not in fotos:
                mime=mimetypes.guess_type(fichero.name)[0]
                fotos[ruta]='data:'+mime+';base64,'+base64.b64encode(fichero.read_bytes()).decode('ascii')
    literal=lambda d:json.dumps(d,ensure_ascii=False,separators=(',',':'))
    pagina=pagina[:ini]+literal([g])+',fotos='+literal(fotos)+pagina[fin:]
    pagina=pagina.replace('img.src=ref[0]','img.src=fotos[ref[0]]')
    pagina=pagina.replace('href="LEEME.md"','href="#metodo"')
    fuente='Elaboración con datos de la Dirección General del Catastro, sin carácter oficial. Obra derivada de LiDAR-PNOA-cob2 2017 y LiDAR-PNOA-cob3 2022–2025 CC BY 4.0 scne.es. © Junta de Castilla y León · ITACyL · Cartografía disponible gratuitamente en www.jcyl.es. © IGN. Ejes de OpenStreetMap y colaboradores, ODbL 1.0.'
    if castillo:
        detalle=json.loads((local/'Corona/Contraste.json').read_text())['comparaciones'][cual]
        vista=detalle['foto']
        mapa={'punta_cruz':'Punta de la cruz','centro_cruz':'Centro de la cruz','arco':'Arco','perfil_izquierdo':'Perfil de piedra','campana_alta':'Campana alta','campana_baja':'Campana baja','nido':'Contorno del nido'}
        def num(t):return f'{float(t):.2f}'.replace('.',',')
        celdas=['<tr><th scope="row">'+mapa[k]+'</th>'+''.join('<td>'+num(fila['distancia_'+j])+'</td>' for j in ('actual','variante'))+'</tr>' for k,fila in vista['marcas'].items()]
        ojos=json.loads((local/'Ojos.json').read_text())['ojos'][cual]
        vista_movil={'2025':'C100','2016':'C101','2018':'C102'}[cual]
        texto=f'''<p>Los dos ensayos están en el mismo lugar de la plaza. La versión E modifica la espadaña sobre el nivel local de 97,49 m. Conserva el cuerpo del castillo, la calle y la colisión del ensayo G. Los herrajes, las formas de la cruz, la profundidad de las campanas y el volumen estacional del nido son aproximaciones.</p>
<p>Desde la posición {vista_movil} del juego, el suelo de ensayo queda a {num(900+ojos['z_suelo_m'])} m de cota. El ojo, a 1,65 m, se sitúa aproximadamente {num(100*ojos['delta_altura_m'])} cm por encima del centro óptico estimado de la foto de {cual}. El giro de cabeza usa 56° de campo vertical. Las otras vistas mantienen la orientación y el descentrado de la foto.</p>
<table><caption>Error de posición en píxeles sobre 960 de ancho · {cual}</caption><thead><tr><th>Referencia</th><th>G</th><th>E</th></tr></thead><tbody>{''.join(celdas)}</tbody></table>
<p>La tabla vuelve a la altura estimada de la foto para medir el ajuste. La mediana de las seis marcas fijas excluye el nido. Las referencias sirven para construir y contrastar el ensayo. La exactitud en metros sigue pendiente de una medición independiente en la plaza.</p>'''
    else:
        texto='''<p>En la parte 0556 las dos primeras vistas comparan la rasante bajo la puerta izquierda. El borde de la ladera aún presenta una pendiente interpolada de hasta 57,71°. La última vista conserva el suelo de la calle baja y compara únicamente el apoyo de la reja.</p>
<p>Las cotas se contrastaron con los vuelos de 2018 y 2025. El número 1, añadido después, se distingue en la foto de 2024 de El Pregonero de Sepúlveda. Información obtenida de la web de la Asociación Cultural “Arco de la Villa” de Sepúlveda. Las fotografías del cruce se usaron para la lectura exterior, sin incorporar copias en el juego.</p>'''
    extra='<section id="metodo"><h2>Método y fuentes</h2>'+texto+'<p>'+html.escape(fuente)+'</p><p><a href="#vistas">Volver a las vistas</a></p></section>'
    pagina=re.sub('<a href="[^"]+?">Abrir resultados</a>','',pagina,count=1)
    pagina=pagina.replace('</footer>','</footer>'+extra)
    pagina=pagina.replace('</style>','#metodo{max-width:76ch;margin:1.75rem auto;color:var(--gris)}h2{font:1.52rem Georgia;color:var(--blanco)}table{margin:1rem auto;text-align:right;font-size:.95rem;font-variant-numeric:tabular-nums;border-collapse:collapse}th,td{padding:.32rem .55rem;border-bottom:1px solid var(--borde)}th:first-child{text-align:left}caption{color:var(--arcilla);font-size:.875rem;text-align:left;padding:.33rem 0}</style>')
    assert 'src=ref' not in pagina
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(pagina,encoding='utf-8')
    return {'pagina':p.name,'imagenes':len(fotos),'bytes':p.stat().st_size,'sha256':sha(p)}
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('lectura',choices=['2016','2018','2025','corral'])
    args.add_argument('salida',type=Path)
    opt=args.parse_args()
    print(json.dumps(empaquetar(opt.lectura,opt.salida),ensure_ascii=False))
