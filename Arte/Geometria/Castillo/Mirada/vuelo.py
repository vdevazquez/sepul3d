"""Cruza ecos PNOA de coronación con caras del GLB publicado. Lee LAZ local sin copiar puntos."""
import sys
sys.dont_write_bytecode=True
from proyeccion import *
sys.path.insert(0,str(G/'Portales'))
import campanas

def tri(lote):
    caras=[];mat=[]
    for nombre,v,n,c,u,idx in primitivas(lote):
        t=v[idx]
        sel=(t[:,:,2].max(1)>97.5)
        t=t[sel];caras.extend(t)
        mat.extend([nombre.split(' · ')[0]]*len(t))
    return np.asarray(caras),np.asarray(mat)

def maximo(puntos,faces,mat):
    # Rayos verticales sobre la malla renderizada sin descartar las normales opuestas.
    a,b,c=faces.transpose(1,0,2)
    e=b-a;f=c-a
    det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
    ok=abs(det)>1.e-10
    det[~ok]=1.
    k=[];alt=[]
    for q in puntos:
        v=q-a[:,:2]
        u=(v[:,0]*f[:,1]-v[:,1]*f[:,0])/det
        w=(v[:,1]*e[:,0]-v[:,0]*e[:,1])/det
        good=ok&(u>=-1.e-7)&(w>=-1.e-7)&(u+w<=1.0000001)
        z=np.where(good,a[:,2]+u*e[:,2]+w*f[:,2],-np.inf)
        i=z.argmax()
        k.append(mat[i]if np.isfinite(z[i])else 'fuera')
        alt.append(z[i]if np.isfinite(z[i])else np.nan)
    return np.array(k),np.array(alt)

def ejecutar(lote,destino):
    faces,mat=tri(lote)
    report={}
    for ano in (2018,2025):
        x,y=mundo
        r=campanas.ventana(ano,x-3.,x+3.,y-3.,y+3.)
        uv=(r[:,:2]-mundo)@np.stack([X,Y]).T
        valid=(abs(uv[:,0])<=2.1)&(abs(uv[:,1])<=2.1)&(r[:,2]>98.6)
        puntos=r[valid];uv=uv[valid]
        assert len(puntos)>0
        tipo,altura=maximo(puntos[:,:2],faces,mat)
        def grupos(ids):
            q=puntos[ids]
            if not len(q):return {'n':0}
            dz=altura[ids]-q[:,2]
            return dict(n=len(q),z_local_m=cuant(q[:,2]),en_modelo=int(np.sum(np.isfinite(dz))),
                        dz_m=cuant(dz[np.isfinite(dz)]) if np.isfinite(dz).any() else None)
        dd={}
        for radio in [0,.075,.15,.30]:
            K=[(0.,0.)]+[(radio*math.cos(a),radio*math.sin(a))for a in np.arange(0.,2*math.pi,math.pi/8)if radio>0]
            errs=[]
            for dx,dy in K:
                _,h=maximo(puntos[:,:2]+[dx,dy],faces,mat)
                errs.append(h-puntos[:,2])
            E=np.array(errs)
            e=np.minimum(np.abs(np.where(np.isfinite(E),E,np.inf)),np.inf).min(0)
            dd[str(radio)]=dict(desvios_horizontales=len(K),con_malla=int(np.isfinite(e).sum()),
                 residuo_vertical_min_abs_m=cuant(e[np.isfinite(e)])if np.isfinite(e).any()else None,
                 compatibilidad_15cm=int(sum(e<.15)))
        report[str(ano)]={'sha256_laz':campanas.FIRMAS[ano],'todos':grupos(slice(None)),
            'clasificaciones':{str(int(v)):int(sum(puntos[:,3]==v))for v in np.unique(puntos[:,3])},
            'banda_sobre_101_5m':grupos(puntos[:,2]>101.5),
            'banda_coincidente_con_nido':grupos((puntos[:,2]>101.5)&(tipo=='Madera')),
            'por_material':{m:grupos(tipo==m)for m in np.unique(tipo)},'sensibilidad':dd}
        print(ano,json.dumps(report[str(ano)],ensure_ascii=False))
    salida=dict(sha256_glb=sha(lote),ventana='En ejes de espadaña a ±2,1 m del centro. Cota local superior a 98,60 m. Sin trasladar los vuelos entre sí.',
                vertical='Altura de la primera intersección desde arriba menos la del eco, en m. Orden mínimo, mediana, p95 y máximo. El nido es Madera y la cruz y campanas son Metal. Sin correcciones por clase.',
                sensibilidad='Cada radio usa para cada eco la mejor aproximación entre XY original y 16 direcciones a esa distancia. Control optimista de sensibilidad al borde, sin corregir la posición de la malla ni del vuelo.',
                comparacion=report)
    (destino/'Vuelo.json').write_text(json.dumps(salida,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    # Las dos comparaciones conservan idéntica ventana y mismo corte de altura.
    if '--corona' in sys.argv:
        ejecutar(aqui/'Corona'/'Reloj_E.glb',aqui/'Corona')
    elif '--trenza' in sys.argv:
        ejecutar(aqui/'Trenza'/'Reloj_D.glb',aqui/'Trenza')
    elif '--perfil' in sys.argv:
        ejecutar(aqui/'Perfil'/'Reloj_C.glb',aqui/'Perfil')
    else:ejecutar(glb,aqui)
