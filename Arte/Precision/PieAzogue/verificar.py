"""Verifica los registros guardados. Con --vivo compara además las implementaciones locales activas."""
from soporte import *
import subprocess,os

def capturas():
    ref,ens,web=[leer(D/(s+'.json'))for s in ('Referencia','Ensayo','Integrado')]
    for nombre,src in zip(['Referencia','Ensayo','Integrado'],[ref,ens,web]):
        for n,t in src['fotogramas'].items():
            assert t['sha256_jpeg']==sha(D/(nombre+n+'.jpg'))
            assert all(t[k]==ref['fotogramas'][n][k]for k in ['i','p','camara','pk','fov'])
        assert src['sha256_escaneo']==sha(D/'rayos.js')
    assert web['sha256_cierre']==sha(D/'cierre.js')
    assert sha(D/'f002600.jpg')==sha(D/'Referencia2600.jpg')
    assert sha(D/'Ensayo2600.jpg')==sha(D/'Integrado2600.jpg')
    cierre=web['cierre']
    assert len(cierre['apoyos'])==len(parts[583][1][0])==9
    assert cierre['nudos']==list(range(len(pieza['vertices'])))and cierre['nfallos']==0
    assert min(abs(v-76.16)for v in cierre['cotas'])<.00001
    lecturas={}
    for n in ('1350','2600'):
        A,B=[q['fotogramas'][n]['lecturas']for q in (ens,web)]
        assert all(u['pixel']==v['pixel']and u['xyz']==v['xyz']and u['tipo']==v['tipo']for u,v in zip(A,B,strict=True))
        lecturas[n]=len(A)
    assert lecturas=={'1350':31,'2600':44}
    for t,esperado in [(ref,'suelo'),(web,'pared')]:
        u=next(r for r in t['fotogramas']['2600']['lecturas']if r['pixel']==[205,316])
        assert u['tipo']==esperado
    return dict(puntos=lecturas,modelos=web['modelos'],cotas_apoyo=len(cierre['apoyos']),nudos=len(cierre['nudos']),
                sha256_fotograma_2600=sha(D/'Integrado2600.jpg'),sha256_html_inicial=ref['sha256_html'],sha256_html_integrado=web['sha256_html'])

def control():
    obj=leer(D/'Control.json');q=obj['pieza']
    for k,v in obj['sha256'].items():assert sha(D/k)==v,k
    assert q['nudos_interiores']==np.count_nonzero(cambio)==13
    assert np.max(abs(tri(clase2[:,:2],cambio)))==0
    V=np.array(pieza['vertices']);K=np.array(pieza['triangulos'])
    P=sh.polygons(V[K[:,:3],:2]);mascara=sh.union_all(P[K[:,3]==1])
    huellas=sh.union_all(list(f.values()))
    assert not sh.difference(mascara,huellas.buffer(.003)).area
    assert sh.union_all(P).area==6 and np.sum(sh.area(P))==6
    assert np.max(abs(tri(V[:,:2],m)-V[:,2]))<.00001
    coords=perimetro(583);base=leer(D/'Apoyo0583.json')['583']
    Z=tri(coords,m)
    assert min(Z)>base+.15 and min(Z)<base+.16
    assert np.allclose(Z.min(),obj['apoyos']['583']['minimo_nuevo_m'])
    for k,v in leer(D/'Contraste.json').items():
        if k=='firme':assert v==firme()
        if k=='alfonso':assert v['parejas']==v['sin_eco_intermedio_bajo_78']==7
    return dict(margen_de_cierre_m=red(Z.min()-base),superficie_exterior_sin_margen_m2=red(sh.difference(sh.union_all(P),huellas).area),
                entre_huellas_tipo1_m2=red(sh.difference(mascara,huellas).area),tipo1_fuera_tolerancia_3mm_m2=0)

