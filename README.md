# backup_project.py

Crea un backup ZIP de un proyecto Python, respetando `.gitignore` y patrones
de archivos temporales comunes (`__pycache__`, `venv`, `.git`, etc.).

Por defecto el ZIP contiene **solo el contenido** del proyecto (sin carpeta raíz)
y excluye backups anteriores generados por este mismo script.

---

## Instalación

No requiere instalación. Solo necesitás Python 3.8+.

```bash
python backup_project.py [DIRECTORIO] [opciones]
```

---

## Uso rápido

```bash
python backup_project.py                        # backup del dir actual → ../proyecto_bkp/
python backup_project.py -s                     # backup en la misma carpeta
python backup_project.py -f                     # backup en el directorio padre, sin subcarpeta
python backup_project.py -o /ruta/destino       # backup en directorio específico
python backup_project.py -n entrega_cliente     # nombre personalizado
python backup_project.py -x "*.csv" "*.db"      # excluir patrones adicionales
python backup_project.py -w                     # ZIP incluye carpeta raíz
python backup_project.py -v                     # modo verbose
```

Para la referencia completa de opciones: `python backup_project.py --help`

---

## Opciones

| Opción                    | Descripción                                                               |
|---------------------------|---------------------------------------------------------------------------|
| `DIRECTORIO`              | Proyecto a respaldar (por defecto: directorio actual)                     |
| `-o`, `--output DIR`      | Carpeta de destino para el backup                                         |
| `-s`, `--same-dir`        | Guardar el ZIP dentro del mismo directorio del proyecto                   |
| `-f`, `--flat`            | Guardar el ZIP en el directorio padre, sin crear subcarpeta               |
| `-n`, `--name NOMBRE`     | Nombre del archivo ZIP (se agrega `.zip` si falta)                        |
| `-x`, `--exclude PATRÓN…` | Patrones adicionales a ignorar (ej: `"*.csv"` `"*.db"`)                   |
| `--no-gitignore`          | No aplicar el `.gitignore` del proyecto                                   |
| `-w`, `--wrap-dir`        | Incluir la carpeta raíz dentro del ZIP (`proyecto/archivo.txt`)           |
| `-B`, `--include-backups` | Incluir backups anteriores (`nombre_YYYYMMDD_HHMMSS.zip`) en el nuevo ZIP |
| `-v`, `--verbose`         | Listar cada archivo incluido o ignorado                                   |

> `-o`, `-s` y `-f` son mutuamente excluyentes.

---

## Destino del backup

| Modo         | Ruta resultante                                          |
|--------------|----------------------------------------------------------|
| Por defecto  | `../nombre_proyecto_bkp/nombre_proyecto_YYYYMMDD_HHMMSS.zip` |
| `-s`         | `./nombre_proyecto_YYYYMMDD_HHMMSS.zip`                  |
| `-f`         | `../nombre_proyecto_YYYYMMDD_HHMMSS.zip`                 |
| `-o DIR`     | `DIR/nombre_proyecto_YYYYMMDD_HHMMSS.zip`                |

---

## Estructura del ZIP

Sin `-w` el ZIP contiene el contenido directamente:
```
archivo.txt
src/main.py
```

Con `-w` envuelve todo dentro de la carpeta raíz:
```
mi_proyecto/archivo.txt
mi_proyecto/src/main.py
```

---

## Patrones ignorados por defecto

`__pycache__`, `*.pyc`, `venv`, `.venv`, `.env`, `.git`, `.idea`, `.vscode`,
`*.egg-info`, `dist`, `build`, `.pytest_cache`, `*.log`, `node_modules`, entre otros.

Los ZIPs con formato `nombre_YYYYMMDD_HHMMSS.zip` también se ignoran siempre,
salvo que se use `-B`.
