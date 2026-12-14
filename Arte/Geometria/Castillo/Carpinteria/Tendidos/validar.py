"""Verificación estática de encuentros y proyección del tendido lateral sobre las tres fotografías."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from control import mallas as pares,trias,sha
from obstaculos import mallas,colisiones
from tendidos import *
import os
def foto(q,nombre,k):
    x,y=np.array(traza[nombre][k]).T
    p=proy(k,q)
    assert np.diff(p[:,0]).min()>0
    dentro=(x>=p[0,0])&(x<=p[-1,0])
    dif=np.interp(x[dentro],p[:,0],p[:,1])-y[dentro]
    return dict(n=int(dentro.sum()),fuera=int((~dentro).sum()),error_abs_med_max_px=np.quantile(np.abs(dif),[.5,1.]).round(3).tolist())
def evaluar():
    archivo=D/'Tendido.glb'
    info=leer(archivo.with_suffix('.json'))
    anterior=D.parent/'Portada.glb'
    assert sha(anterior)==info['antecedente']and sha(archivo)==info['sha256_glb']
    assert sha(archivo.with_suffix('.blend'))==info['sha256_blend']
    A=pares(anterior);B=pares(archivo)
    res={'fuentes':{k:sha(D/k)for k in ['modelo.py','cables.py','tendidos.py','obstaculos.py','validar.py']},'antecedente':sha(anterior),'modelo':sha(archivo),'script':sha(Path(__file__)),
         'intactos':{},'tendidos':{}}
    for k in A:
        ta,tb=trias(A[k],11),trias(B[k],11)
        res['intactos'][k]=(ta&tb).total()
        if k!='Metal':assert ta==tb
        else:
            assert (ta-tb).total()==28
            prev=np.array([np.frombuffer(t,'<f4').reshape((3,11))for t in (ta-tb).elements()])[:,:,:3]
            q=local(prev.reshape((-1,3)))
            assert np.max(np.abs(np.stack([q.min(0),q.max(0)]).T-info['tramo_previo_m']))<.000015
            altas=np.array([np.frombuffer(t,'<f4').reshape((3,11))for t in (tb-ta).elements()])
            a,b,c=np.transpose(altas[:,:,:3],(1,0,2));pr=np.cross(b-a,c-a)
            norm=np.linalg.norm(pr,axis=1)
            vn=np.einsum('ij,ikj->ik',pr/norm[:,None],altas[:,:,3:6])
            assert norm.min()>1e-6 and np.min(vn)>.997
            res['metal']={'bajas':len(prev),'altas':len(altas),'coseno_minimo':float(np.min(vn)),'area_min_mm2':float(norm.min()*5e5)}
    suelo=G.parent/'Nube/suelo2025.json'
    res['suelo']=sha(suelo)
    rejilla=np.array(leer(suelo))
    m=list(mallas())
    for nom,r in info['tramos'].items():
        q=np.array(r['xyz'])
        cruces=list(colisiones(nom,m,q))
        t=dict(longitud_m=r['longitud_m'],contactos_previos=[dict(componente=k,estacion=j,xyz=w.round(6).tolist())for k,j,w in cruces])
        res['tendidos'][nom]=t
        if nom not in ('Trigo','Barbacana'):continue
        assert any(j<=.25 for k,j,p in cruces),(nom,'sin contacto inicial')
        assert any(j>=17.75 for k,j,p in cruces),(nom,'sin contacto final')
        assert all(j<.25 or j>17.75 for k,j,p in cruces),(nom,'contacto en medio del vano')
        t['lecturas']={k:foto(q,nom,k)for k in vistas}
        s=np.linspace(0,len(q)-1,361)
        x,y,z=[np.interp(s,np.arange(len(q)),cad)for cad in q.T]
        i,j=(152.5-y)*2,(152.5+x)*2
        a,b=i.astype(int),j.astype(int);u,v=i-a,j-b
        h=np.where(u+v<=1,(1-u-v)*rejilla[a,b]+u*rejilla[a+1,b]+v*rejilla[a,b+1],
            (u+v-1)*rejilla[a+1,b+1]+(1-u)*rejilla[a,b+1]+(1-v)*rejilla[a+1,b])
        t['altura_libre_sobre_rejilla_m']=float(np.min(z-h-r['radio_m']))
        assert t['altura_libre_sobre_rejilla_m']>4.5
        print(nom,'contactos',[(k,round(j,3))for k,j,w in cruces],'libre',t['altura_libre_sobre_rejilla_m'],'foto',t['lecturas'])
    (archivo.parent/'Malla.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Intactos',sum(res['intactos'].values()),res['metal'])
if __name__=='__main__':evaluar()
