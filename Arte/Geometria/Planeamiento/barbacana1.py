"""Contraste de la vuelta F0538-00-000 en Barbacana 1, sin tocar el lote original.
Se mantienen el arco, las jambas y la reja. La observación de 2015 solo aporta
hechos exteriores. Se omiten las imágenes, los rótulos y el grado de detalle privado.
"""
from pathlib import Path
import bpy, hashlib, json, random, runpy, sys
from math import cos,sin,pi,sqrt
from mathutils import Vector

sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent
geom=out.parent
sys.path.insert(0,str(geom))
import taller
from taller import col,scale

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def detalle(m,d):
    a=Vector(d['parts'][538][1][0][1])
    b=Vector(d['parts'][538][1][0][0])
    t=(b-a).normalized()
    n=Vector((t.y,-t.x))
    z0=77.617
    p=1.02
    r=.61
    z=1.54
    def eje(q):
        u,v,h=q
        return Vector((*(a+t*u+n*v),z0+h))
    # La misma transformación del arco original.
    prev=m.map
    m.map=eje
    B=m.box
    M='Metal';C='Cristal';D='Madera'
    r0=random.Random(538)
    def tono(x,f=.095):return scale(x,r0.uniform(1-f,1+f))
    arenisca=col('bea78b')
    base=col('a39883')
    cerco=col('b3a28d')
    junta=col('8a7e6a')
    # El tramo ocluido por la vuelta se conserva neutro. Los anchos de sillar
    # siguen la gama de modulación del frente 001. No representan un despiece medido.
    fin=2.27
    B(0,fin,-.008,.009,-.61,7.88,junta)
    for k in range(25):
        lo=-.65+.34*k
        hi=lo+.329
        u=0.
        while fin-u>.025:
            ancho=r0.uniform(.47,.81) if k>=4 else r0.uniform(.32,.68)
            v=min(fin,u+ancho)
            if fin-v<.143:v=fin
            B(u,v-.01,.007,r0.uniform(.020,.031),lo,hi,tono(arenisca if k>=4 else base,.145))
            u=v
    # Resalto de hilada sobre planta baja y pequeña moldura del zócalo.
    h=d['reports'][1]['rasante_a_40cm_m'][1]-z0+2.99
    B(0,fin,.016,.076,h,h+.11,tono(cerco))
    B(.004,fin,.025,.089,.568,.661,tono(cerco))
    B(.126,1.936,.032,.136,.658,.796,col('d8cbb1'))
    # El paño de carpintería queda detrás de las nueve varillas existentes,
    # cuya tangencia interior está en v=0,075. Hojas y cortinas son opacas.
    for j in range(2):
        x1=p-r+.047+j*r
        x2=p-.047+j*r
        coords=[(x1,.804),(x2,.804)]
        for i in range(8):
            x=x2-(x2-x1)*i/7
            coords.append((x,z+sqrt((r-.032)**2-(x-p)**2)))
        m.plate(coords,.0712,.07225,col('536062'),C)
        B(x1-.027,x1,.071,.074,.802,z+.063,col('523a27'),D)
        B(x2,x2+.033,.071,.074,.802,z+.063,col('523a27'),D)
        for k in range(7):
            x=x1+.018+(x2-x1-.036)*k/7
            X=x1+.018+(x2-x1-.036)*(k+1)/7
            B(x,X-.001,.0723,.0734,.88+.013*cos(k*pi),1.436,tono(col('cbc8bb'),.09),C)
    B(p-.025,p+.025,.071,.074,.819,z+r-.034,col('56412e'),D)
    B(p-r+.017,p+r-.017,.071,.074,.800,.866,col('4f3a2a'),D)
    # Huecos de servicio. No se asigna uso ni titularidad.
    B(.558,1.382,.022,.059,-.281,.584,col('57493c'),M)
    B(.579,1.359,.058,.068,-.258,.568,col('bfb6a1'),M)
    B(1.859,2.211,.022,.131,.09,.859,col('555652'),M)
    B(1.882,2.187,.128,.145,.372,.665,col('393c3a'),M)
    B(1.84,2.225,.059,.172,.828,.868,col('696e68'),M)
    # Continuidad de los cables donde se distinguen sobre el paño.
    m.pipe([(.003,.166,h-.107),(.459,.173,h-.138),(fin,.101,h-.129)],.008,col('424341'),M,res=5)
    # No se incorpora otro desagüe. El del extremo de 001 cubre la esquina.
    m.map=prev
    return {'frente':'F0538-00-000','fuente':'Observación externa DGC enlazada a Edificios, Barbacana 1, 13/04/2015. Solo hechos de alzado.',
        'rasgos':'Hiladas de sillería, zócalo, resalto horizontal, alféizar, carpintería tras reja, paños claros en hueco, dos registros opacos y cable.',
        'sin_cambios':'Hueco y posición de la reja, huella, cubiertas, umbrales, F0537 contigua, ensayo F0813 y colisión.',
        'certeza':'Reconocibles en la toma de 2015. Permanencia, número de piezas, despiece, planos de fondo y dimensiones sin comprobación actual.',
        'origen_abscisas_desde_hacia_m':[[43.41,5.76],[41.16,9.05]],'ancho_interpretado_m':fin,
        'ancho_arista_m':round((b-a).length,6),'normal_exterior':[round(x,7)for x in n],
        'cota_base_m':z0,'cota_banda_m':round(h+z0,4),'cota_alfeizar_m':round(z0+.796,4),
        'cota_max_interpretacion_m':round(z0+7.88,4),'fondo_max_m':.180,
        'nota':'El relleno de mampostería termina antes del extremo oculto. Los detalles simplificados se apoyan en el mismo plano de maqueta del arco.'}

