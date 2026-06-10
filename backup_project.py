#!/usr/bin/env python3
"""
Script para crear backups de proyectos Python
Ignora archivos según .gitignore y patrones comunes
"""

import os
import sys
import zipfile
import argparse
from datetime import datetime
from pathlib import Path
import fnmatch


class ProjectBackup:
    # Patrones a ignorar siempre (además del .gitignore)
    DEFAULT_IGNORE_PATTERNS = [
        '__pycache__',
        '*.pyc',
        '*.pyo',
        '*.pyd',
        '.Python',
        'venv',
        'env',
        '.venv',
        '.env',
        'ENV',
        'env.bak',
        'venv.bak',
        '.git',
        '.gitignore',
        '.idea',
        '.vscode',
        '*.swp',
        '*.swo',
        '*~',
        '.DS_Store',
        'Thumbs.db',
        '*.egg-info',
        'dist',
        'build',
        '.pytest_cache',
        '.coverage',
        'htmlcov',
        '.mypy_cache',
        '.ruff_cache',
        '*.log',
        'node_modules',
    ]

    def __init__(self, source_dir=None, output_dir=None, same_dir=False, flat=False,
                 name=None, extra_ignore=None, no_gitignore=False, verbose=False, include_backups=False, wrap_dir=False):
        self.source_dir = Path(source_dir).resolve() if source_dir else Path.cwd().resolve()
        self.same_dir = same_dir
        self.include_backups = include_backups
        self.wrap_dir = wrap_dir
        self.custom_name = name
        self.no_gitignore = no_gitignore
        self.verbose = verbose
        self.ignore_patterns = self.DEFAULT_IGNORE_PATTERNS.copy()
        if extra_ignore:
            self.ignore_patterns.extend(extra_ignore)
        self.gitignore_patterns = []
        if not no_gitignore:
            self._load_gitignore()

        # Resolver directorio de salida
        if output_dir:
            self.output_dir = Path(output_dir).resolve()
        elif same_dir:
            self.output_dir = self.source_dir
        elif flat:
            self.output_dir = self.source_dir.parent
        else:
            dir_name = self.source_dir.name
            self.output_dir = self.source_dir.parent / f"{dir_name}_bkp"

    def _load_gitignore(self):
        """Carga patrones del archivo .gitignore si existe"""
        gitignore_path = self.source_dir / '.gitignore'
        if gitignore_path.exists():
            try:
                with open(gitignore_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            self.gitignore_patterns.append(line)
            except Exception as e:
                print(f"Advertencia: No se pudo leer .gitignore: {e}")

    def _should_ignore(self, path):
        """Determina si un archivo o directorio debe ser ignorado"""
        path_str = str(path)
        name = path.name

        for pattern in self.ignore_patterns:
            if fnmatch.fnmatch(name, pattern):
                return True
            if fnmatch.fnmatch(path_str, f'*/{pattern}'):
                return True
            if fnmatch.fnmatch(path_str, f'*/{pattern}/*'):
                return True

        for pattern in self.gitignore_patterns:
            pattern = pattern.rstrip('/')
            if pattern.startswith('/'):
                pattern = pattern[1:]
                if fnmatch.fnmatch(name, pattern):
                    return True
            else:
                if fnmatch.fnmatch(name, pattern):
                    return True
                if fnmatch.fnmatch(path_str, f'*/{pattern}'):
                    return True
                if fnmatch.fnmatch(path_str, f'*/{pattern}/*'):
                    return True

        return False


    def _is_auto_backup_zip(self, path):
        """Detecta ZIPs generados por este script con el patrón nombre_YYYYMMDD_HHMMSS.zip"""
        import re
        name = path.name
        pattern = re.compile(r'^.+_\d{8}_\d{6}\.zip$')
        return bool(pattern.match(name))

    def create_backup(self):
        """Crea el archivo de backup"""
        dir_name = self.source_dir.name
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = self.custom_name if self.custom_name else f"{dir_name}_{timestamp}.zip"
        if self.custom_name and not self.custom_name.endswith('.zip'):
            backup_name += '.zip'

        self.output_dir.mkdir(parents=True, exist_ok=True)
        backup_path = self.output_dir / backup_name

        print(f"Creando backup de: {self.source_dir}")
        print(f"Destino: {backup_path}")
        print("-" * 60)

        files_added = 0
        files_ignored = 0

        try:
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(self.source_dir):
                    root_path = Path(root)

                    dirs[:] = [d for d in dirs if not self._should_ignore(root_path / d)]

                    for file in files:
                        file_path = root_path / file

                        # Nunca incluir el propio archivo que se está generando
                        if file_path.resolve() == backup_path.resolve():
                            files_ignored += 1
                            if self.verbose:
                                print(f"  [ignorado] {file_path.relative_to(self.source_dir)} (destino del backup)")
                            continue

                        # Ignorar backups anteriores generados por este script
                        # a menos que se fuerce con --include-backups
                        if not self.include_backups and self._is_auto_backup_zip(file_path):
                            files_ignored += 1
                            if self.verbose:
                                print(f"  [ignorado] {file_path.relative_to(self.source_dir)} (backup anterior)")
                            continue

                        if self._should_ignore(file_path):
                            files_ignored += 1
                            if self.verbose:
                                print(f"  [ignorado] {file_path.relative_to(self.source_dir)}")
                            continue

                        arcname = file_path.relative_to(self.source_dir.parent if self.wrap_dir else self.source_dir)

                        try:
                            zipf.write(file_path, arcname)
                            files_added += 1
                            if self.verbose:
                                print(f"  [+] {file_path.relative_to(self.source_dir)}")
                            elif files_added % 10 == 0:
                                print(f"Archivos procesados: {files_added}", end='\r')
                        except Exception as e:
                            print(f"\nAdvertencia: No se pudo agregar {file_path}: {e}")

            print(f"\n{'-' * 60}")
            print(f"✓ Backup completado exitosamente!")
            print(f"  Archivos incluidos: {files_added}")
            print(f"  Archivos ignorados: {files_ignored}")
            print(f"  Tamaño: {backup_path.stat().st_size / (1024*1024):.2f} MB")
            print(f"  Ubicación: {backup_path}")

            return True

        except Exception as e:
            print(f"\n✗ Error al crear el backup: {e}")
            if backup_path.exists():
                try:
                    backup_path.unlink()
                except:
                    pass
            return False


def main():
    parser = argparse.ArgumentParser(
        prog='backup_project',
        description='Crea un backup ZIP de un proyecto Python, respetando .gitignore.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
ejemplos:
  backup_project.py                          # backup del directorio actual → ../proyecto_bkp/
  backup_project.py -s                       # backup en la misma carpeta del proyecto
  backup_project.py -f                       # backup en ../proyecto_YYYYMMDD_HHMMSS.zip (sin subcarpeta)
  backup_project.py -o /ruta/destino        # backup en directorio específico
  backup_project.py /ruta/proyecto -s       # backup de otro proyecto, misma carpeta
  backup_project.py -n mi_backup            # nombre personalizado (se agrega .zip si falta)
  backup_project.py -x "*.csv" "*.db"       # ignorar patrones adicionales
  backup_project.py -v                       # modo verbose (lista cada archivo)
  backup_project.py --no-gitignore          # ignorar el archivo .gitignore
  backup_project.py -s -B                    # incluir backups anteriores en el nuevo ZIP
  backup_project.py -w                       # ZIP contiene carpeta raíz: proyecto/archivo.txt
  backup_project.py -s -w -B                 # todo junto
        """
    )

    parser.add_argument(
        'source',
        nargs='?',
        default=None,
        metavar='DIRECTORIO',
        help='Directorio del proyecto a respaldar (por defecto: directorio actual)'
    )
    parser.add_argument(
        '-o', '--output',
        metavar='DIRECTORIO',
        help='Directorio donde guardar el backup'
    )
    parser.add_argument(
        '-s', '--same-dir',
        action='store_true',
        help='Guardar el backup dentro del mismo directorio del proyecto'
    )
    parser.add_argument(
        '-f', '--flat',
        action='store_true',
        help='Guardar el ZIP directamente en el directorio padre (sin crear subcarpeta _bkp)'
    )
    parser.add_argument(
        '-n', '--name',
        metavar='NOMBRE',
        help='Nombre del archivo ZIP (por defecto: proyecto_YYYYMMDD_HHMMSS.zip)'
    )
    parser.add_argument(
        '-x', '--exclude',
        nargs='+',
        metavar='PATRÓN',
        help='Patrones adicionales a ignorar (ej: "*.csv" "*.db")'
    )
    parser.add_argument(
        '--no-gitignore',
        action='store_true',
        help='No leer ni aplicar el archivo .gitignore'
    )
    parser.add_argument(
        '-w', '--wrap-dir',
        action='store_true',
        help='Incluir el directorio raíz del proyecto dentro del ZIP (por defecto solo se guarda el contenido)'
    )
    parser.add_argument(
        '-B', '--include-backups',
        action='store_true',
        help='Incluir backups anteriores (patron nombre_YYYYMMDD_HHMMSS.zip) al usar --same-dir'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Mostrar cada archivo procesado o ignorado'
    )

    args = parser.parse_args()

    dest_flags = sum([bool(args.output), args.same_dir, args.flat])
    if dest_flags > 1:
        parser.error("Las opciones --output, --same-dir y --flat son mutuamente excluyentes.")

    backup = ProjectBackup(
        source_dir=args.source,
        output_dir=args.output,
        same_dir=args.same_dir,
        flat=args.flat,
        name=args.name,
        extra_ignore=args.exclude,
        no_gitignore=args.no_gitignore,
        verbose=args.verbose,
        wrap_dir=args.wrap_dir,
        include_backups=args.include_backups,
    )

    success = backup.create_backup()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()