def motor():
    obj=leer(D/'Motor.json')
    assert obj['integrado']
    for k,v in obj['huellas'].items():
        if not k.startswith('../'):assert sha(D/k)==v,k
    assert obj['juntas']['nInterior']==15914 and obj['juntas']['huecos']==0
    assert max(obj['juntas'][k] for k in ('salto_m','error_vertices_m'))<.00001
    assert obj['actual']['centro']==obj['ensayo']['centro']
    d=leer(D/'Corredor.json')
    resumen={}
    for k in ('actual','ensayo'):
        q=obj[k]
        assert q['pasos_completos']==len(q['laterales'])==32
        assert len(q['testigos'])==64
        assert not any(a['solapes']or a['sin_progreso']for a in q['laterales'])
        assert not any(a['interferencias']or a['rechazos']or a['bloqueos']for a in q['testigos'])
        assert all(a['muestras']==a['contactos']==137 and not a['solapes']for a in q['contra'])
        assert q['centro']['pasos']==6447
        assert q['transversales']['n']==2594
        assert len(datos('Transversales_'+k))==q['transversales']['pendientes_60']
        assert len(datos('Corredor_'+k))==d[k]['grupos']
        resumen[k]=dict(pasos_32=sum(e['pasos']for e in q['laterales']),pasos_64=sum(e['iteraciones']for e in q['testigos']),
            maximos_por_velocidad={str(s):max(a['pend_max']for a in q['laterales']if a['vel']==s)for s in (1.65,4.2)})
    assert obj['actual']['transversales']['pendientes_60_en_pieza']==25
    assert obj['ensayo']['transversales']['pendientes_60_en_pieza']==0
    def grupos(k):return {tuple(a.values())for a in datos('Corredor_'+k)}
    assert grupos('ensayo')<grupos('actual')and len(grupos('actual')-grupos('ensayo'))==1
    assert [a for a in datos('Transversales_actual')if a['en_pieza']=='0']==datos('Transversales_ensayo')
    return resumen

def vivo():
    sys.path.insert(0,str(G))
    from recortes import Retales,apoyos_vigentes,stairs
    r=Retales()
    assert stairs['0583'].resolve()==D/'Pie0583.json' and apoyos_vigentes()['583']==76.16
    # Centros de muestras separados 25 mm dentro de cada celda. Evitar doble recuento en juntas.
    p=[];z=[]
    for i,j in pieza['celdas']:
        x,y=xy(i,j)
        for a in range(20):
            for b in range(20):
                u=x+(a+.5)*.025;v=y-(b+.5)*.025
                p.append([u,v]);z.append(r.elevation(u,v,i,j))
    code="""import {bordeZ}from './borde.js';import {height}from './geo.js';import {readFileSync}from 'node:fs';
        const puntos=JSON.parse(readFileSync(0,'utf-8'));console.log(JSON.stringify(puntos.map(p=>[bordeZ(...p),height(p)])));"""
    web=A.parent/'PrototipoWeb'
    ficheros=[G/'recortes.py',web/'borde.js',web/'paisaje.js',web/'geo.js',G/'modelo_alfonso.py',G/'paño.py',G/'control_restitucion.json',G/'control_umbrales.json']
    huellas={os.path.relpath(f,D):sha(f)for f in ficheros}
    js=np.array(json.loads(subprocess.check_output(['node','--input-type=module','-e',code],cwd=web,input=json.dumps(p),text=True)))
    assert js.shape==(len(z),2)
    ref=tri(p,m)
    deltas=np.abs(np.c_[z,js]-ref[:,None]).max(axis=0)
    assert max(deltas)<.00001
    assert all(sha(D/f)==v for f,v in huellas.items())
    return dict(centros=len(p),separacion_m=.025,error_max_m={k:float(v)for k,v in zip(['retales','bordeZ','height'],deltas)},sha256=huellas)
if __name__=='__main__':
    informe=dict(geometria=control(),navegador=capturas(),movimiento=motor())
    if '--vivo'in sys.argv:
        informe['actual']=vivo()
        if '--guardar'in sys.argv:guardar('Verificacion.json',informe)
    else:
        anterior=leer(D/'Verificacion.json');anterior.pop('actual');assert anterior==informe
    print(json.dumps(informe,ensure_ascii=False,indent=1))
