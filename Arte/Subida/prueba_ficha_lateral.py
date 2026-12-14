"""Verifica controles visuales y campos con coordenadas y datos sintéticos, sin medidas personales."""
from pathlib import Path
import tempfile,hashlib,json,math,io
import fitz,pypdf
p=Path(__file__).resolve().parent
raw=(p/'Lateral_campo.pdf').read_bytes()
pdf=fitz.open(stream=raw,filetype='pdf')
assert pdf.page_count==1
page=pdf[0];widgets=list(page.widgets());coords=json.loads((p/'Lateral_referencias.json').read_text('utf8'))
assert len(widgets)==26 and len(set(w.field_name for w in widgets))==26
assert all(page.rect.contains(w.rect) and w.field_value in ('',None) for w in widgets)
assert not any(w.rect.intersects(e.rect) for j,w in enumerate(widgets) for e in widgets[j+1:])
assert page.get_links()==[] and abs(page.rect.width-595.2756)<.01 and abs(page.rect.height-841.8897)<.01
assert all(page.rect.contains(fitz.Rect(b[:4])) for b in page.get_text('blocks'))
for w in widgets:
 assert not any(w.rect.intersects(fitz.Rect(b[:4])) for b in page.get_text('words'))
for f in coords['referencias']:
 for v in ('lat','lon'):assert ('%.7f'%f[v]) in page.get_text()
a,l,m,r=coords['referencias']
assert abs(m['rumbo_verdadero_deg']-l['rumbo_verdadero_deg']-180)<.01
assert abs(math.hypot(m['x_local_m']-r['x_local_m'],m['y_local_m']-r['y_local_m'])-7.25)<.001
test={'continuo':'?','observacion_1':'Peldaño de ensayo','perfil_1_avance':'27,6'}
for w in widgets:
 w.field_value=test.get(w.field_name,'0')
 w.update()
copy=pypdf.PdfReader(io.BytesIO(pdf.tobytes())).get_fields()
for q,u in copy.items():assert u['/V']==test.get(q,'0')
check=(p/'Control_Pretil.pdf').read_bytes()
sheets=fitz.open(stream=check,filetype='pdf')
assert len(sheets)==2 and all(abs(v.rect.width-1440)<.01 and abs(v.rect.height-1000)<.01 for v in sheets)
assert all(pg.rect.contains(fitz.Rect(b[:4])) for pg in sheets for b in pg.get_text('blocks'))
assert '71 pulsos' in sheets[0].get_text() and '32 de 32' in sheets[1].get_text()
result=dict(sha256_formulario=hashlib.sha256(raw).hexdigest(),sha256_laminas=hashlib.sha256(check).hexdigest(),herramientas=dict(pypdf=pypdf.__version__,pymupdf=fitz.VersionBind),paginas_A4=len(pdf),paginas_de_control=len(sheets),campos_unicos=len(copy),pruebas=['A4 sin solapes de campos entre sí ni con palabras de la ficha','Posiciones de mapa impresas, rumbos hacia L y M, distancia M a R','Sin enlaces de la hoja de campo','Relleno en memoria con cero, interrogación, tildes y decimales con coma. Lectura cruzada de los 26 campos','Rótulos de ambas páginas del diagnóstico de control dentro de sus márgenes'],limites='Pruebas con datos sintéticos. Falta verificar el lector del teléfono y tomar las medidas reales.')
(p/'prueba_ficha_lateral.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
print(result)
