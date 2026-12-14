"""Inventario de la distribución de fuentes. No publica ni añade archivos a Git."""
from pathlib import Path
from recursos import BASE as B,lista,permitido,ruta
from reunir import digest
import re,json,collections,sys
texto={'.md','.py','.cs','.sh','.js','.mjs','.html','.json','.plantilla','.tmpl','.ini','.csv','.txt','.geojson','.cpp','.h','.ps1','.bat','.cmd','.in','.prj','.jgw','.svg','.uproject','.diff','.glsl','.xml','.hlsl'}
texto.update(('.css','.inc','.inl','.ush','.htm','.sha256','.patch','.vtt'))
binarios={'.pdf','.bin','.jpg','.png'}
secretos=re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{32,}|github_pat_[a-zA-Z0-9_]{42,}|AKIA[A-Z0-9]{16}|sk-(?:proj-)?[A-Za-z0-9_-]{32,}')
def datos():
    return json.loads((B/'Datos/Recursos.json').read_text(encoding='utf-8'))['lotes']
def serie(f,firmas=False):
    meta=json.loads(f.read_text(encoding='utf-8'))
    yield f
    for i,(k,s) in enumerate(meta['partes'].items(),1):
        assert k==meta['archivo']+'.%03d'%i
        p=f.parent/k
        if firmas and digest(p)!=s:raise ValueError('Parte distinta '+k)
        yield p
def distribuir(firmas):
    omitir={f for _,_,f in lista(None)}
    yield from (B/k for k in ['.gitignore','.gitattributes','Sepulveda.uproject','Blender/Recursos.json','Datos/Recursos.json','Unreal/huellas.json','Unreal/Prueba_extraida.txt','Unreal/Reunir.cmd','Datos/Inspeccion.zip','Jugar/Sepulveda.zip','Jugar/Visitar.zip'])
    for p in (B/'Blender').glob('*.cmd'):yield p
    for p in (B/'Blender').glob('*.md'):yield p
    for p in B.glob('*.md'):yield p
    for r in datos():
        p=B/r['ruta']
        if r['dividido']:yield from serie(p.with_suffix('.zip.json'),firmas)
        else:
            if firmas and digest(p)!=r['sha256']:raise ValueError('Lote distinto '+p.name)
            yield p
    yield from serie(B/'Unreal/Sepulveda_UE5.zip.json',firmas)
    for carpeta in ['Arte','Pruebas','Content','Config','Docs','Herramientas','PrototipoWeb','Source']:
        for f in sorted((B/carpeta).rglob('*')):
            if not permitido(f) or f in omitir or f.name in ('Jugar.html','Visitar.html'):continue
            rel=ruta(f)
            if f.suffix in texto or f.name.startswith('SHA256SUMS') or f.suffix in ('.pdf','.bin'):
                yield f
            elif f.suffix=='.woff2' and rel.startswith('PrototipoWeb/Tipografia/'):yield f
            elif f.suffix in ('.jpg','.png') and (
              rel.startswith(('Docs/Capturas/','Arte/Referencias/IGN/')) or
              rel=='Arte/Subida/PNOA_expedita_2025.jpg' or
              rel.startswith(('Arte/Precision/Barbacana/','Arte/Precision/Interferencias/')) or
              rel in ('Arte/Precision/Azogue.png','Arte/Precision/Perfiles.png')):yield f

def main():
    resumen=collections.Counter();firmas='--verificar' in sys.argv
    destino=next((v[7:] for v in sys.argv if v.startswith('--nulo=')),None)
    if firmas:
        ue=json.loads((B/'Unreal/huellas.json').read_text(encoding='utf-8'))
        partes=json.loads((B/'Unreal/Sepulveda_UE5.zip.json').read_text(encoding='utf-8'))
        if partes['sha256']!=ue['sha256']:raise ValueError('Índice obsoleto del lote Unreal')
        for k,h in ue['huellas_sha256'].items():
            if digest(B/k)!=h:raise ValueError('Regenerar el paquete del editor por cambios en '+k)
    filas=[];normalizados=set()
    for f in distribuir(firmas):
        p=ruta(f)
        if p.casefold() in normalizados:raise ValueError('Verificar duplicado '+p)
        normalizados.add(p.casefold())
        if not f.is_file() or f.is_symlink():raise ValueError('Archivo o ruta incompatibles '+p)
        if f.suffix in texto or f.name.startswith('SHA256SUMS'):
            t=f.read_text(encoding='utf-8-sig')
            if secretos.search(t):raise ValueError('Revisar antes de compartir '+p)
        n=f.stat().st_size
        if n>(12580000 if p.startswith("Jugar/") else 10300000):raise ValueError('Separar '+p)
        resumen[p.split('/')[0]]+=n
        filas.append(p)
    if destino:Path(destino).write_bytes(b''.join(p.encode('utf-8')+b'\0' for p in sorted(filas)))
    print(len(filas),'archivos. MB por directorio')
    print({k:round(v/1e6,2) for k,v in resumen.items() if v>1e5})
    print('Total',round(sum(resumen.values())/1e6,2),'MB')
if __name__=='__main__':main()
