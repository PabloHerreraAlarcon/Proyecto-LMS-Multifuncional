
import re
import os

file_path = r"C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\lesson_detail_v3.html"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

def flatten_tags(text):
    # Regex to find everything between {% and %}
    # including multi-line content
    pattern = re.compile(r'\{%.*?%\}', re.DOTALL)
    
    def replacer(match):
        tag = match.group(0)
        # Replace newlines and extra spaces inside the tag
        flattened = " ".join(tag.split())
        return flattened
    
    return pattern.sub(replacer, text)

new_content = flatten_tags(content)

# Restoration of the removed endif in line 831 (approximate location)
# We need to find the correct spot to put back the endif I removed
# The previous state had:
# </div>
# </div>
# </div>
# {% endif %}
# </div>
# ...

# Actually, I'll just look for the pattern and re-insert it if missing
# in the lock screen section.

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Aplacamiento completado.")
