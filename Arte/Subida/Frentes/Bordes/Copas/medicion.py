"""Indicadores de contraste sobre capturas propias de Three.js. No se modifican las capturas."""
from pathlib import Path
import numpy as np
from PIL import Image
from shapely import contains_xy
from shapely.geometry import Polygon
import json,sys,hashlib
R=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text('utf8'))
def save(p,v):(R/p).write_text(json.dumps(v,ensure_ascii=False,indent=1,default=lambda t:t.tolist())+'\n')
def pct(v):return round(float(np.mean(v))*100,2)
def med(v):return round(float(np.median(v)),2)if len(v)else None
def avg(v):return round(float(np.mean(v)),2)if len(v)else None
# Ventanas del análisis visual. El encuadre del templo excluye el cielo y los bordes a contraluz.
areas=dict(
    PI18=dict(abside=[[243,94],[254,65],[299,59],[345,80],[350,119],[309,116],[243,110]],
              torre=[[350,42],[365,26],[410,40],[410,131],[390,129],[366,119],[355,78]],
              arranque_pared=[[40,147],[170,132],[315,149],[356,177],[353,245],[298,278],[142,316],[42,328]],
              giro_pared=[[359,148],[382,153],[394,165],[394,215],[374,232],[360,242]],
              calzada=[[480,247],[558,243],[759,332],[695,377],[363,373],[439,313]]),
    PI22=dict(abside=[[220,62],[268,47],[322,73],[320,150],[229,145]],
              torre=[[334,30],[350,11],[396,25],[396,160],[342,153]],
              giro_pared=[[14,224],[85,242],[105,248],[104,312],[16,376]],
              calzada=[[380,298],[558,311],[822,432],[375,445]]),
    PI26=dict(abside=[[632,76],[697,40],[753,58],[755,154],[624,160]],
              torre=[[774,8],[849,8],[849,150],[774,153]],
              arranque_pared=[[20,329],[114,301],[222,267],[345,218],[352,246],[216,310],[101,359],[20,401]],
              calzada=[[449,235],[534,226],[738,431],[368,431]]),
    PV37=dict(testero_mineral=[[675,466],[728,463],[782,452],[782,468],[675,492]],
              giro_pared=[[591,418],[638,436],[659,450],[659,486],[591,465]],
              arranque_pared=[[432,436],[530,427],[554,426],[557,462],[499,461],[434,447]],
              calzada=[[299,453],[377,443],[442,464],[601,541],[266,542]]),
    HV32=dict(arranque_pared=[[759,334],[940,352],[989,364],[989,462],[863,403],[765,367]],
              calzada=[[557,305],[602,302],[690,423],[561,429]]))
def abrir(r,t):
    p=r/'Capturas'/(t['id']+'_'+t['modo']+'.png')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==t['png_sha256']
    a=np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)
    assert a.shape==(576,1024,3)
    return a
def malla(t):
    return {(i,z):v for i,z,x,y,v in t['muestras']}
def balance(t):
    v=malla(t)
    pares=[i for i,z in v if z==.06 and (i,-.08)in v and (i,-.29)in v]
    salida={}
    for k,j in [('todos',pares),('oeste',[i for i in pares if i<10]),('centro',[i for i in pares if 10<=i<32]),('giro',[i for i in pares if i>=32])]:
        if not j:continue
        muestra=lambda z:np.array([v[(i,z)]for i in j])
        corte=np.abs(muestra(.06)-muestra(-.08))
        canto=np.abs(muestra(-.08)-muestra(-.29))
        salida[k]=dict(n=len(j),contraste_corte_mediana=med(corte),contraste_corte_media=avg(corte),contraste_canto_medio=avg(canto),
                       brillo_albardilla_mediana=med(muestra(-.08)),brillo_pared_mediana=med(muestra(-.29)),cortes_con_salto_sup_10=int((corte>10).sum()))
    return salida
