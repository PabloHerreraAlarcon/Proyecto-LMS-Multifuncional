import os
import re
import django
import sys
import phpserialize

# Setup Django Environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from courses.models import Course, Module, Lesson
from quizzes.models import Quiz, Question, Answer
from django.utils import timezone
from datetime import datetime
from django.utils.text import slugify

User = get_user_model()
SQL_FILE_PATH = r"c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\backup-2.11.2026_13-47-34_servimecsa\mysql\servimecsa_intranetbd.sql"

def parse_sql_row(row_str):
    """
    Parses a single SQL value row: (1, 'val', ...)
    Returns a list of values.
    """
    values = []
    current_val = []
    in_string = False
    escape = False
    
    # helper to append
    def commit_val():
        val = "".join(current_val).strip()
        if val.startswith("'") and val.endswith("'"):
            val = val[1:-1].replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\")
        elif val.upper() == 'NULL':
            val = None
        else:
            try:
                val = int(val)
            except:
                pass
        values.append(val)
        current_val.clear()

    # Skip outer parenthesis
    if row_str.startswith("(") and row_str.endswith(")"):
        row_str = row_str[1:-1]
        
    for char in row_str:
        if escape:
            current_val.append(char)
            escape = False
            continue
            
        if char == '\\':
            current_val.append(char)
            escape = True
            continue
            
        if char == "'" and not escape:
            in_string = not in_string
            current_val.append(char)
            continue
            
        if char == ',' and not in_string:
            commit_val()
            continue
            
        current_val.append(char)
        
    commit_val() # last value
    return values

def sql_insert_generator(path, table_name):
    """
    Yields parsed rows for a specific table.
    """
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if f"INSERT INTO `{table_name}`" in line or f"INSERT INTO `wp_{table_name[8:] if table_name.startswith('servimec') else table_name}`" in line:
                # Basic Start
                start_idx = line.find("VALUES (")
                if start_idx == -1: continue
                
                # We need to process the whole line which might contain multiple (...) groups
                # We can't simple split by "),(" because quotes might contain it.
                # So we walk the line.
                
                content = line[start_idx+7:].strip() # starts with (
                if content.endswith(";"): content = content[:-1]
                
                # State machine to find row boundaries
                in_string = False
                escape = False
                paren_depth = 0
                current_row_chars = []
                
                for char in content:
                    if escape:
                        current_row_chars.append(char)
                        escape = False
                        continue
                        
                    if char == '\\':
                        current_row_chars.append(char)
                        escape = True
                        continue
                        
                    if char == "'" and not escape:
                        in_string = not in_string
                        current_row_chars.append(char)
                        continue
                        
                    if char == '(' and not in_string:
                        paren_depth += 1
                        current_row_chars.append(char)
                        continue
                        
                    if char == ')' and not in_string:
                        paren_depth -= 1
                        current_row_chars.append(char)
                        if paren_depth == 0:
                            # End of row
                            row_str = "".join(current_row_chars)
                            yield parse_sql_row(row_str)
                            current_row_chars = []
                            # Skip comma after parenthesis if exists
                        continue
                        
                    if paren_depth > 0 or in_string: # capture content inside row
                        current_row_chars.append(char)
                    elif char == ',': # comma between rows
                        continue 

