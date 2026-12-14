"""Direcciones y placas del conjunto de ensayo. Sin mover una sola dirección ni suponer una puerta donde hay un punto."""
from pathlib import Path
import json,csv,sys,hashlib
from collections import defaultdict,Counter
import numpy as np
from shapely.geometry import Point,LineString
D=Path(__file__).resolve().parent
G=D.parent
sys.path.insert(0,str(G))
from leer_glb import primitivas
def leer(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def filas(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f,delimiter=';'))
def tabla(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],delimiter=';');w.writeheader();w.writerows(rows)
def unit(q):return q/np.linalg.norm(q)
def normal(t):return np.array([t[1],-t[0]])
def fuera(v):return [round(float(i),6)for i in v]
def lineal(s):return (np.array(list(bytes.fromhex(s)))/255)**2.2
def verificar(path,p,u,z,n):
    # Comprobar la geometría de los trazos en el fichero exportado usando la tinta y el rango local de la placa.
    casa=n==1
    tinta=lineal('101340' if casa else '273447')
    fondo=lineal('fff5e0' if casa else 'e9e3d3')
    trazos=[];ceramica=[]
    for k,xyz,_,col,uv,c in primitivas(path):
        relativa=xyz-np.array([*p,z])
        plano=np.column_stack((relativa[:,:2]@u,relativa[:,:2]@normal(u),relativa[:,2]))
        interior=np.all(np.abs(plano)<np.array([.10,.024,.081]),axis=1)
        for dst,co in [(trazos,tinta),(ceramica,fondo)]:
            mask=interior & np.all(np.abs(col-co)<.00005,axis=1)
            if mask.any():dst.append(plano[mask])
    assert len(trazos)and len(ceramica),(n,p,z)
    a=np.vstack(trazos);b=np.vstack(ceramica)
    caja=np.array([b[:,0].min()+b[:,0].max(),b[:,1].max()*2,b[:,2].min()+b[:,2].max()])*.5
    assert np.max(np.abs(caja))<.001,(n,caja)
    visible=float(a[:,1].max()-b[:,1].max())
    assert .004<visible<.008,(n,visible)
    return dict(centro_XYZ_plan_m=fuera([*p,z]),eje=fuera(u),vertices_trazo=len(a),vertices_fondo=len(b),salida_trazo_mm=round(visible*1000,3),
      ancho_fondo_m=round(float(np.ptp(b[:,0])),5),alto_fondo_m=round(float(np.ptp(b[:,2])),5),
      desv_centro_vs_caja_fondo_mm=fuera(1000*caja),archivo=str(path.relative_to(G.parent)),sha256=sha(path))
def placas():
    T=leer(G.parent.parent/'BaseOriginal/Base_Sepulveda/Volumenes_Catastro.json')
    p=np.asarray(T[551][1][0],float);a=p[2];u=unit(p[1]-a)
    out={('PZ TRIGO','1'):verificar(G.parent/'Referencias/Trigo_ensayo.glb',a+7.358*u+.096*normal(u),u,80.11,1)}
    ref=leer(G/'Castillo_ensayo.json')['placa']
    axis=unit(np.array([3.34,9.36]))
    pos=np.array([47.35,-20.64])+ref['u_m']*axis+ref['d_m']*normal(axis)
    out[('PZ ESPAÑA','1')]=verificar(G/'Castillo_ensayo.glb',pos,axis,ref['z_m'],1)
    # Anclaje de la placa sobre F0556/6. La arista 0 gira ligeramente antes
    # de este paño. El saliente conserva el encuentro en inglete de paño.py.
    ref=leer(G/'Alfonso_ensayo.json')['placa']
    p=np.asarray(T[556][1][0],float)
    a,b,c=p[[1,0,6]]
    t=unit(c-b);v=normal(t);v0=normal(unit(b-a))
    bis=(v+v0)/(1+v@v0);x=ref['u_m']-np.linalg.norm(b-a)
    w=bis+(v-bis)*x/np.linalg.norm(c-b)
    assert 0<x<np.linalg.norm(c-b) and ref['numero']==1
    out[('CL ALFONSO VI','1')]=verificar(G/'Alfonso_ensayo.glb',b+x*t+ref['d_m']*w,t,ref['z_m'],1)
    data={r['numero']:r for r in leer(G/'Techos/control_barbacana.json')}
    for n,x,h,d in [(5,6.516,2.641,.059),(8,6.53,2.75,.137),(10,8.14,3.031,.137),(12,3.46,2.457,.127),(9,7.95,78.627,.137)]:
        f=data[n];a=np.array(f['desde']);b=np.array(f['hasta']);u=unit(b-a);w=normal(u)
        z=f['rasante_a_40cm_m'][1]+h
        if n==9:
            # Doble paño y bisectriz en la unión de F0585-00-005 con F0584-00-003.
            corte=leer(G/'Techos/control_remate.json');x-=corte['salto_ensayado_u'];z=h
            a=np.asarray(corte['origen']);u=unit(b-a);w=normal(u)
            v=normal(-np.asarray(corte['tangente']))
            bis=(v+w)/(1+v@w)
            w=bis+(w-bis)*x/np.linalg.norm(b-a)
        out[('CL BARBACANA',str(n))]=verificar(G/'Barbacana_ensayo.glb',a+x*u+(d+.009)*w,u,z,n)
    return out
