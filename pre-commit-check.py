#!/usr/bin/env python3
"""
Pre-commit hook para verificar que no hay secretos en el código
"""

import os
import re
import sys
from pathlib import Path

def check_for_secrets():
    """Buscar posibles secretos en archivos Python"""

    # Patrones peligrosos que no deberían estar en el código
    secret_patterns = [
        r'sk-proj-[A-Za-z0-9]+',  # OpenAI API keys
        r'sk-[A-Za-z0-9]{48,}',   # OpenAI API keys formato antiguo
        r'eyJ[A-Za-z0-9].*\.[A-Za-z0-9].*\.[A-Za-z0-9]',  # JWT tokens
        r'AKIA[A-Z0-9]{16}',      # AWS Access Key
        r'[a-zA-Z0-9+/]{40}',     # Posibles API keys (base64)
    ]

    # Archivos a verificar
    python_files = list(Path('.').rglob('*.py'))

    violations = []

    for file_path in python_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')

                for line_num, line in enumerate(lines, 1):
                    for pattern in secret_patterns:
                        if re.search(pattern, line):
                            # Skip si está en comentarios documentando el patrón
                            if '# Example:' in line or '# Pattern:' in line:
                                continue

                            violations.append({
                                'file': str(file_path),
                                'line': line_num,
                                'content': line.strip()[:100] + '...' if len(line.strip()) > 100 else line.strip(),
                                'pattern': pattern
                            })

        except Exception as e:
            print(f"[WARN] Could not read {file_path}: {e}")

    return violations

def check_env_file_in_gitignore():
    """Verificar que .env está en .gitignore"""

    gitignore_path = Path('.gitignore')

    if not gitignore_path.exists():
        return False, "No .gitignore file found"

    with open(gitignore_path, 'r') as f:
        content = f.read()

    if '.env' not in content:
        return False, ".env not found in .gitignore"

    return True, ".env properly ignored"

def main():
    """Función principal"""

    print("CHECKING FOR SECRETS AND SECURITY ISSUES...")
    print("=" * 60)

    # Verificar secretos en código
    violations = check_for_secrets()

    if violations:
        print("[ERROR] POTENTIAL SECRETS FOUND:")
        print("-" * 40)

        for v in violations:
            print(f"File: {v['file']}:{v['line']}")
            print(f"Content: {v['content']}")
            print(f"Pattern: {v['pattern']}")
            print()

        print("SECURITY RECOMMENDATIONS:")
        print("1. Move secrets to .env file")
        print("2. Use os.getenv() instead of hardcoded values")
        print("3. Verify .env is in .gitignore")
        print()

        return 1

    # Verificar .gitignore
    env_ignored, env_message = check_env_file_in_gitignore()

    if not env_ignored:
        print(f"[ERROR] GITIGNORE ISSUE: {env_message}")
        return 1

    # Todo está bien
    print("[OK] SECURITY CHECK PASSED")
    print(f"[OK] {env_message}")
    print("[OK] No secrets found in code")
    print()
    print("Ready for commit!")

    return 0

if __name__ == "__main__":
    sys.exit(main())