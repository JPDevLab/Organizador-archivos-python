# Python File Organizer / Organizador de Archivos en Python

*Read this document in English or Spanish below.*

---

## English

CLI tool written in Python to organize files in a directory by extension.

### Current features

- Scans a directory and groups files into folders based on their extension.
- Supports files without extension (`sin_extension`).
- `--dry-run` mode to preview changes without moving files.
- Conflict handling when a destination file already exists: `rename` (default), `skip`, or `error`.
- Avoids overwriting files by generating a safe name (`name (1).ext`, etc.) when using `rename`.
- Skips files that are already in their category folder.

### Requirements

- Python 3.x
- No external runtime dependencies (standard library only)

### Usage

From the project root:

```bash
# Preview changes
python -m organizador.main "C:\path\to\folder" --dry-run

# Organize files
python -m organizador.main "C:\path\to\folder"

# Conflict policy
python -m organizador.main "C:\path\to\folder" --on-conflict rename
python -m organizador.main "C:\path\to\folder" --on-conflict skip
python -m organizador.main "C:\path\to\folder" --on-conflict error
```

If no path is provided, the current directory is used.

#### Windows global command

The repository includes `organizar.bat`:

```bat
@echo off
python "%~dp0organizador\main.py" %*
```

To use `organizar` from any folder, add the project folder to your Windows `Path` environment variable and restart the terminal.

```bash
organizar --dry-run
organizar "C:\path\to\folder"
```

### Project structure

```text
organizador/
  __init__.py
  classifier.py   # Extension detection
  organizer.py    # File discovery, destination resolution, move logic
  main.py         # CLI
tests/
  test_organizer.py
```

### Tests

```bash
python -m pytest -q
```

### Roadmap

- Configurable categories/rules
- Logging and operation history
- Undo support
- Packaging/install via `pip`

---

## Español

Herramienta CLI escrita en Python para organizar archivos de un directorio por extensión.

### Funcionalidades actuales

- Escanea un directorio y agrupa archivos en carpetas según su extensión.
- Soporta archivos sin extensión (`sin_extension`).
- Modo `--dry-run` para previsualizar cambios sin mover archivos.
- Manejo de conflictos cuando el archivo destino ya existe: `rename` (por defecto), `skip` o `error`.
- Evita sobrescribir archivos generando un nombre seguro (`nombre (1).ext`, etc.) al usar `rename`.
- Omite archivos que ya están en su carpeta de categoría.

### Requisitos

- Python 3.x
- Sin dependencias externas en tiempo de ejecución (solo biblioteca estándar)

### Uso

Desde la raíz del proyecto:

```bash
# Previsualizar cambios
python -m organizador.main "C:\ruta\a\la\carpeta" --dry-run

# Organizar archivos
python -m organizador.main "C:\ruta\a\la\carpeta"

# Política de conflictos
python -m organizador.main "C:\ruta\a\la\carpeta" --on-conflict rename
python -m organizador.main "C:\ruta\a\la\carpeta" --on-conflict skip
python -m organizador.main "C:\ruta\a\la\carpeta" --on-conflict error
```

Si no se indica una ruta, se usa el directorio actual.

#### Comando global en Windows

El repositorio incluye `organizar.bat`:

```bat
@echo off
python "%~dp0organizador\main.py" %*
```

Para usar `organizar` desde cualquier carpeta, agrega la carpeta del proyecto a la variable de entorno `Path` de Windows y reinicia la terminal.

```bash
organizar --dry-run
organizar "C:\ruta\a\la\carpeta"
```

### Estructura del proyecto

```text
organizador/
  __init__.py
  classifier.py   # Detección de extensión
  organizer.py    # Búsqueda de archivos, cálculo de destino y movimiento
  main.py         # CLI
tests/
  test_organizer.py
```

### Pruebas

```bash
python -m pytest -q
```

### Próximos pasos

- Categorías/reglas configurables
- Registro (logging) e historial de operaciones
- Soporte para deshacer
- Empaquetado/instalación con `pip`

---

**Author / Autor:** JPDevLab
