import re

def check():
    with open(r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\lesson_detail_v3.html', encoding='utf-8') as f:
        text = f.read()

    lines = text.split('\n')
    stack = []
    for i, line in enumerate(lines):
        # findall returns strings matching the capture group, so we need the full match or we just match the tag type
        matches = re.finditer(r'{%\s*(if|elif|else|endif|block|endblock)\b.*?%}', line)
        for m in matches:
            t = m.group(1)
            print(f'{i+1}: {t}')
            if t in ('if', 'block'):
                stack.append((i+1, t))
            elif t in ('endif', 'endblock'):
                if stack:
                    stack.pop()
    if stack:
        print('Unclosed:', stack)
    else:
        print('All balanced!')

if __name__ == '__main__':
    check()
