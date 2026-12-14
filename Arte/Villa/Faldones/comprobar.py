"""Evalúa la capa binaria y compara las mismas muestras de 06 y 07.
No se excluyen discontinuidades, puntos altos ni errores de clasificación.
"""
from valorar import *
from contacto import decodificar
import base64,zstandard
def control(origen,destino):
    inv=leer(destino/'Inventario.json')
    capa=leer(destino/'Capa.json')['Cubiertas']
    nuevas=decodificar.techos(zstandard.ZstdDecompressor().decompress(base64.b64decode(capa)))
    antes=decodificar.techos(decodificar.extraer()['Cubiertas'])
    general={'2018':[],'2025':[],'apoyo':[]}
    registros=[]
    with np.load(origen/'Nuevas.npz')as nube,np.load(origen/'Anteriores.npz')as historia,np.load(origen/'Auxiliares.npz')as aux:
        for obj in inv:
            i=obj['id'];k=str(i);g=obj['grupo']
            v,t,l,z,c=nuevas[i]
            n=obj['triangulos']
            tejado=caras((v,t[:n],l,z,None))
            if n<len(t):tejado=np.concatenate((tejado,v[t[n:]]))
            anotacion=dict(id=i,grupo=g)
            ensayos={'2018':historia[k][:,:3],'2025':nube[k][separacion(i,nube[k])[2],:3]}
            if g=='E':ensayos['apoyo']=aux[k][separacion(i+4093,aux[k])[2],:3]
            for epoca,p in ensayos.items():
                if not len(p):continue
                actual=distancia3d(tejado,p)
                vertical=abs(evaluar_malla(v,t[:n],p))
                assert max(actual-vertical)<.0002
                if i in antes:
                    a,b=antes[i][:2]
                    previa=abs(evaluar_malla(a,b,p))
                else:previa=abs(alturas[i][1]-p[:,2])
                anotacion[epoca]=dict(anterior=stats(previa),vertical=stats(vertical),espacial=stats(actual),
                        n_mas_1m=int(sum(actual>1)),peor_enu=p[int(actual.argmax())].round(4).tolist())
                general[epoca].extend([[i,*p,ant,ver,esp] for p,ant,ver,esp in zip(p,previa,vertical,actual)])
            registros.append(anotacion)
    salida={'unidades':'metros locales. Distancia absoluta vertical sobre el tejado, distancia espacial a la envolvente incluida la pared exterior.',
      'lectura':'2025 es la reserva del 15 % de retornos de edificio. No es una muestra ciega de toda la selección. Los grupos E y F usan información de la segunda cobertura para decidir la admisión. Los puntos auxiliares se muestran por separado.',
      'columnas_extremos':'parte, este, norte, altura, distancia vertical 06, distancia vertical 07, distancia espacial 07'}
    for epoca,r in general.items():
        total={}
        for clave,k in [('Todas','BDEF'),('Revisadas','B'),('Altas','DEF'),('Solo_ajuste_2025','D'),('Con_apoyo','E'),('Con_anexos','F')]:
            ids={obj['id']for obj in inv if obj['grupo']in k}
            q=[x for x in r if x[0]in ids]
            if not q:continue
            summary=compendio(q)
            summary['vertical_06']=summary.pop('primitiva')
            total[clave]=summary
        salida[epoca]=total
        print(epoca,total['Todas']['espacial'],total['Todas']['mayores_1m'])
    escribir(destino/'Cotejo.json',salida)
    escribir(destino/'Detalle.json',registros)
if __name__=='__main__':control(*map(Path,sys.argv[1:3]))
