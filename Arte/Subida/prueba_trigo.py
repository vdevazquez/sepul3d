"""Prueba las dos páginas y el viaje de ida y vuelta con datos ficticios.
Requiere PyMuPDF y pypdf. No hace falta ninguna medición de campo para ejecutar la prueba.
"""
from pathlib import Path
import tempfile,hashlib,json,math,io
import fitz,pypdf
from lectura_trigo import campos,leer,cotejar
p=Path(__file__).resolve().parent
raw=(p/'Trigo3_campo.pdf').read_bytes()
pdf=fitz.open(stream=raw,filetype='pdf')
assert pdf.page_count==2
campos_hoja=[];ks=[]
for j,pg in enumerate(pdf):
 assert abs(pg.rect.width-595.2756)<.01 and abs(pg.rect.height-841.8897)<.01
 assert pg.get_links()==[]
 assert all(pg.rect.contains(fitz.Rect(b[:4])) for b in pg.get_text('blocks'))
 widgets=list(pg.widgets())
 boxes=[x.rect for x in widgets]
 for i,w in enumerate(widgets):
  assert pg.rect.contains(w.rect) and w.field_value in ('',None)
  assert all(not w.rect.intersects(q) for q in boxes[i+1:])
  ks.append(w.field_name)
 campos_hoja.append(len(widgets))
assert len(ks)==len(set(ks)) and set(ks)==set(campos())
assert ks[9:16]==['perfil_1_'+v for v in ['n','tipo','avance','alto','ancho','foto','obs']]
blank=leer(p/'Trigo3_campo.pdf')
assert blank['tabicas'] is None and not blank['perfil']
q=json.loads((p/'Trigo3_referencias.json').read_text('utf8'))
a,m,b=q['referencias']
assert math.isclose(math.hypot(a['x_local_m']-b['x_local_m'],a['y_local_m']-b['y_local_m']),q['longitud_proyectada_m'],abs_tol=.00001)
assert abs(b['rumbo_verdadero_deg']-a['rumbo_verdadero_deg']-180)<.01
for f in [a,m,b]:
 for v in ('lat','lon'):assert ('%.7f'%f[v]) in pdf[0].get_text()
def simular(path,values):
 doc=fitz.open(stream=raw,filetype='pdf')
 for pg in doc:
  for w in pg.widgets():
   if w.field_name in values:
    w.field_value=values[w.field_name];w.update()
 doc.save(path);doc.close()
with tempfile.TemporaryDirectory() as td:
 path=lambda f:Path(td)/(f+'.pdf')
 simular(path('todo'),{k:'0' for k in ks})
 assert all(f.get('/V')=='0' for f in pypdf.PdfReader(path('todo')).get_fields().values())
 simular(path('u'),dict(pase='Subida',cuenta='0',mesetas='?',perfil_3_avance='31,65',perfil_3_tipo='peldaño',perfil_3_foto='p.jpg',origen='Señal',tubo_4_punto='Final',tubo_4_h='85.7'))
 simular(path('d'),dict(pase='bajada',cuenta='0',mesetas='0'))
 simular(path('c'),dict(pase='Bajada',cuenta='1',mesetas='-3'))
 checks=cotejar([path('u'),path('d')])
 u=checks['pases'][0]
 assert u['perfil'][0]['original']['tipo']=='peldaño' and u['registro']['origen']=='Señal'
 assert u['perfil'][0]['lectura_cm']['avance']==31.65 and u['pasamanos'][0]['lectura_cm']['h']==85.7
 assert any('foto' in s for s in u['revisar'])
 assert checks['tabicas']['estado']=='coincidencia declarada' and checks['mesetas']['estado']=='incompleto'
 diff=cotejar([path('u'),path('c')])
 assert diff['tabicas']['estado']=='discrepancia' and diff['pases'][1]['descansos'] is None
 assert any('mesetas' in s for s in diff['pases'][1]['revisar'])
result=dict(sha256=hashlib.sha256(raw).hexdigest(),herramientas=dict(pypdf=pypdf.__version__,pymupdf=fitz.VersionBind),paginas_A4=len(pdf),campos_por_hoja=campos_hoja,campos_unicos=len(ks),pruebas=['Áreas de escritura sin solape entre ellas y dentro del A4','Coordenadas impresas y rumbos opuestos de los extremos del eje','Orden de tabulación en filas','Escritura de todos los campos en memoria temporal y lectura cruzada de los valores','Conservación de caracteres en español y decimales con coma o punto','Cero explícito, duda y casilla vacía por separado','Detección de recuentos en conflicto, valores negativos y referencia de foto ausente'],limites='Pruebas con datos sintéticos. No se ha comprobado el lector del teléfono ni se ha recogido una medida en la vía pública.')
(p/'prueba_trigo.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
print(result)
