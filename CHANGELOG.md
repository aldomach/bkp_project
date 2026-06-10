# Changelog

Todos los cambios relevantes de `backup_project.py` se documentan aquí.
Formato basado en [Keep a Changelog](https://keepachangelog.com/es/1.0.0/).

---

## [0.0.7] - 2026-06-10

### Agregado
- Flag `-w` / `--wrap-dir`: el ZIP incluye la carpeta raíz del proyecto
  (`proyecto/archivo.txt` en lugar de `archivo.txt` directamente).

---

## [0.0.6] - 2026-06-10

### Cambiado
- La exclusión de backups anteriores (`nombre_YYYYMMDD_HHMMSS.zip`) ahora aplica
  en **cualquier modo de destino**, no solo con `--same-dir`.

---

## [0.0.5] - 2026-06-10

### Agregado
- Flag `-B` / `--include-backups`: permite incluir backups anteriores generados
  por este script en el nuevo ZIP.
- Detección automática de ZIPs propios mediante patrón `nombre_YYYYMMDD_HHMMSS.zip`.

---

## [0.0.4] - 2026-06-10

### Corregido
- El archivo ZIP de destino ya no se incluye dentro de sí mismo cuando el backup
  se genera en la misma carpeta del proyecto.

---

## [0.0.3] - 2026-06-10

### Agregado
- Flag `-f` / `--flat`: guarda el ZIP directamente en el directorio padre,
  sin crear la subcarpeta `_bkp`.
- Validación de exclusividad entre `--output`, `--same-dir` y `--flat`.

---

## [0.0.2] - 2026-06-10

### Agregado
- Interfaz de línea de comandos completa con `argparse`.
- Flag `-o` / `--output`: directorio de destino personalizado.
- Flag `-s` / `--same-dir`: guardar el ZIP dentro del propio proyecto.
- Flag `-n` / `--name`: nombre personalizado para el archivo ZIP.
- Flag `-x` / `--exclude`: patrones adicionales a ignorar.
- Flag `--no-gitignore`: deshabilitar la lectura del `.gitignore`.
- Flag `-v` / `--verbose`: listar cada archivo procesado o ignorado.
- `__init__` recibe todos los parámetros; resuelve el directorio de salida internamente.

### Cambiado
- `source_dir` ahora se resuelve con `.resolve()` para evitar ambigüedades con rutas relativas.

---

## [0.0.1] - 2026-06-10

### Agregado
- Versión inicial.
- Backup ZIP de un proyecto Python respetando `.gitignore`.
- Exclusión de patrones comunes: `__pycache__`, `venv`, `.git`, `node_modules`, etc.
- Destino por defecto: carpeta `nombre_proyecto_bkp` al mismo nivel del proyecto.
- Nombre del ZIP con timestamp: `nombre_YYYYMMDD_HHMMSS.zip`.