def run_migration():
    print("--- Starting Migration ---")
    
    # WIPE DATA
    print("Wiping existing data...")
    Lesson.objects.all().delete()
    Module.objects.all().delete()
    Course.objects.all().delete()
    Quiz.objects.all().delete() 
    # Keep superuser
    User.objects.filter(is_superuser=False).delete()
    
    # 1. USERS
    print("Importing Users...")
    user_map = {} # old_id -> new_user_obj
    
    for row in sql_insert_generator(SQL_FILE_PATH, "servimecusers"):
        if not row or len(row) < 5: continue
        uid, login, email = row[0], row[1], row[4]
        
        if login == 'admin': continue
        
        user, created = User.objects.get_or_create(username=login, defaults={
            'email': email,
            'is_active': True
        })
        if created:
            user.set_password('temporal123')
            user.save()
            print(f"Created user: {login}")
        user_map[uid] = user

    # 2. META
    print("Indexing Post Meta (Video URLs etc)...")
    post_meta = {} # post_id -> { key: value }
    for row in sql_insert_generator(SQL_FILE_PATH, "servimecpostmeta"):
        if len(row) < 4: continue
        pid, key, val = row[1], row[2], row[3]
        if pid not in post_meta: post_meta[pid] = {}
        post_meta[pid][key] = val
        
    print(f"Indexed meta for {len(post_meta)} posts.")

    # 3. POSTS HIERARCHY
    print("Importing Hierarchy...")
    
    courses_map = {} # old_id -> Course
    topics_map = {} # old_id -> Module
    quizzes_map = {} # old_id -> Quiz Object
    questions_map = {} # question_id -> Question Object
    
    raw_courses = []
    raw_topics = []
    raw_lessons = []
    raw_quizzes = []
    
    for row in sql_insert_generator(SQL_FILE_PATH, "servimecposts"):
        if len(row) < 21: continue
        p_type = row[20] # Type
        
        if p_type == 'courses': raw_courses.append(row)
        elif p_type == 'topics': raw_topics.append(row)
        elif p_type == 'lesson': raw_lessons.append(row)
        elif p_type == 'tutor_quiz': raw_quizzes.append(row)
        
    print(f"Found: {len(raw_courses)} Courses, {len(raw_topics)} Modules, {len(raw_lessons)} Lessons.")
    
    admin_user = User.objects.filter(is_superuser=True).first()
    
    for row in raw_courses:
        cid, title, content, slug = row[0], row[5], row[4], row[11]
        course, _ = Course.objects.get_or_create(slug=slug, defaults={
            'title': title,
            'description': content,
            'instructor': admin_user
        })
        courses_map[cid] = course
        print(f"Imported Course: {title}")
        
    for row in raw_topics:
        tid, title, slug, parent_id = row[0], row[5], row[11], row[17]
        if parent_id in courses_map:
            module, _ = Module.objects.get_or_create(course=courses_map[parent_id], title=title, defaults={
                'order': row[19]
            })
            topics_map[tid] = module
            
    for row in raw_lessons:
        lid, title, content, slug, parent_id = row[0], row[5], row[4], row[11], row[17]
        if parent_id in topics_map:
            video_url = ""
            if lid in post_meta and '_video' in post_meta[lid]:
                serialized = post_meta[lid]['_video']
                if serialized:
                    # TRY PARSING
                    try:
                        data = phpserialize.loads(serialized.encode('utf-8'))
                        if b'source_external_url' in data and data[b'source_external_url']:
                             video_url = data[b'source_external_url'].decode('utf-8')
                        elif b'source' in data and data[b'source'] == b'youtube':
                             if b'source_youtube' in data:
                                 video_url = data[b'source_youtube'].decode('utf-8')
                        elif b'source_embedded' in data and data[b'source_embedded']:
                             embed_html = data[b'source_embedded'].decode('utf-8')
                             match = re.search(r'src="([^"]+)"', embed_html)
                             if match: video_url = match.group(1)
                    except Exception as e:
                        # FALLBACK REGEX
                        # print(f"Parse error for {lid}, trying regex. {e}")
                        # 1. Look for URL in source_external_url
                        match = re.search(r'source_external_url";s:\d+:"([^"]+)"', serialized)
                        if match: 
                            video_url = match.group(1)
                        else:
                            # 2. Look for source_youtube
                            match = re.search(r'source_youtube";s:\d+:"([^"]+)"', serialized)
                            if match:
                                video_url = match.group(1)
                            else:
                                # 3. Look for generic src="URL" (for embeds)
                                # Escape check: src=\"URL\"
                                match = re.search(r'src=\\"([^"]+)\\"', serialized)
                                if not match:
                                    match = re.search(r'src="([^"]+)"', serialized)
                                if match:
                                    video_url = match.group(1)

            Lesson.objects.get_or_create(module=topics_map[parent_id], title=title, defaults={
                'content': content,
                'video_url': video_url,
                'order': row[19],
                'type': 'video' if video_url else 'article'
            })
            
    for row in raw_quizzes:
        qid, title, parent_id = row[0], row[5], row[17]
        if parent_id in topics_map:
             quiz_slug = slugify(title) + f"-{qid}"
             quiz, _ = Quiz.objects.get_or_create(slug=quiz_slug, defaults={'title': title})
             quizzes_map[qid] = quiz
             # Also create a Lesson of type 'quiz' to link it
             Lesson.objects.get_or_create(module=topics_map[parent_id], title=title, defaults={
                 'type': 'quiz',
                 'quiz': quiz,
                 'order': row[19]
             })

    # 4. QUIZ QUESTIONS & ANSWERS
    print("Importing Questions & Answers...")
    
    # servimectutor_quiz_questions
    # ID=0, quiz_id=2, title=3, desc=4, type=6, mark=7, order=9
    for row in sql_insert_generator(SQL_FILE_PATH, "servimectutor_quiz_questions"):
        if len(row) < 10: continue
        q_id, quiz_id, title, q_type, q_order = row[0], row[2], row[3], row[6], row[9]
        
        if quiz_id in quizzes_map:
            # map types: true_false, single_choice, multiple_choice => single, multiple
            mapped_type = 'single'
            if q_type == 'multiple_choice': mapped_type = 'multiple'
            
            question, _ = Question.objects.get_or_create(quiz=quizzes_map[quiz_id], text=title, defaults={
                'question_type': mapped_type,
                'order': q_order if q_order else 0
            })
            questions_map[q_id] = question
            
    # servimectutor_quiz_question_answers
    # ID=0, question_id=1, title=3, is_correct=4, order=9
    for row in sql_insert_generator(SQL_FILE_PATH, "servimectutor_quiz_question_answers"):
        if len(row) < 10: continue
        a_id, q_id, title, is_correct = row[0], row[1], row[3], row[4]
        
        if q_id in questions_map:
            Answer.objects.get_or_create(question=questions_map[q_id], text=title, defaults={
                'is_correct': bool(is_correct)
            })

    print("Migration Complete.")

if __name__ == '__main__':
    run_migration()
