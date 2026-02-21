import os, sys, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lanta.settings')
django.setup()
from django.template.loader import get_template

def print_nodes(nodelist, indent=''):
    for node in nodelist:
        node_str = str(node).replace('\n', ' ')
        print(indent + node_str[:80])
        if hasattr(node, 'nodelist') and node.nodelist and not type(node).__name__ == 'IfNode':
            print_nodes(node.nodelist, indent + '  ')
        if type(node).__name__ == 'IfNode':
            for i, (condition, nlist) in enumerate(node.conditions_nodelists):
                print(indent + f'  BRANCH {i}: {condition}')
                print_nodes(nlist, indent + '    ')

t = get_template('courses/lesson_detail_v3.html')
with open('ast_dump_v2.txt', 'w', encoding='utf-8') as f:
    sys.stdout = f
    print_nodes(t.template.nodelist)
    sys.stdout = sys.__stdout__
