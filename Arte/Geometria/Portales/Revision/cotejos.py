"""Genera dos comparadores locales sin incorporar copias de las fotos."""
from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent
G=D.parents[1]
R=G/'Castillo/Mirada'
C=G/'Portales/Corral'
def leer(p):return json.loads(p.read_text(encoding='utf8'))
def cifra(x,n=2):return f'{x:.{n}f}'.replace('.',',')
def pareja(modo,nombre,izq,der,formato,dato,comentario):
    return dict(modo=modo,etiqueta=nombre,izq=izq,der=der,w=formato[0],h=formato[1],dato=dato,comentario=comentario)
def grabar(local,titulo,introduccion,grupos,datos):
    t=(D/'pareja.tmpl').read_text(encoding='utf-8')
    for campo,s in [('TITULO',titulo),('INTRO',introduccion),('RUTA',datos),('PARES',json.dumps(grupos,ensure_ascii=False,separators=(',',':')))]:
        t=t.replace('__'+campo+'__',s)
    (local/'Comparar.html').write_text(t,encoding='utf-8')
def corral():
    pares=[]
    for k,t,h,c in [('C95','Puerta de madera','Diferencia máxima junto a la madera, de 88 a 4,6 cm',
        'La puerta es la misma en los dos cuadros. El cambio de rasante libera el pie. La numeración se añade después en el modelo de conjunto.'),
        ('Escorzo','Vista de la pendiente','La transición sin apoyo actual alcanza 57,71° en el exterior',
        'El corte lateral muestra la incertidumbre del quiebro entre los dos niveles. El perfil se interpola hacia la calle baja, a la derecha. La existencia de peldaños o de un bordillo requiere comprobación en el cruce.')]:
        pares.append(pareja(k,t,['Vistas/'+k+'_Base.png','Suelo anterior'],['Vistas/'+k+'_Franja.png','Pie de ensayo'],(960,600),h,c))
    pares.append(pareja('Reja','Cierre de hierro',['Vistas/Reja_Antes.png','Versión anterior'],['Vistas/Reja_Apoyo.png','Apoyo ajustado'],(640,560),
        'Holgura estimada tras el ajuste de 25 a 51 mm',
        'La rasante bajo la reja se conserva. Se comprueba la reja a 101 019 posiciones sobre la huella de su salida. El modelo sigue cerrado. Falta medir el pie y su posible umbral.'))
    grupos=[dict(nombre='Alfonso VI',pares=pares,credito='Exterior 0556 · Ensayos en Blender · DGC, IGN, ITACyL y PNOA LiDAR de 2018 y 2025. La observación del portal utiliza referencias de 2015 y 2024.')]
    grabar(C,'Dos portales de Alfonso VI','Deslice el corte para comparar ambas versiones. Bajo la puerta de madera cambia el suelo. En la reja cambia la altura de las piezas de cierre.',grupos,'Control.json')
def reloj():
    proj=leer(R/'Proyeccion.json')
    info=leer(R/'Corona/Contraste.json')
    est=leer(R/'Ojos.json')
    enlaces={
      '2016':'<a href="https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonzalez,_Sep%C3%BAlveda,_2016_02.jpg">Benjamín Núñez González · 02/07/2016</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Solo medidas de la vista original.',
      '2018':'<a href="https://commons.wikimedia.org/wiki/File:5810-Sepulveda_(Segovia).jpg">Jose Luis Cernadas Iglesias · 01/04/2018</a> · <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a>. Solo medidas de la vista original.',
      '2025':'<a href="https://commons.wikimedia.org/wiki/File:Castillo_de_Fern%C3%A1n_Gonz%C3%A1lez,_Sep%C3%BAlveda.jpg">Fotografía de Jl FilpoC · 18/02/2025</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Miniatura de Wikimedia Commons, sin retoque.'}
    gs=[]
    for ano in ('2025','2018','2016'):
        pares=[];o=est['ojos'][ano];compar=info['comparaciones'][ano]
        h=proj['mediciones'][ano]['lecturas']['elevar']['alto']
        change=cifra(o['delta_altura_m']*100,1)
        f=compar['foto'];e=compar['elevar']
        msg='Error mediano de las seis marcas a altura de foto, de '+cifra(f['error_G'][1])+' a '+cifra(f['error_variante'][1])+' px'
        ojos='X '+cifra(o['x'],3)+' m · Y '+cifra(o['y'],3)+' m · ojo a 1,65 m · cota '+cifra(900+o['z_ojo_m'],3)+' m'
        if ano=='2025':
            pares.append(pareja('foto','Foto y ensayo',['../../../Referencias/Fotografias/castillo.jpg','Foto de 2025'],
                ['Corona/Vistas/2025_elevar.png','Ensayo en Blender'],(960,h),msg,
                'La posición de la foto es una solución óptica aproximada. La mediana utiliza la cruz, el arco, las dos campanas y el perfil de piedra. El ojo está '+change+' cm más alto en Blender. La cámara conserva el recorte y el giro lateral de la foto. El centro del reloj sigue unos 20 px por debajo de su posición en la imagen.'))
        for m,t,formato,dato,texto in [
         ('detalle','Espadaña',(568,704),msg,
           'Vista ampliada con los pies en la misma posición. El antepecho deja a la vista la boca de la campana baja. El nido se ensaya como volumen estacional. Los herrajes y la cruz carecen de una medida directa.'),
         ('giro','Giro de cabeza',(960,540),ojos,
           'Campo vertical de 56° y centro óptico sin desplazar. Se dirige la mirada entre la puerta y la punta de la cruz. Esta vista permite reconocer el perfil desde la plaza.'),
         ('elevar','Recorte original',(960,h),
           'Error mediano a altura peatonal, de '+cifra(e['error_G'][1])+' a '+cifra(e['error_variante'][1])+' px',
           'Se eleva el ojo '+change+' cm respecto de la posición calculada para la foto de '+ano+'. Se conservan distancia focal, dirección y descentrado. '+('La lectura a esta altura empeora en 2016. La altura de la foto se estimó en solo 1,08 m.' if ano=='2016'else'La lectura es sensible al encuadre original.'))]:
            suf=ano+'_'+m+'.png'
            pares.append(pareja(m,t,['Vistas/'+suf,'Control G'],['Corona/Vistas/'+suf,'Variante E'],formato,dato,texto))
        gs.append(dict(nombre=ano,pares=pares,credito=enlaces[ano]+' Modelo provisional · PNOA LiDAR · DGC · IGN e ITACyL.'))
    grabar(R,'Una mirada al Reloj','Deslice el corte o pulse A y B. El año corresponde a la foto de referencia. Los dos ensayos de Blender utilizan el terreno de 2025.',gs,'Corona/Contraste.json')
if __name__=='__main__':corral();reloj()
