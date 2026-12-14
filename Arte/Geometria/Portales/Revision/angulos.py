"""Posiciones en el eje 35913295 de OSM y al este de El Salvador, ojos a 1,65 m."""
from math import tan,radians
def agregar(inspect):
    inspect('C90 · Dos frentes en Los Fueros',-80.35,-63.127187,-80.18,-56.78,78.05,9.8)
    inspect('C91 · Alzado occidental del Conde',-55.25,-55.997076,-50.05,-50.48,82.76,11.80)
    inspect('C92 · Retorno hacia la Bajada',-25.38,-43.873278,-31.7,-43.04,83.48,11.30)
    inspect('C93 · Acceso oriental de El Salvador',-68.8,41.3,-76.19,43.85,112.08,11.25/tan(radians(28)))
