from pathlib import Path
import shutil

from .classifier import obtener_extension


def obtener_archivos(ruta):
    directorio = Path(ruta)

    if not directorio.exists():
        raise FileNotFoundError(f"La ruta no existe: {ruta}")

    if not directorio.is_dir():
        raise NotADirectoryError(f"La ruta no es un directorio: {ruta}")

    archivos = []
    for elemento in directorio.iterdir():
        if elemento.is_file():
            archivos.append(elemento)
    return archivos


def obtener_ruta_destino(archivo, directorio):
    archivo = Path(archivo)
    directorio = Path(directorio)
    extension = obtener_extension(archivo.name)
    categoria = extension if extension else "sin_extension"
    return directorio / categoria / archivo.name


def resolver_colision(destino, reservados=None):
    destino = Path(destino)
    reservados = reservados or set()

    def esta_ocupado(ruta):
        return ruta.exists() or ruta.resolve() in reservados

    if not esta_ocupado(destino):
        return destino

    contador = 1
    while True:
        candidato = destino.with_name(f"{destino.stem} ({contador}){destino.suffix}")
        if not esta_ocupado(candidato):
            return candidato
        contador += 1


def organizar_archivos(ruta, *, dry_run=False, on_conflict="rename"):
    if on_conflict not in {"rename", "skip", "error"}:
        raise ValueError(
            f"on_conflict inválido: {on_conflict!r}. "
            "Usa 'rename', 'skip' o 'error'."
        )

    directorio = Path(ruta)
    archivos = obtener_archivos(directorio)
    resultados = []
    destinos_reservados = set()

    for archivo in archivos:
        destino = obtener_ruta_destino(archivo, directorio)
        categoria = destino.parent.name
        registro = {
            "archivo": archivo.name,
            "origen": str(archivo),
            "destino": str(destino),
            "accion": None,
            "detalle": "",
        }

        try:
            origen_resuelto = archivo.resolve()
            destino_normalizado = destino.resolve()
            en_carpeta_categoria = archivo.parent.resolve() == (
                directorio / categoria
            ).resolve()
            categoria_es_directorio = (
                archivo.parent.resolve() == directorio.resolve()
                and directorio.name.lower() == categoria.lower()
            )

            if origen_resuelto == destino_normalizado or en_carpeta_categoria or categoria_es_directorio:
                registro["accion"] = "omitido"
                registro["detalle"] = "el archivo ya está en su carpeta de categoría"
                resultados.append(registro)
                continue

            destino_final = destino
            renombrado = False
            hay_conflicto = destino.exists() or destino_normalizado in destinos_reservados

            if hay_conflicto:
                if on_conflict == "skip":
                    registro["accion"] = "omitido"
                    registro["detalle"] = "el destino ya existe"
                    resultados.append(registro)
                    continue
                if on_conflict == "error":
                    registro["accion"] = "error"
                    registro["detalle"] = "el destino ya existe"
                    resultados.append(registro)
                    continue

                destino_final = resolver_colision(destino, destinos_reservados)
                renombrado = True
                registro["destino"] = str(destino_final)
                destino_normalizado = destino_final.resolve()

            if dry_run:
                registro["accion"] = "simulado"
                registro["detalle"] = (
                    "se renombraría para evitar colisión" if renombrado else "se movería"
                )
                destinos_reservados.add(destino_normalizado)
                resultados.append(registro)
                continue

            destino_final.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(archivo), str(destino_final))

            registro["accion"] = "renombrado" if renombrado else "movido"
            if renombrado:
                registro["detalle"] = "se renombró para evitar colisión"
            destinos_reservados.add(destino_normalizado)

        except (PermissionError, OSError, shutil.Error) as exc:
            registro["accion"] = "error"
            registro["detalle"] = str(exc)

        resultados.append(registro)

    return resultados
