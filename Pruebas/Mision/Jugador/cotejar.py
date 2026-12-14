"""Revisa las evidencias F e I conservadas. No necesita navegador ni el HTML anterior."""
from pathlib import Path
from itertools import permutations
import hashlib
import json

D = Path(__file__).resolve().parent


def leer(nombre):
    return json.loads((D / nombre).read_text(encoding="utf-8"))


def verificar(nombre, huella):
    assert hashlib.sha256((D / nombre).read_bytes()).hexdigest() == huella, nombre


def cotejar():
    f = leer("F/Resultados.json")
    i = leer("Resultados.json")
    assert f["sha256_juego"] != i["sha256_juego"]
    for k in ("guiones", "acciones", "acciones_distintas", "teclas", "privada", "publica",
              "permutaciones", "esperas", "tramos", "menu_porte", "menu_cerrado",
              "duracion_porte", "rumor"):
        assert f[k] == i[k], k
    for script in ("jugador.py", "recorrer.js"):
        verificar(script, i["guiones"][script])
    assert len(i["acciones"]) == 271
    assert len({x["accion"] for x in i["acciones"]}) == len(i["acciones_distintas"]) == 38
    assert {tuple(x["orden"]) for x in i["permutaciones"]} == set(
        permutations(("Ocho", "Seis", "MarcaCorral", "Testigo")))
    assert len({tuple(x["ovejas"]) for x in i["permutaciones"]}) == 6
    assert len(i["legado"]) == 9
    for vieja, nueva in zip(f["legado"], i["legado"], strict=True):
        assert vieja["plano"] is None and nueva["plano"] == 2
        assert {**vieja, "plano": 2} == nueva and nueva["relato_igual"]
        verificar("Legado/" + nueva["archivo"], nueva["sha256"])
    print("Coinciden 271 elecciones, 38 acciones, 24 órdenes y los menús de 9 partidas.")
    a, b = f["porte_tardio"], i["porte_tardio"]
    for paso in ("llegada", "cierre"):
        assert a[paso] == b[paso], paso
    assert {k for k in b["alba"] if a["alba"][k] != b["alba"][k]} == {"pan", "cola", "horario"}
    for informe, pan, fila, horario in [(f, 3, 7, "08:30–11:00"), (i, 8, 4, "07:30–14:00")]:
        alba = informe["porte_tardio"]["alba"]
        assert alba["dia"] == 3 and alba["minuto"] == 540
        assert (alba["pan"], alba["cola"], alba["horario"]) == (pan, fila, horario)
        assert informe["modelos_alba"] == {"hogazas": pan, "cola": fila}
        assert alba == informe["guardado"]["estado"]
        assert informe["guardado"]["invalida_rechazada_sin_mutacion"]
        assert not informe["errores"]
        assert len(informe["arranque_normal"]) == 2
        for arranque in informe["arranque_normal"]:
            assert f"{horario} · {pan} hogazas · {fila} en la fila" in arranque["puesto"]
            assert "Debo a Sol un viaje." in arranque["cuaderno"]
            assert arranque["coincide_relato_salvo_reloj"]
    verificar("Alba_reparada.json", i["guardado"]["exportado"])
    s = leer("Alba_reparada.json")["s"]
    assert s["diaDevolucionTardia"] == 2
    for k in ("dia", "minuto", "sacos", "resolucion", "adelanto", "deuda", "trabajo", "ramal"):
        assert s[k] == b["alba"][k], k
    assert [(h["id"], h["accion"]) for h in s["historial"]] == [
        (h["id"], h["accion"]) for h in i["acciones"] if h["caso"] == "Porte tardío"]
    tramos = [t for t in i["tramos"] if t["caso"] == "Porte tardío"]
    print(f"Marcha de {sum(x['distancia_m'] for x in tramos):.2f} m en "
          f"{sum(x['pasos'] for x in tramos) / 60:.2f} s de simulación.")
    print("Al día siguiente cambian el pan, la fila y el horario. La copia exportada coincide.")


if __name__ == "__main__":
    cotejar()
