import re
import os

sql_path = r"c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\backup-2.11.2026_13-47-34_servimecsa\mysql\servimecsa_intranetbd.sql"

def analyze_sql(path):
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return

    post_types = {}
    h5p_count = 0
    
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            # Check for H5P inserts
            if "INSERT INTO `servimech5p_contents`" in line:
                h5p_count += line.count("),(") + 1
            
    
    print("\n--- Hierarchy Verification ---")
    
    # Store minimal data to reconstruct hierarchy in memory for verification
    # ID -> {type, parent, title}
    posts = {}
    
    # Regex to capture: ID, date, ... post_content, post_title, ..., post_status, ..., post_parent, ..., post_type
    # This is getting complicated to regex. Let's use a simpler heuristic.
    # We will look for the pattern: (ID, ..., 'post_type') keys.
    # Actually, standard WP INSERT is: 
    # (ID, post_author, post_date, post_date_gmt, post_content, post_title, post_excerpt, post_status, comment_status, ping_status, post_password, post_name, to_ping, pinged, post_modified, post_modified_gmt, post_content_filtered, post_parent, guid, menu_order, post_type, post_mime_type, comment_count)
    
    # Let's try to extract ID, Title, Parent, Type using a split on "," but respecting quotes is hard.
    # We will just look for "VALUES" blocks and process them.
    
    # Improved regex for values. 
    # Assuming standard WP schema order for these important fields:
    # ID is 1st.
    # post_parent is 18th? No, let's just find where 'courses', 'topics', 'lesson' are and assume the integer before the last string is post_parent? No, risky.
    
    # Let's try to find lines with specific post types and manually Inspect them by printing a few samples
    
    samples = { 'courses': [], 'topics': [], 'lesson': [] }
    

    print("\n--- Schema Verification ---")
    
    target_tables = ['servimectutor_quiz_questions', 'servimectutor_quiz_question_answers']
    capture = False
    buffer = []
    
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if any(f"CREATE TABLE `{t}`" in line for t in target_tables):
                capture = True
                buffer.append(line)
                continue
            
            if capture:
                buffer.append(line)
                if ";" in line:
                    capture = False
                    print("".join(buffer))
                    buffer = []
                # Naive split by string boundaries
                # This works if content doesn't contain the split sequence
                # We will just print the first 2 lines of each type to inspect visually in the tool output
                # and then I will hardcode the parser based on that.
                
                for t in ['courses', 'topics', 'lesson']:
                    if f"'{t}'" in line:
                        # Extract the values content (...)
                        matches = re.findall(r"\((.+?)\)", line)
                        for m in matches:
                            if f"'{t}'" in m:
                                if len(samples[t]) < 2:
                                    samples[t].append(m)

    for t, items in samples.items():
        print(f"\nType: {t}")
        for item in items:
            # excessive length truncation
            print(f"  Data: {item[:200]} ... {item[-200:]}")

if __name__ == "__main__":
    analyze_sql(sql_path)
