"""Contraste de la cresta del modelo en el mismo encuadre que las vistas de registro.
Se evalúa la proyección de la malla exportada y se excluye la espadaña.
"""
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
import struct,json,sys,hashlib
root=Path(__file__).parent.resolve()
read=lambda p:json.loads(Path(p).read_text(encoding="utf-8"))
poses=read(root/'control_camaras.json')['camaras']
# Muestras de la arista observada. Separación de cuatro sectores en orden visual.
obs=[
 [[(254,257),(267,253),(281,248),(295,239),(312,234),(328,232),(346,231)],
  [(361,211),(371,210),(432,211),(443,215),(456,220)],
  [(469,225),(484,223),(496,225),(509,228),(524,232),(535,235),(551,238),(564,240),(580,243),(594,248),(602,251)],
  [(611,248),(617,241),(623,233)]],
 [[(360,192),(374,183),(388,178),(401,172),(419,166),(434,155),(449,147),(461,143),(477,142)],
  [(493,118),(505,113),(564,116),(576,119),(590,124)],
  [(605,124),(619,119),(633,122),(647,123),(661,125),(676,128),(689,130),(704,133),(718,135),(733,137),(745,142)],
  [(754,140),(760,132),(769,118)]],
 [[(119,413),(138,405),(156,395),(175,386),(194,378),(212,366),(233,353),(249,341),(269,326),(284,321),(301,314),(316,309)],
  [(334,247),(344,237),(359,221),(371,218),(464,232),(477,234),(493,238),(505,244),(519,255)],
  [(538,259),(554,255),(569,247),(582,246),(597,250),(613,252),(629,253),(642,256),(661,260),(674,261),(691,261),(707,264),(725,267),(740,269),(755,269),(772,274),(789,277),(805,278)],
  [(817,273),(828,257),(842,235),(851,233)]]]
def glb(path):
    blob=path.read_bytes()
    n=struct.unpack_from('<I',blob,12)[0]
    info=json.loads(blob[20:20+n])
    start=28+n
    def value(i):
        acc=info['accessors'][i];view=info['bufferViews'][acc['bufferView']]
        k=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[acc['type']]
        dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']]
        return np.frombuffer(blob,dtype,acc['count']*k,start+view.get('byteOffset',0)+acc.get('byteOffset',0)).reshape((-1,k))
    for node in info['nodes']:
        assert not node.get('rotation')and not node.get('scale')
        for q in info['meshes'][node['mesh']]['primitives']:
            a=q['attributes']
            p=value(a['POSITION'])+np.array(node['translation'])
            x,h,neg=p.T
            f=value(q['indices']).reshape((-1,3))
            yield info['materials'][q['material']]['name'],np.c_[x,-neg,h],f,value(a['TEXCOORD_0'])
def silhouette(path):
    lines=[]
    for _,v,tri,_ in glb(path):
        ab=tri.reshape(-1)
        bc=tri[:,[1,2,0]].reshape(-1)
        # Excluir cotas bajas para acotar la memoria.
        ok=(v[ab,2]>93.0)|(v[bc,2]>93.)
        lines.extend([np.stack([v[ab[ok]],v[bc[ok]]],1)])
    edges=np.vstack(lines)
    results=[];excluded=[]
    for s,observed in zip(poses,obs):
        p=s['pose_foco_descentrado']
        a,b,w,q=p[3:7]
        rot=Rotation.from_euler('ZYX',[a,w,b]).as_matrix()
        x,y,z=np.moveaxis((edges-p[:3])@rot,-1,0)
        px=480+q*x/y+p[7];py=s['alto']/2-q*z/y+p[8]
        peaks=px[edges[...,2]>98.14]
        excluded.append([np.array([(np.min(peaks)<=u<=np.max(peaks)) for u,v in sector])for sector in observed])
        def height(u):
            ok=(px.min(axis=1)<=u)&(px.max(axis=1)>=u)&(np.ptp(px,axis=1)>1.e-6)
            a,b=px[ok].T;c,d=py[ok].T
            return float(np.min(c+(u-a)*(d-c)/(b-a)))
        results.append([np.array([height(u)-v for u,v in sector]) for sector in observed])
    return results,excluded
def stats(v):
    return {'n':len(v),**{k:round(float(q),3)for k,q in zip(['mediana','p95','max'],np.percentile(abs(v),[50,95,100]))}}
def main():
    before=root/'Control.glb'
    after=Path(sys.argv[1])if len(sys.argv)>1 else root.parent/'Castillo_ensayo.glb'
    out=dict(sha_control=hashlib.sha256(before.read_bytes()).hexdigest(),sha_ensayo=hashlib.sha256(after.read_bytes()).hexdigest(),tramos=[],
     metodo='Proyección del borde superior de los GLB sin simplificar. En cada horizontal se compara la primera intersección vertical con las lecturas en las tres vistas. Se excluye la espadaña con nido. Los ajustes utilizan referencias comunes. No es una validación de campo.')
    (a,c),(b,d)=silhouette(before),silhouette(after)
    va=[];vb=[]
    for yr,points,v,w,exc,exd in zip([2016,2018,2025],obs,a,b,c,d):
        for title,px,A,B,X,Y in zip(['izquierda','centro','derecha','resalte'],points,v,w,exc,exd):
            use=~(X|Y)
            va.append(A[use]);vb.append(B[use])
            item=dict(vista=yr,zona=title,puntos_px=px,bajo_espadana_o_nido=(X|Y).tolist(),control_px=stats(A[use]),ensayo_px=stats(B[use]),diferencia_control_px=A.round(2).tolist(),diferencia_ensayo_px=B.round(2).tolist())
            out['tramos'].append(item)
            print(yr,title,stats(A)['mediana'],stats(B)['mediana'],B.round(1))
    out['criterio']='Se excluyen todas las columnas que intersectan el rango proyectado de los vértices situados por encima de Z local 98,14 m en cualquiera de los dos ensayos. La tabla completa se conserva con esas columnas marcadas.'
    out['mamposteria_px']={'control':stats(np.hstack(va)),'ensayo':stats(np.hstack(vb))}
    print(out['mamposteria_px'])
    out['total_px']={'control':stats(np.hstack([j for i in a for j in i])),'ensayo':stats(np.hstack([j for i in b for j in i]))}
    print(out['total_px'])
    (after.parent/'control_perfil.json'if len(sys.argv)>1 else root/'control_perfil.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
