
import os
import re

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

def fix_css_vars(content):
    # Regex to find the broken :root block with fragmented templating
    # We look for :root\s*{ and then non-greedy match until we see the first --course-nav-bg
    # This is hard because the fragmentation is wild.
    
    # Strategy: Replace the entire :root { ... } block if it contains "course.color_nav_bg"
    # We will construct a regex that matches the start of :root up to the closing brace,
    # relying on the fact that it's at the top of the file in the style tag.
    
    # Clean version
    clean_css = """    :root {
        --course-nav-bg: {{ course.color_nav_bg|default:"#1a1a2e" }};
        --course-text: {{ course.color_text|default:"#ffffff" }};
        --course-accent: {{ course.color_accent|default:"#ef4444" }};
    }"""

    # We'll try to match specific broken patterns we saw in the view_file output
    # Pattern 1: The messy block from lines 9-33
    pattern = r':root\s*\{[\s\S]*?--course-accent:[\s\S]*?\}\s*\}[\s\S]*?;[\s\S]*?\}'
    
    # Alternative generic pattern: :root { ... } where ... contains course.color_nav_bg
    # We use a pattern that captures the whole mess
    
    # Let's try to identify the broken chunks for each variable and replace them individually
    
    # Fix nav-bg
    content = re.sub(
        r'--course-nav-bg:\s*\{\s*\{\s*course\.color_nav_bg\|default:\s*"#1a1a2e"\s*\}\s*\}\s*[\r\n\s]*;',
        r'--course-nav-bg: {{ course.color_nav_bg|default:"#1a1a2e" }};',
        content
    )
    # Also catch the version with extra newlines and braces split
    # --course-nav-bg: {\n                {\n                course.color_nav_bg|default: "#1a1a2e"\n            }\n        }
    pattern_var_messy = r'--course-([a-z-]+):\s*\{\s*\{\s*course\.color_([a-z_]+)\|default:\s*"([^"]+)"\s*\}\s*\}\s*[\r\n\s]*(?:;)?'
    
    def replace_var(match):
        name = match.group(1)
        prop = match.group(2)
        default_val = match.group(3)
        return f'--course-{name}: {{{{ course.color_{prop}|default:"{default_val}" }}}};'

    content = re.sub(pattern_var_messy, replace_var, content)
    
    # Cleanup any lingering semicolons or braces from the mess
    content = re.sub(r'\}\s*;\s*--course', '}\n        --course', content)

    # If the above didn't catch the full :root mess because of key mismatches, let's hard replace the whole top section
    # We saw lines 9-33 were garbage.
    if ':root {' in content and 'course.color_nav_bg' in content:
        # Find the start of :root
        start = content.find(':root {')
        # Find the end of the block - this is tricky if braces are unbalanced
        # But we know it ends before "/* Hide Global Navbar */"
        end_marker = "/* Hide Global Navbar */"
        end = content.find(end_marker)
        
        if start != -1 and end != -1:
             # Replace the chunk
             # But be careful not to delete too much if existing valid code is there
             pass 

    # Fallback: Just search for the specific broken string forms visible in the logs
    # "--course-nav-bg: {\n                {\n                course.color_nav_bg|default: \"#1a1a2e\"\n            }\n        }"
    
    # We will use the 'replace_var' regex above again, but let's make it more permissive
    pattern_permissive = r'--course-([a-z-]+):\s*\{\s*\{\s*course\.color_([a-z_]+)\|default:\s*"([^"]+)"\s*\}\s*\}\s*(?:;\s*)?'
    content = re.sub(pattern_permissive, replace_var, content)
    
    return content

def fix_js_syntax(content):
    # Fix: randomize: {{ quiz.randomize_questions | yesno: "true,false" }},
    # to: randomize: {{ quiz.randomize_questions|yesno:"true,false" }},
    
    # Specific targeted replacement for the reported error line
    # Match: randomize: {{ ... | yesno: "true,false" }},
    pattern_yesno = r'randomize:\s*\{\{\s*quiz\.randomize_questions\s*\|\s*yesno:\s*"true,false"\s*\}\}\s*,'
    content = re.sub(pattern_yesno, 'randomize: {{ quiz.randomize_questions|yesno:"true,false" }},', content)
    
    # Also fix the default:0 issue if present
    # timeLimitInfo: {{ quiz.time_limit|default: 0 }},
    pattern_default = r'timeLimitInfo:\s*\{\{\s*quiz\.time_limit\|default:\s*0\s*\}\}\s*,'
    content = re.sub(pattern_default, 'timeLimitInfo: {{ quiz.time_limit|default:0 }},', content)
    
    return content

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content
    content = fix_css_vars(content)
    content = fix_js_syntax(content)
    
    # Additional cleanup for the :root block mess if regex didn't catch it all
    # The logs showed separate lines for braces
    content = re.sub(r'^\s*;\s*$', '', content, flags=re.MULTILINE) # Remove isolated semicolons
    
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print("Successfully applied emergency fixes to quiz_take.html")
    else:
        print("No changes needed or patterns did not match.")

except Exception as e:
    print(f"Error: {e}")
