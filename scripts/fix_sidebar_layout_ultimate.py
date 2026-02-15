import os
import re

file_path = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\partials\sidebar.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. FIX DURATION TAG (Regex to catch split tag)
# Matches {{ lesson.duration followed by whitespace/newlines and }}
content = re.sub(r'\{\{\s*lesson\.duration\s*\}\}', '{{ lesson.duration }}', content) 
# The above handles normal ones, let's catch the split one specifically if regex didn't catch it because of previous attempts
content = re.sub(r'\{\{\s*lesson\.duration\s*\n\s*\}\}', '{{ lesson.duration }}', content)

# 2. FIX ALIGNMENT (Main Container)
# Change align-items-center back to align-items-start for the main link container
# Identifying the line: class="list-group-item ... d-flex align-items-center ...
content = content.replace('d-flex align-items-center py-2 lesson-item', 'd-flex align-items-start py-2 lesson-item')

# 3. FIX ALIGNMENT (Title/Duration Row)
# Ensure the title row uses align-items-start so formatting stays clean
content = content.replace('d-flex justify-content-between align-items-center', 'd-flex justify-content-between align-items-start')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("sidebar.html ultimate fix applied.")
