import os
import re
import django
import sys
import phpserialize

# Setup Django Environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Lesson

SQL_FILE_PATH = r"c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\backup-2.11.2026_13-47-34_servimecsa\mysql\servimecsa_intranetbd.sql"

def parse_sql_row(row_str):
    """Parses a single SQL value row"""
    values = []
    current_val = []
    in_string = False
    escape = False
    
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
        
    commit_val()
    return values

def sql_insert_generator(path, table_name):
    """Yields parsed rows for a specific table"""
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if f"INSERT INTO `{table_name}`" in line:
                start_idx = line.find("VALUES (")
                if start_idx == -1: continue
                
                content = line[start_idx+7:].strip()
                if content.endswith(";"): content = content[:-1]
                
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
                            row_str = "".join(current_row_chars)
                            yield parse_sql_row(row_str)
                            current_row_chars = []
                        continue
                    if paren_depth > 0 or in_string:
                        current_row_chars.append(char)
                    elif char == ',':
                        continue

def fix_video_urls():
    print("--- Fixing Video URLs from WordPress Backup ---")
    
    # 1. Index post meta
    print("Indexing post meta...")
    post_meta = {}
    for row in sql_insert_generator(SQL_FILE_PATH, "servimecpostmeta"):
        if len(row) < 4: continue
        pid, key, val = row[1], row[2], row[3]
        if pid not in post_meta: post_meta[pid] = {}
        post_meta[pid][key] = val
    
    print(f"Indexed meta for {len(post_meta)} posts")
    
    # 2. Get lesson posts with their IDs and titles
    print("Mapping WordPress lessons...")
    wp_lessons = {}  # title -> (wp_id, video_url)
    
    for row in sql_insert_generator(SQL_FILE_PATH, "servimecposts"):
        if len(row) < 21: continue
        p_type = row[20]
        
        if p_type == 'lesson':
            lid, title = row[0], row[5]
            video_url = ""
            
            if lid in post_meta and '_video' in post_meta[lid]:
                serialized = post_meta[lid]['_video']
                if serialized:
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
                    except:
                        # Fallback regex
                        match = re.search(r'source_external_url";s:\d+:"([^"]+)"', serialized)
                        if match:
                            video_url = match.group(1)
                        else:
                            match = re.search(r'source_youtube";s:\d+:"([^"]+)"', serialized)
                            if match:
                                video_url = match.group(1)
                            else:
                                match = re.search(r'src=\\"([^"]+)\\"', serialized)
                                if not match:
                                    match = re.search(r'src="([^"]+)"', serialized)
                                if match:
                                    video_url = match.group(1)
            
            if video_url:
                wp_lessons[title] = (lid, video_url)
    
    print(f"Found {len(wp_lessons)} WordPress lessons with videos")
    
    # 3. Update Django lessons
    print("\nUpdating Django lessons...")
    updated = 0
    not_found = 0
    already_correct = 0
    
    for lesson in Lesson.objects.filter(type='video'):
        if lesson.title in wp_lessons:
            wp_id, correct_url = wp_lessons[lesson.title]
            
            if lesson.video_url != correct_url:
                print(f"\n[{lesson.id}] {lesson.title}")
                print(f"  Current: {lesson.video_url}")
                print(f"  Correct: {correct_url}")
                lesson.video_url = correct_url
                lesson.save()
                updated += 1
            else:
                already_correct += 1
        else:
            not_found += 1
            print(f"\n[WARNING] No WordPress match for: {lesson.title}")
    
    print(f"\n--- Summary ---")
    print(f"Updated: {updated}")
    print(f"Already correct: {already_correct}")
    print(f"Not found in WordPress: {not_found}")
    print(f"Total processed: {Lesson.objects.filter(type='video').count()}")

if __name__ == '__main__':
    fix_video_urls()
