
import os
import re

def fix_multiline_tags(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern to match {% ... %} blocks that contain a newline
    pattern = re.compile(r'\{%[^%]*\n[^%]*%\}', re.DOTALL)
    
    def replacer(match):
        tag = match.group(0)
        # Flatten by replacing newlines and multiple spaces with a single space
        flattened = re.sub(r'\s+', ' ', tag)
        print(f"Flattening in {os.path.basename(file_path)}: {tag.strip()} -> {flattened}")
        return flattened

    new_content = pattern.sub(replacer, content)
    
    if new_content != content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        return True
    return False

templates_dir = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes'
for root, dirs, files in os.walk(templates_dir):
    for file in files:
        if file.endswith('.html'):
            fix_multiline_tags(os.path.join(root, file))

# Also check courses template
fix_multiline_tags(r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\lesson_detail_v3.html')
