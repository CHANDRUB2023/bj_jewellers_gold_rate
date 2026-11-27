import os
import re

PATTERNS = [
    (r'(?i)(api_key|apikey|secret|password|access_token)\s*[:=]\s*["\'][A-Za-z0-9_\-]{16,}["\']', 'High Entropy Secret'),
    (r'-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----', 'Private Key Block'),
    (r'(?i)ghp_[A-Za-z0-9]{36}', 'GitHub Personal Access Token'),
    (r'(?i)AIza[0-9A-Za-z-_]{35}', 'Google API Key')
]

EXCLUDE_DIRS = {'.git', 'venv', '.gradle', 'build', '.idea', 'node_modules', '__pycache__'}
EXCLUDE_EXTS = {'.png', '.jpg', '.jpeg', '.webp', '.jar', '.apk', '.keystore', '.jks', '.ico'}

matches = []
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
    for f in files:
        if any(f.endswith(ext) for ext in EXCLUDE_EXTS):
            continue
        filepath = os.path.join(root, f)
        if 'storage/keys' in filepath.replace('\\', '/'):
            continue
        if 'run_secret_audit.py' in filepath:
            continue
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as fp:
                for idx, line in enumerate(fp, 1):
                    for pat, label in PATTERNS:
                        if re.search(pat, line):
                            # Skip harmless examples or doc placeholders
                            if 'your_api_key' in line or 'BJ-XXXX-XXXX' in line or 'placeholder' in line.lower():
                                continue
                            matches.append((label, filepath, idx, line.strip()[:90]))
        except Exception:
            pass

print(f"Total findings: {len(matches)}")
for m in matches:
    print(f"[{m[0]}] {m[1]}:{m[2]} -> {m[3]}")
