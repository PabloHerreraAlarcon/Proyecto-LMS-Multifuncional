
import re
import os

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\lesson_detail.html'

def repair_content(content):
    # 1. Consolidate fragmented {{ ... }} tags
    def collapse_tag(match):
        tag = match.group(0)
        collapsed = " ".join(tag.split())
        # Clean up common filter spacing issues
        collapsed = collapsed.replace("| default :", "|default:")
        collapsed = collapsed.replace("| default:", "|default:")
        collapsed = collapsed.replace("|default :", "|default:")
        collapsed = collapsed.replace("| yesno :", "|yesno:")
        collapsed = collapsed.replace("| yesno:", "|yesno:")
        collapsed = collapsed.replace("|yesno :", "|yesno:")
        collapsed = re.sub(r'\|default:\s+', '|default:', collapsed)
        collapsed = re.sub(r'\|yesno:\s+', '|yesno:', collapsed)
        collapsed = collapsed.replace("| safe", "|safe")
        return collapsed

    content = re.sub(r'\{\s+\{', '{{', content)
    content = re.sub(r'\}\s+\}', '}}', content)
    content = re.sub(r'\{\{.*?\}\}', collapse_tag, content, flags=re.DOTALL)
    
    # 2. Consolidate fragmented {% ... %} tags
    def collapse_block(match):
        tag = match.group(0)
        collapsed = " ".join(tag.split())
        collapsed = collapsed.replace("==0", " == 0 ")
        collapsed = collapsed.replace("== 0", " == 0 ")
        collapsed = collapsed.replace(" ==0", " == 0 ")
        collapsed = collapsed.replace("{ %", "{%").replace("% }", "%}")
        return " ".join(collapsed.split())

    content = re.sub(r'\{%.*?%\}', collapse_block, content, flags=re.DOTALL)

    return content

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content
    new_content = repair_content(content)
    
    if new_content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("SUCCESS: Lesson detail template repaired.")
    else:
        print("DEBUG: No changes were made.")

except Exception as e:
    print(f"ERROR: {e}")
