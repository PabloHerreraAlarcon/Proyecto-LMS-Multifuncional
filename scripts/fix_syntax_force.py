import re
import os

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_result.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern to find Django tags that are split across lines
# and join them. We look for {% ... %} blocks.
pattern = re.compile(r'\{%[^%}]*\n[^%}]*%\}', re.MULTILINE)

def flatten_tag(match):
    tag = match.group(0)
    # Replace newlines and extra spaces with a single space
    flattened = re.sub(r'\s*\n\s*', ' ', tag)
    return flattened

new_content = pattern.sub(flatten_tag, content)

# Specific fix for the forloop counter span which is also being split
new_content = re.sub(r'#\{\{\s*forloop\.counter\s*\n\s*\}\}', r'#{{ forloop.counter }}', new_content)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Flattening complete.")
