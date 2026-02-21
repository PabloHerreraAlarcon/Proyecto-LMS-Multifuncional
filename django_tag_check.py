import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lanta.settings')
import django
django.setup()

def check():
    with open('courses/templates/courses/lesson_detail_v3.html', encoding='utf-8') as f:
        text = f.read()

    from django.template.base import Lexer
    lexer = Lexer(text)
    tokens = lexer.tokenize()
    
    stack = []
    
    for token in tokens:
        if token.token_type.name == 'BLOCK':
            cmd = token.contents.split()[0]
            if cmd in ('if', 'block', 'with'):
                stack.append((token.lineno, cmd, token.contents))
                if token.lineno >= 680 and token.lineno <= 710:
                    print(f"open {cmd} at {token.lineno} stack size: {len(stack)}")
            elif cmd in ('endif', 'endblock', 'endwith'):
                if not stack:
                    print(f"ERROR: {cmd} at {token.lineno} with EMPTY stack")
                    return
                last_line, last_cmd, content = stack.pop()
                if token.lineno >= 680 and token.lineno <= 710:
                    print(f"close {cmd} at {token.lineno} (matched {last_line}) stack size: {len(stack)}")

if __name__ == '__main__':
    check()
