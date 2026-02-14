import re

SQL_FILE_PATH = r"c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\backup-2.11.2026_13-47-34_servimecsa\mysql\servimecsa_intranetbd.sql"

def parse_sql_row(row_str):
    # Minimal parser for debugging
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

def find_video_meta():
    print("Searching for _video meta for 26888...")
    with open(SQL_FILE_PATH, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if "INSERT INTO `servimecpostmeta`" in line:
                # Naive split for this specific debug
                # We know the ID is 26888
                if "26888" in line and "_video" in line:
                    # found the line, now parse specific row
                    # data format: (meta_id, post_id, key, value)
                    # We look for (..., 26888, '_video', ...)
                    
                    # Split by "),("
                    parts = line.split("),(")
                    for p in parts:
                        if "26888" in p and "_video" in p:
                            # Clean up start/end parens if needed
                            if not p.startswith("("): p = "(" + p
                            if not p.endswith(")"): p = p + ")"
                            
                            row = parse_sql_row(p)
                            # row indices: 0=mid, 1=pid, 2=key, 3=val
                            if len(row) >= 4 and str(row[1]) == '26888' and row[2] == '_video':
                                print(f"FOUND RAW VALUE:\n{row[3]}")
                                return

if __name__ == "__main__":
    find_video_meta()
