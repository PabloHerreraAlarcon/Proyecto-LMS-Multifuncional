import os
import re

file_path = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\partials\sidebar.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern to find the split duration tag
# It looks like: {{ lesson.duration\n                                    }}
pattern = re.compile(r'\{\{\s*lesson\.duration\s*\n\s*\}\}', re.DOTALL)

if pattern.search(content):
    print("Found split duration tag.")
    new_content = pattern.sub(r'{{ lesson.duration }}', content)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Successfully consolidated duration tag.")
else:
    print("Split duration tag NOT found with regex.")
    
    # Try exact string match as a fallback, just in case
    exact_split = """{{ lesson.duration
                                    }}"""
    if exact_split in content:
        print("Found exact split string.")
        new_content = content.replace(exact_split, "{{ lesson.duration }}")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("Successfully replaced with exact string match.")
    else:
         print("Could not find the split tag.")
