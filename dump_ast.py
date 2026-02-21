import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lanta.settings')
django.setup()

from django.template.loader import get_template

def print_nodes(nodelist, indent=''):
    for node in nodelist:
        node_str = str(node).replace('\n', ' ')
        print(indent + node_str[:80])
        if hasattr(node, 'nodelist') and node.nodelist:
            print_nodes(node.nodelist, indent + '  ')
        if hasattr(node, 'nodelist_true') and node.nodelist_true:
            print(indent + '  TRUE:')
            print_nodes(node.nodelist_true, indent + '    ')
        if hasattr(node, 'nodelist_false') and node.nodelist_false:
            print(indent + '  FALSE:')
            print_nodes(node.nodelist_false, indent + '    ')

try:
    t = get_template('courses/lesson_detail_v3.html')
    print("Template loaded successfully!")
    with open('ast_dump.txt', 'w', encoding='utf-8') as f:
        import sys
        sys.stdout = f
        print_nodes(t.template.nodelist)
    sys.stdout = sys.__stdout__
    print("Dumped AST to ast_dump.txt")
except Exception as e:
    print("Error:", e)
