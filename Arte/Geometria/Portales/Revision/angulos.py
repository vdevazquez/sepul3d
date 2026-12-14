"""Posiciones en el eje 35913295 de OSM y al este de El Salvador, ojos a 1,65 m."""
from math import tan,radians
def agregar(inspect):
    inspect('C90 · Dos frentes en Los Fueros',-80.35,-63.127187,-80.18,-56.78,78.05,9.8)
    inspect('C91 · Alzado occidental del Conde',-55.25,-55.997076,-50.05,-50.48,82.76,11.80)
    inspect('C92 · Retorno hacia la Bajada',-25.38,-43.873278,-31.7,-43.04,83.48,11.30)
    inspect('C93 · Acceso oriental de El Salvador',-68.8,41.3,-76.19,43.85,112.08,11.25/tan(radians(28)))

def agregar_h06(inspect):
    """Cotas obtenidas en el montaje de rasante, ejes locales en metros."""
    inspect('C94 · Testero de Fernán González 12',-21.251206,72.256041,-28.375,77.752,90.63,18.75)
    inspect('C95 · Umbral hacia el Vado',9.57,76.26,10.84,80.8,76.66,23.5)
    inspect('C96 · Portada de poniente de El Salvador',-102.82347,56.08165,-96.524,54.948,113.20,30.375)
    inspect('C97 · Pretil desde la calle baja',-20.60,71.35,-26.18,71.62,87.74,17)
    inspect('C98 · Encuentro desde la calle alta',-30.758431,74.075238,-24.929531,69.441360,87.67,22.5)
