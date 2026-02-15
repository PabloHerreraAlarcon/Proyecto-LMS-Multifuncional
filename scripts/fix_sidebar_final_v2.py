import os
import re

file_path = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\partials\sidebar.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the broken duration tag (again)
# Look for multiline pattern or incorrect spacing
content = re.sub(r'\{\{\s*lesson\.duration\s*\n\s*\}\}', '{{ lesson.duration }}', content)
content = content.replace('{{ lesson.duration\n                                    }}', '{{ lesson.duration }}')

# Increase lesson title font size slightly (0.85rem -> 0.9rem)
content = content.replace('style="font-size: 0.85rem;"', 'style="font-size: 0.9rem;"')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("sidebar.html updated: duration tag fixed, font size increased.")
