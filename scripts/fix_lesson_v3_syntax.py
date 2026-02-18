import os
import re

def fix_multiline_tags(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Pattern to match {% ... %} blocks that contain a newline
    pattern = re.compile(r'\{%[^\n]*\n[^%]*%\}', re.DOTALL)
    
    def replacer(match):
        tag = match.group(0)
        # Flatten by replacing newlines and multiple spaces with a single space
        # But preserve the start/end braces
        tag_content = tag[2:-2]
        flattened_content = re.sub(r'\s+', ' ', tag_content).strip()
        new_tag = f"{{% {flattened_content} %}}"
        print(f"Flattening: {tag.strip()} -> {new_tag}")
        return new_tag

    new_content = pattern.sub(replacer, content)
    
    if new_content != content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"File updated: {file_path}")
        return True
    print(f"No changes needed for: {file_path}")
    return False

target_file = r"c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\lesson_detail_v3.html"
fix_multiline_tags(target_file)
