"""Desarrollo métrico de las cinco aristas en Blender y glTF. No requiere instalar Blender."""
from pathlib import Path
import numpy as np
from control_lateral import leer,sha,guardar,glb,geom,out

def fichas():
    refs=geom.parent/'Referencias'/'EsquinaCarcel'
    nombres=[out/'Carcel31F.glb',refs/'Esquina_clara.glb',out/'Castillo29F.glb']
    previos=[out/'Carcel31E.glb',refs/'Esquina_caliza.glb',out/'Castillo29D.glb']
    for actual,prev in zip(nombres,previos):
        todos=list(glb(actual))
        anteriores=list(glb(prev))
        claros=[(k,p[f],uv[f]) for k,p,f,uv in todos if k.startswith('Mampostería clara · ')]
        assert len(claros)==1
        k,t,uv=claros[0]
        tri=np.concatenate([p[f]for k,p,f,uv in todos])
        antes=np.concatenate([p[f]for k,p,f,uv in anteriores])
        # Conservación de la superficie independiente de su índice de primitiva.
        def orden(t):
            t=t.reshape((-1,9))
            return t[np.lexsort(t.T[::-1])]
        assert np.array_equal(orden(tri),orden(antes)),actual
        # La dimensión de cada arista de las caras vistas sobre la superficie de
        # caliza debe ser la misma que en su desarrollo.
        esp=np.linalg.norm(t-np.roll(t,1,axis=1),axis=-1)
        plano=np.linalg.norm(uv-np.roll(uv,1,axis=1),axis=-1)
        error=float(abs(esp-plano).max())
        assert error<.0005,(actual,error)
        yield actual,t,uv,dict(material=k,triangulos_material=len(t),triangulos_malla=len(tri),
             malla_anterior=prev.name,sha256=sha(actual),sha256_anterior=sha(prev),error_metrico_max_m=error,
             misma_geometria=True)

def principal():
    variantes=list(fichas())
    tramos={}
    P=np.array(leer(geom/'control_carcel.json')['control_xy_por_indice'][:6]+[[47.35,-20.64]])
    # En el código de la Cárcel, /33 prolonga el frente de 0541/5 hasta /32.
    # Se conservan las coordenadas del quiebro del modelo. La distancia real
    # de la esquina catastral a la recta aproximada se informa por separado.
    P1=P[1].copy()
    P[1]=P[0]+(P[2]-P[0])*np.linalg.norm(P[1]-P[0])/np.linalg.norm(P[2]-P[0])
    longitudes=np.linalg.norm(np.diff(P,axis=0),axis=-1)
    u=np.r_[0,np.cumsum(longitudes)]
    u=u-u[4]+(P[4]-[41,-33])@(P[5]-P[4])/longitudes[4]
    for i,modelo in enumerate((0,0,0,1,2),start=1):
        a,b=P[i:i+2]
        t=(b-a)/longitudes[i]
        n=np.array([t[1],-t[0],0])
        archivo,c,uv,r=variantes[modelo]
        nn=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]);nn/=np.linalg.norm(nn,axis=-1,keepdims=True)
        mask=nn@n>.99999
        assert np.count_nonzero(mask)==2
        p=c[mask]
        registro=uv[mask]
        exp=np.stack([u[i]+(p[:,:,:2]-a)@t,81-p[:,:,2]],axis=-1)
        e=np.abs(registro-exp).max(axis=(0,1))
        assert np.max(e)<1.e-4,(archivo,e)
        d=registro.reshape(-1,2)
        tramos['F0542-00-'+str(34-i).zfill(3)]=dict(archivo=archivo.name,
           caras_de_cierre=int(mask.sum()),u_esquinas_m=u[i:i+2].round(6).tolist(),u_min_max_revestido_m=[float(d[:,0].min()),float(d[:,0].max())],
           error_max_UV_m=e.tolist())
    cal=out/'Control'
    base=leer(cal/'Enrasada.json')
    for canal in ('Color','Altura'):
        assert sha(cal/('Enrasada_'+canal+'.png'))==base[canal.lower()]
    assert base['multiplicador']==1.12 and base['relieve_m']==.008 and base['periodo_m']==3.
    resultado=dict(protocolo='Ensayo de malla de los tres lotes de 0542. Comprobación de las UV en metros sobre cada fondo de muro. Los cercos interrumpen la textura y algunas juntas se rematan antes de cada esquina.',
        atribucion='Procedencia del volumen catastral en Docs/Geometria.md. Superficie gráfica sintética de estudio, sin medición del aparejo.',
        material=base,error_xy_aproximacion_541_542_m=float(np.linalg.norm(P1-P[1])),
        tramo=tramos,modelos={p.name:r for p,_,_,r in variantes})
    guardar(out/'Control_enrasada.json',resultado)
    print('Validado el desarrollo de',len(tramos),'frentes en',len(variantes),'modelos.')
if __name__=='__main__':principal()
