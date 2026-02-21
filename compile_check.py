import os, sys
import django
from django.template.loader import get_template
from django.template import TemplateSyntaxError

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lanta.settings')
django.setup()

try:
    get_template('courses/lesson_detail_v3.html')
    print("SUCCESS: Template compiled successfully.")
except TemplateSyntaxError as e:
    print(f"TemplateSyntaxError: {str(e)}")
except Exception as e:
    print(f"Error: {str(e)}")