def main():
    fg=G/'Frentes.csv';tg=G/'Tramos_DGC.csv';vg=G/'Visibilidad.csv';dg=G.parent/'Referencias/Direcciones.csv'
    dirs=filas(dg)
    ed=G.parent/'Subida/Enlace_direcciones.csv'
    expansion=filas(ed)
    pares1={(r['via_DGC'],r['numero']):r for r in dirs}
    for r in expansion:
        v,n=r['via_DGC'],r['portal_exterior']
        if (v,n) in pares1:
            reg=pares1[v,n]
            assert np.allclose([float(r[k]) for k in ['X_local','Y_local']],[float(reg[k]) for k in ['X_local','Y_local']],rtol=0,atol=.00001)
            assert reg['segmento_mas_cercano']==r['segmento_mas_cercano']
            continue
        dirs.append(dict(**r,numero=n,partes_DGC_mismo_inmueble=r['partes_mismo_inmueble'],distancia_segmento_m=r['distancia_m'],
                Este_25830_m=float(r['X_local'])+437250,Norte_25830_m=float(r['Y_local'])+4572050))
    tramos={r['id']:r for r in filas(tg)}
    fre={r['id']:r for r in filas(fg)}
    vis=defaultdict(list)
    for v in filas(vg):vis[v['id']].append(v['camara'])
    group=defaultdict(list)
    lines={}
    for k,r in tramos.items():
        group[int(r['parte'][6:])].append(k)
        lines[k]=LineString([(float(r['local_X'+a]),float(r['local_Y'+a]))for a in '01'])
    detalles=placas()
    detalle={k for k,r in fre.items() if r['estado']=='aproximado'}
    filas_censo=[];res=Counter();inicial=Counter();marcas=[]
    notas={('PZ TRIGO','5'):'Restos y vacío en el vuelo de 2025, sin frente actual restituido.',
           ('PZ TRIGO','7'):'Cuerpo de fachada documentado. Acceso exacto pendiente.',
           ('PZ ESPAÑA','1'):'Cifra a la izquierda del dintel en F0540-00-010. La placa de nombre de la Plaza del Trigo queda en el lateral F0542-00-029.',
           ('PZ ESPAÑA','7'):'Soportal. La dirección cae más cerca del fondo que de la cara de los arcos.',
           ('PZ ESPAÑA','18'):'Soportal. Falta confirmar qué puerta le corresponde.',
           ('CL BARBACANA','5'):'El punto cae junto a un quiebro. La placa se ensaya en la arista larga contigua.',
           ('CL BARBACANA','9'):'Dos partes en un solo paño. La dirección queda cerca de 0585 y la segunda puerta en 0584.',
           ('CL BARBACANA','10'):'Hay placa. La cifra resulta del registro de direcciones.',
           ('CL ALFONSO VI','1'):'Cifra visible en 2015 y 2024 sobre la puerta izquierda de F0556/6. La dirección corresponde a la finca con 0554–0556 y se conserva en su posición oficial.',
           ('CL FERNAN GONZALEZ','12'):'Fachada del testero documentada en 2015 y en la ficha 390. La posición del acceso queda por verificar.',
           ('CL SUBIDA SALVADOR','11'):'Sin parte coincidente. Se conserva como dirección sin asignación.'}
    pares=set()
    for r in dirs:
        v=r['via_DGC'];n=r['numero'];p=Point(float(r['X_local']),float(r['Y_local']))
        assert (v,n) not in pares;pares.add((v,n))
        assert abs(float(r['Este_25830_m'])-p.x-437250)<.0001 and abs(float(r['Norte_25830_m'])-p.y-4572050)<.0001
        ids=[k for a in r['partes_DGC_mismo_inmueble'].split()for k in group[int(a)]]
        k=r['segmento_mas_cercano']
        if ids:
            assert k in ids and abs(lines[k].distance(p)-float(r['distancia_segmento_m']))<.003,(v,n,k)
            assert lines[k].distance(p)<=min(lines[q].distance(p)for q in ids)+.003,(v,n,k)
        else:assert not k
        cercanos=sorted([(lines[q].distance(p),q)for q in ids if q in detalle])
        estado='sin cruce' if not k else fre[k]['estado'] if k in fre else 'interior o medianera'
        res[estado]+=1
        d,j=cercanos[0]if cercanos else (None,'')
        if k in detalle and k!=j and abs(d-lines[k].distance(p))<.003:j=k;d=lines[k].distance(p)
        if v in ('PZ TRIGO','PZ ESPAÑA','CL BARBACANA','CL SANTOS JUSTO Y PASTOR'):inicial[estado]+=1
        i=(v,n)
        tipo='sobre la arista más próxima' if k and j==k else 'otra arista del inmueble' if j else 'sin frente aproximado'
        caso='sin cifra modelada'
        Q=['','',''];g=h='';rplaca='';dplaca=''
        if i in detalles:
            caso='cifra inferida' if i==('CL BARBACANA','10') else 'cifra ensayada'
            d0=detalles[i];Q=d0['centro_XYZ_plan_m']
            q=Point(*Q[:2]);rplaca=min(ids,key=lambda a:lines[a].distance(q));dplaca=round(lines[rplaca].distance(q),4)
            g=round(p.distance(q),4);h=round(float((np.array(Q[:2])-np.asarray(p.coords)[0])@d0['eje']),4)
            marcas.append(dict(via=v,numero=n,interpretacion=caso,frente_placa=rplaca,distancia_XY_DGC_m=g,separacion_eje_m=h,**d0))
        filas_censo.append(dict(via=v,numero=n,serie='principal'if (v,n) in pares1 else 'enlace',x=p.x,y=p.y,arista_DGC=k,separacion_m=r['distancia_segmento_m'],estado=estado,
            alzado_proximo_mismo_inmueble=j,distancia_alzado_m=round(d,4) if j else '',relacion=tipo,camaras=' '.join(vis[j]),cifra=caso,
            arista_placa=rplaca,saliente_m=dplaca,placa_x=Q[0],placa_y=Q[1],placa_z=Q[2],distancia_XY_cifra_m=g,desfase_longitudinal_m=h,observacion=notas.get(i,'')))
    assert len(marcas)==len(detalles)
    assert next(i['frente_placa']for i in marcas if i['via']=='CL ALFONSO VI')=='F0556-00-006'
    assert next(i['frente_placa']for i in marcas if i['via']=='PZ ESPAÑA'and i['numero']=='1')=='F0540-00-010'
    tabla(D/'Censo.csv',filas_censo)
    resumen=dict(direcciones=len(filas_censo),encuentros=dict(res),en_cuatro_vias=dict(inicial),serie_principal=dict(Counter(r['estado']for r in filas_censo if r['serie']=='principal')),relacion=dict(Counter(r['relacion']for r in filas_censo)),
        lectura=dict(Counter(r['cifra']for r in filas_censo)),marcas=marcas,
        fuente='DGC, INSPIRE Direcciones y Edificios. Información transformada sin carácter oficial. Escena provisional. Coordenadas locales respecto de (437250, 4572050, 900) en EPSG:25830 y Z en metros.',
        huellas={p.name:sha(p)for p in [fg,tg,vg,dg,ed,D/'Censo.csv']})
    (D/'Control.json').write_text(json.dumps(resumen,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(resumen['encuentros'],resumen['en_cuatro_vias'],resumen['relacion'],resumen['lectura'])
if __name__=='__main__':main()
