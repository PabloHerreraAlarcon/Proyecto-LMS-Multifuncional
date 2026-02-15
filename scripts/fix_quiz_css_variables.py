
import os
import re

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Define the patterns to fix
    # We want to turn the multi-line variable definition into a single line
    
    # Pattern for --course-nav-bg
    # Matches: --course-nav-bg: {{ \n course.color_nav_bg... \n }} \n ;
    # We will use a robust regex to just replace the whole :root block content if we can, 
    # OR replace widely matching variable blocks.
    
    # Let's target specific variables to be safe
    
    # 1. Nav BG
    content = re.sub(
        r'--course-nav-bg:\s*\{\{\s*course\.color_nav_bg\|default:\s*"([^"]+)"\s*\}\}\s*;\s*',
        r'--course-nav-bg: {{ course.color_nav_bg|default:"\1" }};\n        ',
        content,
        flags=re.DOTALL
    )
    
    # 2. Text Color
    content = re.sub(
        r'--course-text:\s*\{\{\s*course\.color_text\|default:\s*"([^"]+)"\s*\}\}\s*;\s*',
        r'--course-text: {{ course.color_text|default:"\1" }};\n        ',
        content,
        flags=re.DOTALL
    )
    
    # 3. Accent Color
    content = re.sub(
        r'--course-accent:\s*\{\{\s*course\.color_accent\|default:\s*"([^"]+)"\s*\}\}\s*;\s*',
        r'--course-accent: {{ course.color_accent|default:"\1" }};\n        ',
        content,
        flags=re.DOTALL
    )
    
    # Also clean up empty lines in :root if any left
    # But first let's see if regex matched.
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully fixed CSS variable syntax in quiz_take.html")

except Exception as e:
    print(f"Error: {e}")
