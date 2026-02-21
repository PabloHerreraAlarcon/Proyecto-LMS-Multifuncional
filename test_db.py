import sqlite3

def check():
    conn = sqlite3.connect('db.sqlite3')
    c = conn.cursor()
    c.execute("SELECT id, type, quiz_id FROM courses_lesson WHERE id=2740")
    lesson = c.fetchone()
    print("Lesson:", lesson)
    if lesson and lesson[2]:
        c.execute("SELECT id, slug, title FROM quizzes_quiz WHERE id=?", (lesson[2],))
        quiz = c.fetchone()
        print("Quiz:", quiz)
    conn.close()

if __name__ == '__main__':
    check()
