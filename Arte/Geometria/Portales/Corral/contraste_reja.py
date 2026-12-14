"""Control de la diferencia entre el GLB de partida y el de la reja recalzada."""
from pathlib import Path
import hashlib,json,struct,sys
from collections import Counter
import numpy as np
from reja import espacio,T,N
def piezas(f):
    data=Path(f).read_bytes()
    magic,version,total,n,tag=struct.unpack_from('<4sIII4s',data,0)
    assert magic==b'glTF'and version==2 and len(data)==total and tag==b'JSON'
    doc=json.loads(data[20:20+n])
    inicio=28+n
    def campo(i):
        a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
        assert 'byteStride'not in b
        count={'VEC3':3,'SCALAR':1}[a['type']]
        dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(data,dtype,a['count']*count,inicio+b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,count)
    materiales={}
    for o in doc['nodes']:
        assert all(k not in o for k in ['matrix','rotation','scale'])
        trans=np.array(o.get('translation',[0.,0.,0.]))
        for mat in doc['meshes'][o['mesh']]['primitives']:
            base=doc['materials'][mat['material']]['name'].split(' · ')[0]
            assert base not in materiales
            coords=(campo(mat['attributes']['POSITION']).astype(float)+trans)[:,[0,2,1]]*[1,-1,1]
            normales=campo(mat['attributes']['NORMAL'])[:,[0,2,1]]*[1,-1,1]
            ii=campo(mat['indices']).reshape((-1,3))
            tri=coords[ii]
            n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            e=np.linalg.norm(n,axis=1)
            assert np.all(e>1.e-9)
            dot=(n[:,None,:]*normales[ii]).sum(2)/e[:,None]
            materiales[base]=(tri,dot.min(1))
    return materiales
def cambio(ref,m,nuevo=False):
    out={}
    for nombre,(t,n) in ref.items():
        orig=Counter(a.tobytes()for a in m[nombre][0])
        idx=[]
        for j,f in enumerate(t):
            if orig[f.tobytes()]:orig[f.tobytes()]-=1
            else:idx.append(j)
        d={'total':len(t),'diferentes':len(idx)}
        if idx:
            dif=t[idx]
            q=dif[:,:,:2]-espacio(0,0)
            uv=np.stack([q@T,q@N,dif[:,:,2]],axis=2)
            assert nombre in ('Piedra','Metal') and n[idx].min()>.999
            placa=np.all(uv[:,:,0]<-5,axis=1)
            if placa.any():
                assert nuevo and nombre=='Piedra' and np.sum(placa)==24
                # El eje local de la placa queda a 6,49 m del centro de reja.
                local=uv[placa].reshape(-1,3)
                lo=local.min(0);hi=local.max(0)
                assert lo[0]>-6.564 and hi[0]<-6.416
                assert lo[1]>.1109 and hi[1]<.1301 and lo[2]>77.994 and hi[2]<78.144
                d['placa']=dict(triangulos=int(placa.sum()),inferior_udz_m=lo.round(6).tolist(),superior_udz_m=hi.round(6).tolist())
            fin=uv[~placa].reshape(-1,3)
            lo=fin.min(0);hi=fin.max(0)
            assert lo[0]>-.672 and hi[0]<.672
            assert lo[1]>.0659 and hi[1]<.17301 and lo[2]>75.28 and hi[2]<77.9851
            d['reja']=dict(triangulos=int((~placa).sum()),inferior_udz_m=lo.round(6).tolist(),superior_udz_m=hi.round(6).tolist())
            d['normal_minima']=float(n[idx].min())
        out[nombre]=d
    return out
def comparar(a,b):
    x=piezas(a);y=piezas(b)
    assert len(x)==len(y)==5
    return {'anterior':hashlib.sha256(a.read_bytes()).hexdigest(),'actual':hashlib.sha256(b.read_bytes()).hexdigest(),
            'retirados':cambio(x,y),'repuestos':cambio(y,x,True)}
if __name__=='__main__':
    x=comparar(*[Path(t)for t in sys.argv[1:3]])
    print(json.dumps(x,ensure_ascii=False,indent=1))