def medicion(raiz=R):
    serie=read(raiz/'Prueba_Three.json')
    tomas=serie['tomadas'];res={}
    for p in tomas:res.setdefault(p['id'],{})[p['modo']]=p
    assert len(tomas)==len(res)*3
    paneles={}
    for clave,q in res.items():
        assert q['sin']['pose']==q['clara']['pose']==q['plena']['pose']
        imgs={k:abrir(raiz,t)for k,t in q.items()}
        lum={k:(.2126*img[:,:,0]+.7152*img[:,:,1]+.0722*img[:,:,2])for k,img in imgs.items()}
        sol=lum['clara']-lum['plena']
        varia=np.max(np.abs(imgs['sin']-imgs['clara']),axis=2)>8.
        indicadores={}
        for zona,v in areas.get(clave,{}).items():
            pol=Polygon(v);x0,y0,x1,y1=np.int32(pol.bounds)
            y,x=np.mgrid[y0:y1,x0:x1];xy=contains_xy(pol,x+.5,y+.5)
            rec=lambda a:a[y0:y1,x0:x1][xy]
            a=rec(sol)
            indicadores[zona]=dict(pixeles=len(a),cambio_aparente_frente_a_sin_pct=pct(rec(varia)),sombra_evitada_mas_de_8_pct=pct(a>8),
                               brillo_medio={k:avg(rec(v))for k,v in lum.items()},ganancia_media_clara=avg(a),ganancia_maxima_clara=round(float(a.max()),2))
        paneles[clave]=dict(pk_m=q['sin']['pk_m'],sin_sha256=q['sin']['png_sha256'],
                   cambio_aparente_sin_a_clara_pct=pct(varia),sombra_evitada_mas_de_8_pct=pct(sol>8),
                   llamadas_anadidas=q['clara']['dibujos']-q['sin']['dibujos'],triangulos_anadidos=q['clara']['triangulos']-q['sin']['triangulos'],
                   contraste_sondas={k:balance(t)for k,t in q.items()},zonas=indicadores)
        assert q['clara']['triangulos']==q['plena']['triangulos']
    ms=[t['ms_dibujo_lectura']for t in tomas]
    return dict(vistas=paneles,escenas=len(tomas),tiempos_dibujo_lectura_ms=[round(min(ms),1),round(max(ms),1)],
                diferencia_maxima_m_o_rad=max(t['diferencia_maxima_m_o_rad']for t in tomas),
                gl=serie['gl'],cierre=serie['cierre'],hojas=serie['brotes'])
if __name__=='__main__':
    todo={}
    for carpeta in ['.','Version','Curva']:
        p=R/carpeta
        if not (p/'Prueba_Three.json').exists():continue
        todo[carpeta]=medicion(p)
        print(carpeta,todo[carpeta]['escenas'])
        for id,d in todo[carpeta]['vistas'].items():
            print(id,d['sin_sha256'][:7],d['llamadas_anadidas'],d['triangulos_anadidos'],
                  d['sombra_evitada_mas_de_8_pct'],[a['todos']['contraste_corte_mediana']for a in d['contraste_sondas'].values()if 'todos'in a],
                  [(k,v['cambio_aparente_frente_a_sin_pct'],v['sombra_evitada_mas_de_8_pct'])for k,v in d['zonas'].items()])
    out=dict(criterio='Cada terna mantiene la misma cámara y luz. Entre sin y clara se cuentan píxeles con cambio superior a 8 en cualquier canal. Entre clara y plena se mide diferencia de luminancia aparente superior a 8 en escala 0–255. Las ventanas son zonas de control visual, sin segmentación semántica. Las sondas proyectan las mitades de paño orientadas hacia la cámara, sin prueba de oclusión. Los tiempos incluyen la descarga de la imagen de WebGL y la conversión a PNG.',
             zonas_px_1024_576=areas,ensayos=todo)
    if '--guardar'in sys.argv:
        assert len(todo)==3
        save('Medicion.json',out)
