
import os

path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\config\settings.py'

with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

changed = False
for i, line in enumerate(lines):
    if "LANGUAGE_CODE = 'en-us'" in line:
        lines[i] = "LANGUAGE_CODE = 'es-cl'\n"
        changed = True
    elif "TIME_ZONE = 'UTC'" in line:
        lines[i] = "TIME_ZONE = 'America/Santiago'\n"
        changed = True

if changed:
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print("SUCCESS: Settings updated to Santiago, Chile.")
else:
    print("No changes were made. Please check if the strings exist in the file.")
