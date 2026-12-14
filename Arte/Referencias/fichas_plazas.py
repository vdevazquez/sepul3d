"""Ficha de campo sin datos personales. Los puntos indican zonas a comprobar, no estaciones para ocupar la calzada."""
from lectura_moviles import *
import csv
if __name__=='__main__':
    filas=[]
    def zona(cod,titulo,pt,ano,falta,prueba):
        x,y=pt[:2]
        filas.append([cod,titulo,round(x,3),round(y,3),round(437250+x,3),round(4572050+y,3),ano,falta,prueba]+['']*10)
    r=leer(raiz/'Lectura_moviles.json')
    for b in r['bancos']:
        zona(b['id'],'Banco de piedra',b['asiento_xyz_m'],'2012 y vuelo 2025','Permanencia, posición de los pies y medidas',
            'Fila completa desde ambos extremos. Alzado y perfil en la misma visita. Referencia métrica independiente.')
    for b in r['trigo']['muebles']:
        zona(b['id'],'Banco bajo la reja' if b['id']=='T1'else 'Papelera de la esquina',b['centro_xy_m'],'2015 y 2016',
            'Permanencia, anclaje y distancia perpendicular a la fachada','Dos oblicuas desde la plaza. No retratar usuarios.')
    for f in [
     ('T6','Umbral de la Cárcel',(30.905,-30.58),'2015, 2016 y vacío 2025','Contar huellas y medir alturas, ancho y saliente','Vista perpendicular y dos laterales. Levantar perfil en tres secciones.'),
     ('T8','Pretil y paso lateral',(42.10,-36.10),'2015 y vuelo 2025','Remates, pasos y desnivel exacto','Ambos extremos y sección normal al pretil desde una zona peatonal segura.'),
     ('P1','Señal y papelera en esquina',(55.92,-26.18),'2015, 2016 y 2018','Tipo de soporte de la señal y vigencia de la papelera','Conjunto de la esquina y arranque del soporte, sin comercio legible.'),
     ('P2','Señal sobre muro meridional',(67.08,-35.89),'2015','Permanencia, altura y clase de placa','Alzado y oblicua sin vehículos identificables.'),
     ('P3','Mobiliario central',(67.25,-23.92),'2016','Bolardos, bancos y anclaje','Vista hacia el reloj y contravista en días con y sin actividad temporal.'),
     ('P4','Postes ante terraza',(63.83,-17.61),'2018','Distinguir anclaje fijo de cerramiento móvil','Oblicuas de la alineación con y sin terraza.'),
     ('P5','Jardineras del Trigo',(23.46,-39.54),'2016','Contar unidades y distancia libre al eje de paso','Verificar por separado plaza ordinaria y día de mercado.'),
     ('P6', 'España 18, bajo hacia el 19', (80.74, -47.553), 'Anuncio del 17/06/2026', 'Confirmar lado, anchura, dintel, remate lateral y altura de la jamba derecha', 'Alzado con ambos extremos del frente y dos oblicuas desde el soportal. Medir distancias a los apoyos y a la medianera. Evitar reflejos de personas, carteles y datos de contacto.'),
     ('P7', 'España 18, suelo del soportal', (80.95, -46.84), 'Vuelo 2025 y anuncio de 2026', 'Medir el desnivel del umbral, las juntas y las pendientes hasta los pilares', 'Registrar tres perfiles desde cada jamba y el centro del frente hasta la plaza. Tomar vistas del pavimento y del apoyo de cada pilar con escala independiente.'),
     ('S1','Cruce de firme claro',(47.52,-23.68),'2015, 2021 y vuelo 2025','Tipo de junta y transición hacia el castillo. Comprobar pendiente lateral','Dos oblicuas desde acera y nivelación profesional sin invadir la calzada.'),
     ('S2','Límite claro y oscuro',(69.89,-31.51),'2012, 2016 y vuelo 2025','Anchura de la franja, orientación y tamaño del módulo','Medir tres juntas sucesivas y dos secciones limpias de sombras.'),
     ('S3','Calzada del Trigo',(27.40,-40.11),'2016 y OSM desde 2021','Comprobar material y ancho entre bandas claras','Dos oblicuas desde acera sin interrumpir tráfico ni tránsito.'),
     ('S4','Farol de la fachada clara',(52.75,-8.84),'2015, 2016, 2018 y 2025','Vuelo, brazo, altura y eje de anclaje','Dos calles visuales con referencias fijas en fachada, sin ocupación de calzada.')]:
        zona(*f)
    for k in leer(raiz/'Control_moviles.json')['nodos_osm']:
        if 'viewpoint' in k['tipo'].values():continue
        clave=next(iter(k['tipo'].values()))
        nombre={'telephone':'Teléfono','recycling':'Reciclaje','information':'Información','bus_stop':'Parada','drinking_water':'Agua potable'}[clave]
        zona('O'+str(k['id']),nombre,k['xy'],'OSM '+k['fecha'],'Confirmar si existe objeto físico y ajustar centro real',
          'Registrar soporte, anclaje y distancias a dos puntos fijos desde una zona de paso autorizada.')
    with (raiz/'Tomas_plazas.csv').open('w',encoding='utf-8-sig',newline='')as f:
        c=csv.writer(f,delimiter=';')
        c.writerow('id zona x_local_m y_local_m E_aprox_25830 N_aprox_25830 referencia duda toma_sugerida fecha_hora_con_zona derechos_y_autorizacion identificador_del_archivo presencia superficie dimensiones_m punto_medido_25830 precision_estimada_m revision_privacidad observaciones'.split())
        c.writerows(filas)
    print(len(filas))
