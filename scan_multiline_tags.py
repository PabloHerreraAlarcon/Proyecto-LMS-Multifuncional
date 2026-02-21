import os, re
import glob

def check_files():
    base_dir = r"c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses"
    files = glob.glob(f"{base_dir}\*\*.html", recursive=True) + glob.glob(f"{base_dir}\*.html")
    
    for fpath in files:
        with open(fpath, encoding='utf-8') as f:
            text = f.read()
        
        matches = re.finditer(r'{%[^\}]+?\n[^\}]+?%}', text, re.DOTALL)
        for m in matches:
            if 'block' in m.group(0) or 'if' in m.group(0) or 'for' in m.group(0):
                print(f"MULTILINE TAG IN {os.path.basename(fpath)}:\n{m.group(0)}")

if __name__ == '__main__':
    check_files()
