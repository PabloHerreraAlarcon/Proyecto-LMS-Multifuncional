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
    
    for token in tokens:
        if token.lineno >= 694 and token.lineno <= 699:
            print(f"L{token.lineno} {token.token_type.name}: {repr(token.contents)[:80]}")

if __name__ == '__main__':
    check()
