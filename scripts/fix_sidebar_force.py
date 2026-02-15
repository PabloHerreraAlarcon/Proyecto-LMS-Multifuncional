
import os

file_path = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\partials\sidebar.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # We want to replace the block with the split duration and possible fw-medium (if it persists)
    # But since we saw fw-medium gone but duration split, we target that specific state.
    
    # State seen in view_file:
    # <span class="lh-sm">{{ lesson.title }}</span>
    # {% if lesson.duration %}
    # <span class="text-muted ms-2 text-nowrap" style="font-size: 0.8rem;">{{ lesson.duration
    #     }}</span>
    # {% endif %}
    
    # We want:
    # <span class="lh-sm">{{ lesson.title }}</span>
    # {% if lesson.duration %}
    # <span class="text-muted ms-2 text-nowrap" style="font-size: 0.8rem;">{{ lesson.duration }}</span>
    # {% endif %}

    import re
    
    # Construct a regex that is flexible with whitespace
    pattern = re.compile(r'<span class="lh-sm">\{\{\s*lesson\.title\s*\}\}<\/span>\s*\{%\s*if\s*lesson\.duration\s*%\}\s*<span[^>]*style="font-size:\s*0\.8rem;"[^>]*>\s*\{\{\s*lesson\.duration\s*\}\}\s*<\/span>\s*\{%\s*endif\s*%}', re.DOTALL)
    
    # Actually, simpler: just find the split duration tag and join it.
    # regex for {{ lesson.duration \n }}
    
    corrected_duration = r'<span class="text-muted ms-2 text-nowrap" style="font-size: 0.8rem;">{{ lesson.duration }}</span>'
    
    # Pattern to match the split one
    split_pattern = re.compile(r'<span class="text-muted ms-2 text-nowrap" style="font-size: 0.8rem;">\{\{\s*lesson\.duration\s*\}\}<\/span>', re.DOTALL | re.VERBOSE) 
    # The view_file showed:
    # <span class="text-muted ms-2 text-nowrap" style="font-size: 0.8rem;">{{ lesson.duration
    #                                     }}</span>
    
    # Let's try a very specific replace string first
    split_string = """<span class="text-muted ms-2 text-nowrap" style="font-size: 0.8rem;">{{ lesson.duration
                                    }}</span>"""
                                    
    if split_string in content:
        new_content = content.replace(split_string, corrected_duration)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("Fixed split string via direct replace.")
    else:
        # Try regex
        regex_pattern = re.compile(r'<span class="text-muted ms-2 text-nowrap" style="font-size: 0.8rem;">\s*\{\{\s*lesson\.duration\s*\}\}\s*</span>', re.DOTALL)
        if regex_pattern.search(content):
            new_content = regex_pattern.sub(corrected_duration, content)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print("Fixed split string via regex.")
        else:
            print("Could not find split string to fix.")
            
    # Also verify fw-medium is gone
    with open(file_path, 'r', encoding='utf-8') as f:
        final_content = f.read()
        if 'fw-medium' in final_content:
            print("Warning: fw-medium still present. Removing...")
            final_content = final_content.replace('fw-medium', '')
            with open(file_path, 'w', encoding='utf-8') as f_out:
                f_out.write(final_content)
            print("Removed fw-medium.")

except Exception as e:
    print(f"Error: {e}")
