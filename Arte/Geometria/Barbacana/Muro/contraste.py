"""Compara densidad métrica y contraste del muro al llegar a 0585, sin render ni corrección de color.
Intersecciones en el plano (U,H), cada centímetro. Las normales casi extremas quedan fuera.
"""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
D=Path(__file__).resolve().parent
G=D.parents[1]
sys.path.insert(0,str(G))
from leer_glb import primitivas
def leer(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
capa=G.parent/'Nube/Borde.json'
piezas={'Remate':G/'Remate_ensayo.glb','Merlones':G.parent/'Precision/Merlones_ensayo.glb'}
caliza=G.parent/'Luz/Caliza'
espacio=leer(D.parent/'Nueve/Junta.json')['espacio']
T,O,N=(np.array(espacio[s])for s in 'TON')
luma=np.asarray([.2126,.7152,.0722])
paso=.01
def fijar(x,n=5):return round(float(x),n)
def leer_img(p):
    im=np.asarray(Image.open(p).convert('RGB')).astype('f')/255.
    return im
def info(a):
    med=fijar(np.median(a))
    return dict(media=fijar(np.mean(a)),mediana=med,p05=fijar(np.percentile(a,5)),p95=fijar(np.percentile(a,95)),cv=fijar(a.std()/a.mean()))
def proyectar(nombre,modo_caliza):
    if nombre=='Borde':
        ref=leer(capa)
        v=np.asarray(ref['vertices']);r=np.asarray(ref['triangulos'])
        f=r[r[:,3]>0,:3]
        x=(v[:,:2]-O)@T
        a=(np.frombuffer(bytes.fromhex(lectura['coeficiente_color_sRGB']),dtype='u1')/255+.055)/1.055
        c=np.repeat((a**2.4)[None,:],len(v),axis=0)
        uv=np.column_stack((x/(88/3),1-(v[:,2]-75.5)/(44/3)))
        mapa=leer_img(D/'Color.png')
        alto=leer_img(D/'Altura.png')[:,:,0]*lectura['relieve_m']
        modo='nearest';err=0
    else:
        p=piezas[nombre]
        k,v,n,c,u,f=next(r for r in primitivas(p)if r[0].startswith('Mampostería'))
        x=(v[:,:2]-O)@T
        mask=((n[:,:2]@N<-.5)&(np.abs(n[:,2])<.49))
        f=f[np.all(mask[f],axis=1)]
        vn=np.unique(f)
        err=float(np.max(np.abs(np.column_stack((x[vn],1-v[vn,2]))-u[vn])))
        assert err<.00002,(nombre,err)
        uv=u/3.
        mapa=leer_img(caliza/'Caliza_Color.png')
        alto=leer_img(caliza/'Caliza_Altura.png')[:,:,0]*cl['relieve_m']
        if modo_caliza=='B':
            meta=leer(D/'Mapas.json')
            uv=np.column_stack((u[:,0]/meta['ancho_m'],1-(1-u[:,1]-meta['cota_inferior_m'])/meta['fondo_m']))
            mapa=leer_img(D/'Color.png')
            alto=leer_img(D/'Altura.png')[:,:,0]*meta['relieve_m']
        if modo_caliza=='C':
            mapa=mapa*.575+.425*np.array([.74,.733,.701])
            alto*=.033/cl['relieve_m']
        modo='grid-wrap' 
    # Una muestra por celda de 1 cm sobre el plano visto desde calle.
    planos=np.column_stack([x,v[:,2]])
    origen=np.floor(planos.min(axis=0)/paso).astype(int)
    shape=np.ceil(planos.max(axis=0)/paso).astype(int)-origen+1
    out=np.full((shape[1],shape[0]),np.nan)
    altura=out.copy()
    profundidad=out.copy()
    coords=planos/paso-origen-.5
    for fi in f:
        p=coords[fi]
        a,b,d=p
        M=np.column_stack((b-a,d-a))
        if abs(np.linalg.det(M))<1.e-5:continue
        x0,y0=np.maximum(np.ceil(p.min(axis=0)).astype(int),0)
        x1,y1=np.minimum(np.floor(p.max(axis=0)).astype(int),shape-1)
        if y1<y0 or x1<x0:continue
        y,xp=np.mgrid[y0:y1+1,x0:x1+1]
        q=np.column_stack([xp.ravel(),y.ravel()])
        st=(q-a)@np.linalg.inv(M).T
        w=np.column_stack([1-st.sum(axis=1),st])
        good=w.min(axis=1)>-1.e-9
        if not good.any():continue
        w=w[good];xp,y=q[good].T
        t=w@uv[fi]
        profundidad0=w@((v[fi,:2]-O)@N)
        poner=~np.isfinite(profundidad[y,xp])|(profundidad0<profundidad[y,xp])
        coord=(t[:,1]*mapa.shape[0]-.5,t[:,0]*mapa.shape[1]-.5)
        mult=np.array([map_coordinates(chan,coord,order=1,mode=modo)for chan in mapa.transpose(2,0,1)]).T
        bri=((w@c[fi])*mult)@luma
        alt=map_coordinates(alto,coord,order=1,mode=modo)
        ii=(y[poner],xp[poner])
        out[ii]=bri[poner];altura[ii]=alt[poner];profundidad[ii]=profundidad0[poner]
    return out,altura,(np.arange(shape[0])+.5+origen[0])*paso,(np.arange(shape[1])+.5+origen[1])*paso,err
def resumen(C,H,dx,dz,m):
    idx=m&np.isfinite(C)
    a=C[idx];b=H[idx]
    # Cambio absoluto en un centímetro. El 90º percentil recoge cantos y cambios bruscos.
    hv=idx[1:,:]&idx[:-1,:];hh=idx[:,1:]&idx[:,:-1]
    def tasa(c):
        return np.r_[np.abs(np.diff(c,axis=1))[hh],np.abs(np.diff(c,axis=0))[hv]]
    jumps=tasa(C);jy=tasa(H)
    return dict(n=len(a),luminancia_lineal=info(a),altura_mm=info(b*1000),
              gradiente_medio_por_cm=fijar(jumps.mean()),gradiente_p90_por_cm=fijar(np.percentile(jumps,90)),
              relieve_p90_mm_en_un_cm=fijar(np.percentile(jy,90)*1000),fraccion_saltos_008=fijar((jumps>.08).mean()))
lectura=leer(D/'Mapas.json');cl=leer(caliza/'Caliza.json')
def main(modo):
    assert modo in 'ABC'
    result={};errores={}
    for k in ['Borde','Merlones','Remate']:
        c,h,x,z,e=proyectar(k,modo)
        errores[k]=fijar(e*1000,6)
        X,Z=np.meshgrid(x,z)
        paños={'Borde':{'Borde alto':(Z>=80.4)&(X<21.5),'Borde a la altura de la coronación':(Z>85.3)&(Z<86)&(X<21.5),
            'Borde en encuentro':(Z>=80.4)&(X>20.68)&(X<21.5),'Borde bajo':Z<79.35},
            'Merlones':{'Merlones':Z>86.235},
            'Remate':{'Remate en encuentro':(X<22.30)&(X>21.5)&(Z>=80.4),'Remate alto':(Z>=80.4)&(X>22.5)}}[k]
        for nombre,idx in paños.items():
            r=resumen(c,h,X,Z,idx);result[nombre]=r
            print(nombre,r['n'],r['luminancia_lineal'],r['gradiente_medio_por_cm'],r['relieve_p90_mm_en_un_cm'])
    rutas=[*piezas.values(),capa,D/'Color.png',D/'Altura.png',caliza/'Caliza_Color.png',caliza/'Caliza_Altura.png']
    a=dict(variante=modo,paso_proyectado_m=paso,resolucion_px_m={'Borde':fijar(lectura['tamano_px'][0]/lectura['ancho_m']),'Remate_y_Merlones':fijar(cl['n']/cl['periodo_m'] if modo!='B' else lectura['tamano_px'][0]/lectura['ancho_m'])},
        criterio='Plano frontal U,H visto desde Barbacana. Color de vértices por textura en lineal con muestreo bilineal y sin luz ni sombras. La altura solo perturba normales. Un salto mide dos muestras contiguas en el mismo paño. El coeficiente de variación es desviación típica partida por la media.',
        limites='La densidad es la de los modelos. No se conocen el aparejo unidad a unidad ni el albedo físico. Los dos procedimientos de material no tienen continuidad de junta individual.',
        error_metrico_UV_max_mm=errores,paños=result,sha256={str(p.relative_to(G.parent)):sha(p)for p in rutas})
    destino=D/'Contraste.json' if modo=='A' else D/('Continuidad/Contraste_'+modo+'.json')
    destino.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'A')
