#!/usr/bin/env python3
"""
Script para crear backups de proyectos Python
Ignora archivos según .gitignore y patrones comunes
"""

import os
import sys
import zipfile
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

    def __init__(self, source_dir=None):
        self.source_dir = Path(source_dir) if source_dir else Path.cwd()
        self.ignore_patterns = self.DEFAULT_IGNORE_PATTERNS.copy()
        self.gitignore_patterns = []
        self._load_gitignore()

    def _load_gitignore(self):
        """Carga patrones del archivo .gitignore si existe"""
        gitignore_path = self.source_dir / '.gitignore'
        if gitignore_path.exists():
            try:
                with open(gitignore_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        # Ignorar comentarios y líneas vacías
                        if line and not line.startswith('#'):
                            self.gitignore_patterns.append(line)
            except Exception as e:
                print(f"Advertencia: No se pudo leer .gitignore: {e}")

    def _should_ignore(self, path):
        """Determina si un archivo o directorio debe ser ignorado"""
        path_str = str(path)
        name = path.name

        # Verificar patrones por defecto
        for pattern in self.ignore_patterns:
            if fnmatch.fnmatch(name, pattern):
                return True
            if fnmatch.fnmatch(path_str, f'*/{pattern}'):
                return True
            if fnmatch.fnmatch(path_str, f'*/{pattern}/*'):
                return True

        # Verificar patrones de .gitignore
        for pattern in self.gitignore_patterns:
            # Manejar diferentes tipos de patrones de gitignore
            pattern = pattern.rstrip('/')
            
            if pattern.startswith('/'):
                # Patrón desde la raíz del proyecto
                pattern = pattern[1:]
                if fnmatch.fnmatch(name, pattern):
                    return True
            else:
                # Patrón que puede aparecer en cualquier parte
                if fnmatch.fnmatch(name, pattern):
                    return True
                if fnmatch.fnmatch(path_str, f'*/{pattern}'):
                    return True
                if fnmatch.fnmatch(path_str, f'*/{pattern}/*'):
                    return True

        return False

    def create_backup(self):
        """Crea el archivo de backup"""
        # Generar nombre del archivo
        dir_name = self.source_dir.name
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f"{dir_name}_{timestamp}.zip"
        
        # Directorio de destino (carpeta {proyecto}_bkp en el directorio padre)
        backup_dir = self.source_dir.parent / f"{dir_name}_bkp"
        backup_dir.mkdir(exist_ok=True)  # Crear carpeta si no existe
        backup_path = backup_dir / backup_name

        print(f"Creando backup de: {self.source_dir}")
        print(f"Destino: {backup_path}")
        print("-" * 60)

        files_added = 0
        files_ignored = 0

        try:
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Recorrer todos los archivos del directorio
                for root, dirs, files in os.walk(self.source_dir):
                    root_path = Path(root)
                    
                    # Filtrar directorios a ignorar (modifica dirs in-place)
                    dirs[:] = [d for d in dirs if not self._should_ignore(root_path / d)]
                    
                    # Procesar archivos
                    for file in files:
                        file_path = root_path / file
                        
                        if self._should_ignore(file_path):
                            files_ignored += 1
                            continue
                        
                        # Calcular ruta relativa para el zip
                        arcname = file_path.relative_to(self.source_dir.parent)
                        
                        try:
                            zipf.write(file_path, arcname)
                            files_added += 1
                            if files_added % 10 == 0:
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
            # Intentar eliminar archivo parcial
            if backup_path.exists():
                try:
                    backup_path.unlink()
                except:
                    pass
            return False


def main():
    """Función principal"""
    # Obtener directorio del argumento o usar el actual
    source_dir = sys.argv[1] if len(sys.argv) > 1 else None
    
    backup = ProjectBackup(source_dir)
    success = backup.create_backup()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
