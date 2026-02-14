
import os
import re

path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\courses\templates\courses\course_builder.html'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern for the function definition in JS
pattern = re.compile(r'toggleEditQuestion\(index\) \{.*?\n\s+index = quizData\.questions\.length - 1;.*?\n\s+\}', re.DOTALL)
# Wait, my function doesn't have THAT line. 

# Let's use the exact text from view_file
target_pattern = r'            toggleEditQuestion\(index\) \{.*?\n\s+index\);\n\s+\}\n\s+\}'
# This matches the structure I saw: it ends with index); then } then }

# Actually, let's just find the function by name and replace the whole block until the next method
start_marker = "toggleEditQuestion(index) {"
end_marker = "onAnswerCorrectChange(q, a) {"

start_index = content.find(start_marker)
# We want the one that is the definition, usually preceded by spaces
while start_index != -1:
    if content[start_index-1] == ' ' or content[start_index-1] == '\t' or content[start_index-1] == '\n':
         break
    start_index = content.find(start_marker, start_index + 1)

if start_index != -1:
    end_index = content.find(end_marker, start_index)
    if end_index != -1:
        # Go back to the last closing brace and comma
        actual_end = content.rfind("},", start_index, end_index)
        if actual_end != -1:
            actual_end += 2 # Keep the },
            
            new_func = """toggleEditQuestion(index) {
                try {
                    if (this.editingQuestionIndex === index) {
                        // Closing current question
                        const editorId = `question-editor-${index}`;
                        const editor = tinymce.get(editorId);
                        if (editor) {
                            if (this.quizData.questions && this.quizData.questions[index]) {
                                this.quizData.questions[index].description = editor.getContent();
                            }
                            editor.remove();
                        }
                        this.editingQuestionIndex = null;
                    } else {
                        // If switching from another question, cleanup that one
                        if (this.editingQuestionIndex !== null) {
                            const prevId = `question-editor-${this.editingQuestionIndex}`;
                            const prevEditor = tinymce.get(prevId);
                            if (prevEditor) {
                                if (this.quizData.questions && this.quizData.questions[this.editingQuestionIndex]) {
                                    this.quizData.questions[this.editingQuestionIndex].description = prevEditor.getContent();
                                }
                                prevEditor.remove();
                            }
                        }
                        
                        this.editingQuestionIndex = index;
                        // Wait for Vue to render the textarea before initializing TinyMCE
                        this.$nextTick(() => {
                            if (this.quizData.questions && this.quizData.questions[index]) {
                                const q = this.quizData.questions[index];
                                this.initQuestionEditor(index, q.description);
                            }
                        });
                    }
                } catch (e) {
                    console.error("Error toggling question editor:", e);
                    this.editingQuestionIndex = index; // Fallback: show the form at least
                }
            },"""
            
            new_content = content[:start_index] + new_func + content[actual_end:]
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print("SUCCESS: Function replaced using markers.")
        else:
            print("FAILURE: Could not find closing brace.")
    else:
        print("FAILURE: Could not find end marker.")
else:
    print("FAILURE: Could not find function start.")
