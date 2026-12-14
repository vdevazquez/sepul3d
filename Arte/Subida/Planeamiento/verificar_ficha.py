"""Verifica el formulario con datos simulados sin sobrescribir el PDF original."""
from datos_subida import *
import fitz,pypdf,io
f=R/'Ficha_perfil.pdf'
doc=fitz.open(f)
assert len(doc)==2
vistos=set()
valores={}
for y,page in enumerate(doc):
    rect=page.rect
    assert abs(rect.width-595.2756)<.01 and abs(rect.height-841.8897)<.01
    assert not page.get_links()
    widgets=list(page.widgets())
    for i,w in enumerate(widgets):
        assert w.field_name not in vistos and w.field_value in ('',None)
        assert rect.contains(w.rect)
        assert not any(w.rect.intersects(t.rect)for t in widgets[i+1:])
        assert not any(w.rect.intersects(fitz.Rect(b[:4]))for b in page.get_text('words'))
        vistos.add(w.field_name)
        valor='Altura 26,4' if w.field_name=='visita_1' else ('?' if i%2 else '0')
        valores[w.field_name]=valor
        w.field_value=valor
        w.update()
    assert all(rect.contains(fitz.Rect(b[:4]))for b in page.get_text('blocks'))
    if y==1:
        data=leer(R/'Referencias_campo.json')
        for q in data['anclas']+data['comprobaciones']:
            for k in ('lat','lon'):
                assert ('%.7f'%q[k])in page.get_text()
p=pypdf.PdfReader(io.BytesIO(doc.tobytes()))
campos=p.get_fields()
assert len(campos)==len(vistos) and all(v['/V']==valores[k]for k,v in campos.items())
guardar('Verificacion_ficha.json',dict(archivo=f.name,sha256=sha(f),campos_unicos=len(vistos),paginas=len(doc),
    pruebas=['Formato A4 y textos dentro del margen','Campos sin solaparse con palabras ni con otros campos',
    'Anclas y referencias WGS84 impresas','Sin enlaces ni acción de carga de fotos',
    'Relleno sintético en memoria y lectura cruzada de los campos con PyMuPDF y pypdf'],
    nota='Falta la prueba en el visor del teléfono y la toma de datos in situ.'))
print('Campos',len(vistos))
