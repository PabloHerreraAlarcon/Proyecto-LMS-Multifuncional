with open('courses/templates/courses/lesson_detail_v3.html', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if '{% block' in line or '{% endblock' in line:
            print(f'{i+1}: {line.strip()}')
