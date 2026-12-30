from pathlib import Path

import pytest

from organizador.organizer import (
    obtener_archivos,
    obtener_ruta_destino,
    organizar_archivos,
    resolver_colision,
)


def test_obtener_archivos_lista_solo_archivos(tmp_path):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "b.pdf").write_text("b", encoding="utf-8")
    (tmp_path / "carpeta").mkdir()

    archivos = obtener_archivos(tmp_path)
    nombres = sorted(p.name for p in archivos)

    assert nombres == ["a.txt", "b.pdf"]


def test_obtener_archivos_ruta_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError):
        obtener_archivos(tmp_path / "no_existe")


def test_obtener_ruta_destino_usa_extension(tmp_path):
    destino = obtener_ruta_destino(tmp_path / "foto.JPG", tmp_path)
    assert destino == tmp_path / "jpg" / "foto.JPG"


def test_obtener_ruta_destino_sin_extension(tmp_path):
    destino = obtener_ruta_destino(tmp_path / "README", tmp_path)
    assert destino == tmp_path / "sin_extension" / "README"


def test_resolver_colision_devuelve_nombre_libre(tmp_path):
    destino = tmp_path / "nota.txt"
    destino.write_text("x", encoding="utf-8")

    resuelto = resolver_colision(destino)

    assert resuelto == tmp_path / "nota (1).txt"


def test_resolver_colision_incrementa_contador(tmp_path):
    (tmp_path / "nota.txt").write_text("x", encoding="utf-8")
    (tmp_path / "nota (1).txt").write_text("x", encoding="utf-8")

    resuelto = resolver_colision(tmp_path / "nota.txt")

    assert resuelto == tmp_path / "nota (2).txt"


def test_organizar_archivos_mueve_por_extension(tmp_path):
    (tmp_path / "foto.jpg").write_text("img", encoding="utf-8")
    (tmp_path / "nota.TXT").write_text("txt", encoding="utf-8")

    resultados = organizar_archivos(tmp_path)

    assert (tmp_path / "jpg" / "foto.jpg").exists()
    assert (tmp_path / "txt" / "nota.TXT").exists()
    assert {r["accion"] for r in resultados} == {"movido"}


def test_organizar_archivos_archivo_sin_extension(tmp_path):
    (tmp_path / "README").write_text("x", encoding="utf-8")

    resultados = organizar_archivos(tmp_path)

    assert (tmp_path / "sin_extension" / "README").exists()
    assert resultados[0]["accion"] == "movido"


def test_organizar_archivos_conflicto_rename(tmp_path):
    (tmp_path / "nota.txt").write_text("nuevo", encoding="utf-8")
    carpeta = tmp_path / "txt"
    carpeta.mkdir()
    (carpeta / "nota.txt").write_text("viejo", encoding="utf-8")

    resultados = organizar_archivos(tmp_path)

    assert (carpeta / "nota.txt").read_text(encoding="utf-8") == "viejo"
    assert (carpeta / "nota (1).txt").read_text(encoding="utf-8") == "nuevo"
    assert resultados[0]["accion"] == "renombrado"


def test_organizar_archivos_conflicto_skip(tmp_path):
    origen = tmp_path / "nota.txt"
    origen.write_text("nuevo", encoding="utf-8")
    carpeta = tmp_path / "txt"
    carpeta.mkdir()
    (carpeta / "nota.txt").write_text("viejo", encoding="utf-8")

    resultados = organizar_archivos(tmp_path, on_conflict="skip")

    assert origen.exists()
    assert origen.read_text(encoding="utf-8") == "nuevo"
    assert (carpeta / "nota.txt").read_text(encoding="utf-8") == "viejo"
    assert resultados[0]["accion"] == "omitido"


def test_organizar_archivos_dry_run_no_modifica(tmp_path):
    archivo = tmp_path / "foto.png"
    archivo.write_text("img", encoding="utf-8")

    resultados = organizar_archivos(tmp_path, dry_run=True)

    assert archivo.exists()
    assert not (tmp_path / "png").exists()
    assert resultados[0]["accion"] == "simulado"
    assert resultados[0]["destino"] == str(tmp_path / "png" / "foto.png")


def test_organizar_archivos_omite_si_ya_esta_en_destino(tmp_path):
    carpeta = tmp_path / "txt"
    carpeta.mkdir()
    archivo = carpeta / "nota.txt"
    archivo.write_text("x", encoding="utf-8")

    resultados = organizar_archivos(carpeta)

    assert archivo.exists()
    assert resultados[0]["accion"] == "omitido"


def test_organizar_archivos_dry_run_con_conflicto_no_crea_carpetas(tmp_path):
    (tmp_path / "nota.txt").write_text("nuevo", encoding="utf-8")
    carpeta = tmp_path / "txt"
    carpeta.mkdir()
    (carpeta / "nota.txt").write_text("viejo", encoding="utf-8")

    resultados = organizar_archivos(tmp_path, dry_run=True)

    assert (tmp_path / "nota.txt").exists()
    assert not (carpeta / "nota (1).txt").exists()
    assert resultados[0]["accion"] == "simulado"
    assert "colisión" in resultados[0]["detalle"]
