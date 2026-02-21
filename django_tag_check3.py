import os, django; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lanta.settings'); django.setup()
with open('courses/templates/courses/lesson_detail_v3.html', encoding='utf-8') as f:
    text = f.read()
from django.template.base import Lexer; tokens = Lexer(text).tokenize()
for t in tokens:
    if t.lineno >= 693 and t.lineno <= 697:
        print(t.lineno, t.token_type.name, repr(t.contents[:100]))
