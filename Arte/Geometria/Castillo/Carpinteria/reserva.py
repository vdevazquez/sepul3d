"""Contraste con la foto de 2016, apartada durante el modelado de la madera y el zócalo."""
from medir import D,G,leer,sha,np,sys,Path,gauss,resample,correlacion,medidas,eje,res,Image,json,map_coordinates
from scipy.signal import find_peaks
from scipy.spatial.transform import Rotation
def reserva(f):
    firma=sha(f)
    assert firma=='cc0ef6c61e0d29ae0cb6eec3900c6473346166552b29fbc0efd9cbf072ff105a'
    # Luz de la portada. El cuarto ángulo reconstruido, abajo a la derecha, está ocluido.
    b=np.array([[2043.,2111.],[2235.,2105.],[2245.,2383.],[2049.,2390.]])
    s,c=resample(f,b)
    # Queda fuera el extremo de la hoja de la derecha por ocultación.
    # El mismo recorte se aplica a los dos alzados de Blender.
    def prueba(z):
        d=z[:,52:326].mean(1)
        w=np.linspace(6,12,601)
        e=np.abs(np.exp((2j*np.pi)*np.outer(w,eje))@(np.hanning(res)*d))
        i=np.argmax(e)
        # Comprobar la hoja izquierda con autocorrelación en los límites
        # de la muestra de 2025. Se excluye la otra hoja por la ocultación.
        top=[]
        for paso in range(33,68):
            a=z[76:354,42:168-paso].ravel()
            y=z[76:354,42+paso:168].ravel()
            top.append(np.corrcoef(a,y)[0,1])
        j=int(np.argmax(top))
        return dict(ciclos_altura=round(float(w[i]),3),autocorrelacion_u=round(float(top[j]),5),
                    paso_est_m=[round((j+33)/res*medidas[0],6),round(medidas[1]/w[i],6)])
    datos={'origen':'Benjamín Núñez González, 02/07/2016, CC BY-SA 4.0, imagen completa de 4000 × 3000.',
           'archivo':'https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonzalez,_Sep%C3%BAlveda,_2016_02.jpg',
           'firma':firma,'script':sha(Path(__file__)),'contorno_px':b.tolist(),
           'limite':'Sombra intensa y esquina inferior derecha oculta. La medida vertical usa el intervalo de 13 a 81,5 % del vano. La medida horizontal usa solo la hoja izquierda. Los contrastes no se consideran equivalentes a una medida del color.',
           'madera':{'2016':prueba(c)}}
    if (D/'Vistas.json').exists():
        from medir import box
        for k,r in leer(D/'Vistas.json')['lotes'].items():
            imagen=r['vistas']['Baja']
            ruta=D/'Vistas'/imagen['captura']
            assert sha(ruta)==imagen['sha256']
            datos['madera'][k]=prueba(resample(ruta,box)[1])
    optica=G/'Castillo/Mirada/Proyeccion.json'
    datos['optica']=sha(optica)
    p=np.asarray(leer(optica)['mediciones']['2016']['lecturas']['foto']['pose'])
    r=Rotation.from_euler('ZYX',[p[3],p[5],p[4]]).as_matrix()
    P=np.array([47.35,-20.64])
    T=np.array([3.34,9.36]);T/=np.linalg.norm(T);N=T[::-1]*[1,-1]
    with Image.open(f)as im:array=np.asarray(im.crop((1450,2300,2670,2550)).convert('L'),dtype=float)
    datos['piedra']=[]
    datos['Zocalo.json']=sha(D/'Zocalo.json')
    # Intersección de la coronación con el canto del umbral. La esquina
    # exterior izquierda y el apoyo derecho del vano están ocultos.
    fijo=np.array([2049.,2403.])
    n=(fijo*960./4000.-[480+p[7],360+p[8]])/p[6]
    d=r@np.array([n[0],1,-n[1]])
    def localizar(v):
        q=p[:3]+d*((P+N*v-p[:2])@N)/(d[:2]@N)
        return np.r_[(q[:2]-P)@T,q[2]]
    podio=localizar(.165)
    sesgo=podio[0]-4.724
    datos['fijo_izquierda']={'punto':'Borde vertical de la jamba izquierda sobre el labio del zócalo',
        'original_px':fijo.tolist(),'u_z_proyectados_m':podio.round(6).tolist(),
        'u_referencia_m':4.724,'sesgo_m':round(float(sesgo),6),
        'u_z_segun_fondo_de_120_y_173mm_m':[localizar(f).round(6).tolist()for f in (.120,.173)],
        'criterio':'Se descuenta la desviación del pie de jamba en el mismo plano. Se conserva la escala original de 2016, sin aplicar ningún ajuste a la separación de las dos juntas.'}
    datos['exclusiones']={'inferior_izquierda':'La estructura del banco se antepone a la fábrica en u entre 3,83 y 4,22 m, incluido el máximo aparente de 3,976 m. La señal de 2025 queda sin verificar. No se representa como junta en el ensayo.',
        'derecha':'El extremo interior de la coronación está tapado. Se conserva la proyección absoluta y se registra su incertidumbre.'}
    for a,h in [(0,4.724),(6.602,9.938)]:
        u=np.linspace(a,h,500)
        z=np.linspace(78.85,79.70,118)
        xx,yy=np.meshgrid(u,z)
        q=np.c_[P+T*xx.ravel()[:,None]+N*.165,yy.ravel()]
        A,B,C=((q-p[:3])@r).T
        x=(480+p[7]+p[6]*A/B)*4000/960-1450
        y=(360+p[8]-p[6]*C/B)*4000/960-2300
        luma=map_coordinates(array,[y,x],order=1).reshape(xx.shape)
        for tag,lo,hi in [('coronacion',79.34,79.51),('inferior',79.04,79.24)]:
            campo=luma[(z>=lo)&(z<=hi)]
            fondo=gauss(campo,(0,5))
            score=((fondo-gauss(campo,(0,1)))/np.maximum(fondo,15)).mean(0)
            i=find_peaks(score,distance=18)[0]
            idx=i[np.argsort(-score[i])[:7]]
            juntas=((1.615,3.029)if a==0 else (8.035,))if tag=='coronacion'else (()if a==0 else(8.30,))
            for j in juntas:
                cerca=idx[np.argmin(np.abs(u[idx]-j))]
                ficha=dict(u_de_ensayo_m=j,franja=tag,u_2016_m=round(float(u[cerca]),5),
                    senal_relativa=round(float(score[cerca]),5),desvio_m=round(float(u[cerca]-j),5))
                if not a:
                    previo={1.615:1.560,3.029:2.965}[j]
                    ficha.update(u_inicial_m=previo,desvio_inicial_m=round(float(u[cerca]-previo),5),
                        u_desde_jamba_m=round(float(u[cerca]-sesgo),5),
                        desvio_desde_jamba_m=round(float(u[cerca]-sesgo-j),5))
                datos['piedra'].append(ficha)
    q,r=datos['piedra'][:2]
    datos['separacion_izquierda_m']={k:round(r[k]-q[k],6)for k in ('u_inicial_m','u_de_ensayo_m','u_2016_m')}
    datos['criterio_piedra']='Máximos oscuros de los perfiles verticales sobre proyecciones de 0,17 y 0,20 m de altura. Se registra el más próximo entre los siete máximos locales más intensos de cada lado, salvo ocultaciones. Una junta se acepta como indicio si la misma partición aparece en 2025. La separación exacta permanece abierta.'
    return datos
if __name__=='__main__':
    d=reserva(Path(sys.argv[1]))
    print(d['madera'],d['piedra'])
    if len(d['madera'])==3:(D/'Reserva.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