def construir(integrar=False):
    files=['Barbacana_ensayo'+x for x in ['.blend','.glb','.json']]+['modelo_barbacana.py','Barbacana/lectura.py','taller.py']
    def previo(p):
        return geom/'Barbacana'/('Control'+Path(p).suffix) if p.startswith('Barbacana_ensayo.') or p=='modelo_barbacana.py' else geom/p
    antes={p:sha(previo(p)) for p in files}
    assert antes['Barbacana_ensayo.glb'].startswith('4cd66865')
    old=taller.write
    captured=[]
    try:
        taller.write=lambda s,m,i:captured.append((s,m,i))
        data=runpy.run_path(str(previo('modelo_barbacana.py')))
    finally:
        taller.write=old
    assert len(captured)==1 and taller.root==geom
    s,m,info=captured[0]
    assert info['huecos_en_ensayo']==104
    proposal=detalle(m,data)
    m.reference+=' · Detalle del vano existente de F0538-00-000, según observación pública de 2015.'
    m.finish(bpy.data.collections['01 · Modelo provisional'])
    destino=geom if integrar else out
    m.name='Barbacana_ensayo' if integrar else 'Barbacana1'
    try:
        taller.root=destino
        stats=m.export()
    finally:
        taller.root=geom
    assert stats['primitivas']==6 and 55816<stats['triangulos']<60000
    info.update(referencia=m.reference,malla=stats,sha256_origen=antes,
        sha256_variante=sha(destino/(m.name+'.glb')),detalle_F0538=proposal,
        tramos='../Barbacana/Tramos.csv',lona_0815='../Techos/control_terraza.json',
        estado='Variante aislada del lote completo con F0538-00-000. No combinar con el original ni con el estudio alternativo de 0813.')
    if integrar:
        info.update(tramos='Barbacana/Tramos.csv',lona_0815='Techos/control_terraza.json',
                    estado='Ensayo activo. B1 aporta detalle en el hueco de arco existente según 2015. Se conservan sin atribución los 1,72 m finales de F0538/0 y su contigua F0537/3. No se incorpora la alternativa de B6.')
        assert info['sha256_variante']==sha(out/'Barbacana1.glb')
    (destino/(m.name+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for o in m.objs:o['frente_revisado']='F0538-00-000. Detalle provisional según 2015.'
    s.name='Barbacana 1 · retorno'
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(destino/(m.name+'.blend')),compress=True)
    assert antes=={p:sha(previo(p)) for p in files}
    print('Control intacto. Variante en',out,stats)
if __name__=='__main__':construir()
