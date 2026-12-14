"""Exportación portátil del visor, con sus cinco fotografías originales y las pruebas gráficas.
No descarga recursos. Los HTML adicionales se construyen con pandoc en local.
"""
from pathlib import Path
from base64 import b64encode,b64decode
from hashlib import sha256
from zipfile import ZipFile,ZIP_DEFLATED
import json,mimetypes,sys,re,subprocess,html
R=Path(__file__).resolve().parent
P=R.parents[4]/'Referencias/Fotografias/vista2017.jpg'
def uri(f):
    return 'data:'+mimetypes.guess_type(f.name)[0]+';base64,'+b64encode(f.read_bytes()).decode('ascii')
def ficha(p):
    t=(R/p).read_text().split('## Repetición del cálculo')[0]
    t=re.sub(r'\[([^]]+)\]\((?!https://)[^)]*\)',r'\1',t)
    t=t.replace('La toma de 2017','La toma de 2017').replace('El visor presenta cuatro miniaturas originales de Wikimedia Commons del 9/9/2012, conservadas byte por byte en la carpeta Referencias. Las de 2009 y 2017 se leen desde el banco de referencias del proyecto.','El visor incluye cuatro miniaturas originales de Wikimedia Commons de 2012 y una de 2017, conservadas byte por byte dentro del HTML. La toma de 2009, excluida del ajuste, se enlaza como referencia.')
    return subprocess.run(['pandoc','--from=gfm','--to=html5','--wrap=none'],input=t,capture_output=True,check=True,text=True).stdout
def portatil(alternativas=None):
    media={p.name:uri(p)for p in [*sorted((R/'Lecturas').glob('*.png')),*sorted((R/'Referencias').glob('*.jpg')),P]}
    assert len(media)==19
    if alternativas:media.update(alternativas)
    t=(R/'Visor.html').read_text().replace("img-src 'self' file:","img-src data:")
    t=t.replace('</style>','''details{padding:.7rem 0;border-bottom:1px solid var(--line)}
summary{font-size:1.04rem;font-weight:bold;color:var(--blue);cursor:pointer}
article{padding:1.1rem 0;overflow-wrap:anywhere;max-width:86ch;margin:auto}
article h1{font-size:2.1rem}
article h2{font-size:1.55rem;margin:1.4rem 0 .5rem}
article p{margin:.7rem 0}
article table{display:block;overflow:auto;font-size:.89rem;border-collapse:collapse}
article td,article th{padding:.37rem .62rem;border-bottom:1px solid var(--line);text-align:left}
article pre{font-size:.86rem;white-space:pre-wrap}
dialog{border:none;border-radius:4px;color:var(--ink);background:var(--paper);padding:1.4rem;max-width:96vw}
dialog::backdrop{background:#152418bb}
dialog img{width:960px;max-width:88vw;max-height:83vh;object-fit:contain}
dialog form{text-align:right;padding-bottom:.7rem}
</style>''')
    panels=''
    for titulo,cuerpo in [('El estudio de las puertas',ficha('ESTUDIO.md')),('Créditos, fuentes y licencias',ficha('LICENCIAS.md'))]:
        panels+='<details><summary>'+titulo+'</summary><article>'+cuerpo+'</article></details>'
    for titulo,dato in [('Contacto con el terreno','Contacto.json'),('Prueba de cámara','Cotejo.json')]:
        panels+='<details><summary>'+titulo+'</summary><article><pre>'+html.escape((R/dato).read_text())+'</pre></article></details>'
    t=t[:t.index('<footer>')]+panels+'''<footer><p>Archivo autónomo · Sin conexión. Imágenes de consulta originales y pruebas propias de Blender.</p>
     <p>Flechas para cambiar de vista · Pulsa una imagen para ampliarla</p></footer>
     <dialog id="detalle"><form method="dialog"><button autofocus>Cerrar</button></form><img id="ampliada" alt="Vista ampliada"></dialog>
     <noscript>El visor necesita JavaScript. Las cuatro láminas PNG del ZIP se pueden abrir directamente.</noscript>
     <script type="application/json" id="datos">'''+json.dumps(media,separators=(',',':'))+'''</script>
     <script>
''' +t.split('<script>')[-1]
    t=t.replace('const ref={','''const archivos=JSON.parse($('datos').textContent)
const urlLocal=ruta=>archivos[ruta.split('/').at(-1)]
for(const [link,img] of [['archivoL','izq'],['archivoR','der']]){
 $(link).title='Ampliar la vista'
 $(link).addEventListener('click',evt=>{
  evt.preventDefault()
  $('ampliada').src=$(img).src
  $('ampliada').alt=$(img).alt
  $('detalle').showModal()
 })
}
const ref={''')
    t=t.replace("$('izq').src=origen","$('izq').src=urlLocal(origen)").replace("$('der').src=estudio?actual:previo","$('der').src=urlLocal(estudio?actual:previo)")
    t=t.replace("$('archivoL').href=origen","$('archivoL').href='#detalle'").replace("$('archivoR').href=estudio?actual:previo","$('archivoR').href='#detalle'")
    t=t.replace("if(e.altKey||e.ctrlKey||e.metaKey)return","if($('detalle').open||e.altKey||e.ctrlKey||e.metaKey)return")
    return t
def construir(destino):
    destino.mkdir(exist_ok=True,parents=True)
    abr=destino/'Abrir_Puertas.html';abr.write_text(portatil(),encoding='utf8')
    arch=destino/'Sepulveda_Puertas.zip'
    guia='''SEPÚLVEDA — EL PESO DEL AGUA
Las puertas de El Salvador · Estudio de Blender

Abre Abrir_Puertas.html en el navegador. Contiene las 19 imágenes del visor
y las fichas de contraste, sin conexión a Internet. Los enlaces de crédito
permiten consultar los originales en Wikimedia Commons por separado.
Si el teléfono limita la apertura de HTML, abre las cuatro láminas PNG.

Este estudio es independiente del juego. Las superficies azules son provisionales.
Las fotos se presentan sin retoques. Las adaptaciones gráficas son CC BY-SA 4.0.
Rowanwindwhistler, 2012, CC BY-SA 3.0, y Borjaanimal, 2017, CC BY-SA 4.0.
https://creativecommons.org/licenses/by-sa/4.0/
https://creativecommons.org/licenses/by-sa/3.0/
Fuentes, autores, enlaces y condiciones detalladas en el visor y Fuentes.csv.
'''
    with ZipFile(arch,'w',compression=ZIP_DEFLATED,compresslevel=7) as z:
        z.write(abr,abr.name);z.writestr('LEEME.txt',guia)
        for f in ['Comparativa.png','Poniente_diagonal.png','Poniente_frontal.png','Levante_2017.png','Fuentes.csv','Referencias/Créditos.csv']:z.write(R/f,Path(f).name)
    with ZipFile(arch)as z:
        assert z.testzip()is None
        print(len(z.namelist()),[(k.filename,k.file_size)for k in z.infolist()])
    for f in [abr,arch]:print(f.name,f.stat().st_size,sha256(f.read_bytes()).hexdigest())
if __name__=='__main__':construir(Path(sys.argv[1]))
