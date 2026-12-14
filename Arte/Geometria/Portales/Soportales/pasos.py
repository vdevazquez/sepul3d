"""Contrasta los desplazamientos del motor a 60 Hz con los triángulos reales del GLB."""
from pies import *
import subprocess
def ensayo():
    cargar()
    nueva='--fondo' in sys.argv
    larga='--larga' in sys.argv
    prefijo=('Largos'if larga else 'Pasos')+('19'if nueva else '')
    d=json.loads(subprocess.check_output(['node',str(P/'pasos.mjs')]+(['--fondo']if nueva else [])+(['--larga']if larga else [])))
    # Se verifica el brazo de cámara en 3D frente a los cuatro GLB de la galería.
    m=np.concatenate(list(trias.values()))
    tree=sh.STRtree(sh.box(m[:,:,0].min(1),m[:,:,1].min(1),m[:,:,0].max(1),m[:,:,1].max(1)))
    t0=m[:,0];t1=m[:,1]-t0;t2=m[:,2]-t0
    def teste(fotogramas):
        a,b,h,pose=zip(*fotogramas)
        a,b=np.array(a),np.array(b)
        direcc=b-a
        # Se evitan tramos de cámara coincidentes con la posición del jugador.
        lineas=sh.linestrings(np.stack([a[:,:2],b[:,:2]],axis=1))
        i,j=tree.query(lineas)
        P1=np.cross(direcc[i],t2[j])
        Q=a[i]-t0[j]
        P2=np.cross(Q,t1[j])
        dot=lambda x,y:np.einsum('ij,ij->i',x,y)
        det=dot(t1[j],P1)
        mask=np.abs(det)>1.e-10
        det=np.where(mask,det,1.)
        u=dot(Q,P1)/det;v=dot(direcc[i],P2)/det
        ti=dot(t2[j],P2)/det
        idx=mask&(ti>1e-5)&(ti<.99999)&(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1.e-9)
        f=np.unique(i[idx])
        out=dict(rayos_brazo=int(sum(np.linalg.norm(direcc,axis=1)>.0001)),interceptados=len(f))
        if len(f):
            z=np.flatnonzero(idx)[np.argmin(ti[idx])]
            out.update(diagnostico=dict(cuadro=int(i[z]+1),origen=a[i[z]].round(6),camara=b[i[z]].round(6),
                interseccion=(a[i[z]]+ti[z]*direcc[i[z]]).round(6),fraccion=round(ti[z],5)))
        return out
    caminos=d['traza']
    registro=[]
    for b in caminos:
        if 'omitir' in b:continue
        fot=b.pop('fotogramas');b['cuadros']=len(fot)
        b.update(teste(fot))
        if not larga and b['direccion']==-1 and not b['run'] and not b['first'] and b['boca'] in ('19-1','19-2'):
            b['muestras_camara']={i+1:fot[i] for i in range(0,len(fot),4)}

        registro.append(dict(boca=b['boca'],sentido=('entrar'if b['direccion']>0 else 'salir'),
            paso=('carrera' if b['run']else 'andar'),camara=('primera' if b['first']else 'tercera'),
            llega=b['llego'],error_m=round(b['error'],4),pasos=b['cuadros'],
            delta_z_max_m=round(b['subidaMax'],5),contactos=b['invasiones'],choques_camara=b['choques'],
            muestras_de_brazo=b['rayos_brazo'],muestras_ocultas=b['interceptados']))
        if b['interceptados']:print(b['boca'],b['direccion'],b['run'],b['interceptados'],b['diagnostico']['interseccion'])
    csvd(prefijo+'.csv',registro)
    d.update(cotejo=('Se ensayan líneas paralelas de galería a 0,65, 1 y 1,25 m del fondo de las cinco galerías sin intersección DGC. 'if larga else 'Se ensayan los doce ejes de boca. ')+'Prueba de la simulación de movimiento y cámara de World.step y World.camera en su configuración de ensayo. Solo se inicia una vuelta si los dos extremos están fuera de las huellas cerradas. Dos velocidades y dos cámaras. Las colisiones del brazo se cruzan por separado con los triángulos de Piedra, Metal, Madera y otros materiales de los cuatro conjuntos de soportales por debajo de Z local 83,5 m.',
             totales=dict(previstos=len(caminos),ejecutados=len(registro),completos=sum(int(o['llega'])for o in registro),
                pasos=sum(r['pasos']for r in registro),
                invasiones=sum(r['contactos']for r in registro),choques_camara=sum(r['choques_camara']for r in registro),
                rayos=sum(r['muestras_de_brazo']for r in registro),ocultos=sum(r['muestras_ocultas']for r in registro)),
             sha256=programas)
    guardar(prefijo+'.json',d);print(d['totales'])
if __name__=='__main__':ensayo()
