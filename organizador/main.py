import argparse
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from organizador.organizer import organizar_archivos
else:
    from .organizer import organizar_archivos


def construir_parser():
    parser = argparse.ArgumentParser(
        description="Organiza archivos de un directorio en carpetas según su extensión."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Directorio a organizar (por defecto: directorio actual).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Muestra lo que se haría sin mover archivos ni crear carpetas.",
    )
    parser.add_argument(
        "--on-conflict",
        choices=["rename", "skip", "error"],
        default="rename",
        help="Qué hacer si el destino ya existe: rename, skip o error.",
    )
    return parser


def mostrar_resultados(resultados, *, dry_run=False):
    if not resultados:
        print("No se encontraron archivos para organizar.")
        return 0

    contadores = {"movido": 0, "renombrado": 0, "omitido": 0, "simulado": 0, "error": 0}

    for item in resultados:
        accion = item["accion"]
        contadores[accion] = contadores.get(accion, 0) + 1
        destino = Path(item["destino"]).name
        detalle = f" ({item['detalle']})" if item["detalle"] else ""
        print(f"[{accion.upper()}] {item['archivo']} -> {destino}{detalle}")

    print()
    if dry_run:
        print("Modo simulación: no se realizaron cambios.")

    resumen = ", ".join(f"{k}={v}" for k, v in contadores.items() if v)
    print(f"Resumen: {resumen}")
    return 1 if contadores.get("error") else 0


def main(argv=None):
    parser = construir_parser()
    args = parser.parse_args(argv)

    try:
        resultados = organizar_archivos(
            args.path,
            dry_run=args.dry_run,
            on_conflict=args.on_conflict,
        )
    except (FileNotFoundError, NotADirectoryError, ValueError) as exc:
        print(f"Error: {exc}")
        return 1

    return mostrar_resultados(resultados, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
