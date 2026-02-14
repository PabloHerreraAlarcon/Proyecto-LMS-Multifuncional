
import os

path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\courses\templates\courses\course_builder.html'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Target block for initQuestionEditor
old_block = """            initQuestionEditor(index, content) {
                const editorId = `question-editor-${index}`;
                // Small cleanup first
                if (tinymce.get(editorId)) {
                    tinymce.remove(`#${editorId}`);
                }

                tinymce.init({
                    selector: `#${editorId}`,
                    language: 'es',
                    language_url: 'https://cdn.jsdelivr.net/npm/tinymce-i18n@26.2.9/langs/es.js',
                    height: 300,
                    menubar: false,
                    toolbar_mode: 'wrap',
                    help_accessibility: false,
                    plugins: [
                        'advlist', 'autolink', 'lists', 'link', 'image', 'charmap', 'preview',
                        'anchor', 'searchreplace', 'visualblocks', 'code', 'fullscreen',
                        'insertdatetime', 'media', 'table', 'code', 'help', 'wordcount'
                    ],
                    toolbar: [
                        'undo redo | blocks fontfamily fontsize | bold italic underline strikethrough | alignleft aligncenter alignright alignjustify',
                        'bullist numlist outdent indent | removeformat | image media link | help'
                    ],
                    promotion: false,
                    content_style: 'body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; font-size: 14px }',
                    paste_data_images: true,
                    setup: (editor) => {
                        editor.on('init', () => {
                            editor.setContent(content || '');
                        });
                        editor.on('Change KeyUp', () => {
                            if (this.quizData.questions[index]) {
                                this.quizData.questions[index].description = editor.getContent();
                            }
                        });
                    }
                });
            },"""

new_block = """            initQuestionEditor(index, content) {
                const editorId = `question-editor-${index}`;
                // Cleanup existing instance by ID
                const existing = tinymce.get(editorId);
                if (existing) {
                    existing.remove();
                }

                tinymce.init({
                    selector: `#${editorId}`,
                    language: 'es',
                    language_url: 'https://cdn.jsdelivr.net/npm/tinymce-i18n@26.2.9/langs/es.js',
                    height: 300,
                    menubar: false,
                    toolbar_mode: 'wrap',
                    help_accessibility: false,
                    plugins: [
                        'advlist', 'autolink', 'lists', 'link', 'image', 'charmap', 'preview',
                        'anchor', 'searchreplace', 'visualblocks', 'code', 'fullscreen',
                        'insertdatetime', 'media', 'table', 'code', 'help', 'wordcount'
                    ],
                    toolbar: [
                        'undo redo | blocks fontfamily fontsize | bold italic underline strikethrough | alignleft aligncenter alignright alignjustify',
                        'bullist numlist outdent indent | removeformat | image media link | help'
                    ],
                    promotion: false,
                    content_style: 'body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; font-size: 14px }',
                    paste_data_images: true,
                    setup: (editor) => {
                        editor.on('init', () => {
                            editor.setContent(content || '');
                        });
                        editor.on('Change KeyUp', () => {
                            if (this.quizData.questions && this.quizData.questions[index]) {
                                this.quizData.questions[index].description = editor.getContent();
                            }
                        });
                    }
                });
            },"""

if old_block in content:
    new_content = content.replace(old_block, new_block)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("SUCCESS: initQuestionEditor updated.")
else:
    # Look for simpler match if exact fails
    if 'const editorId = `question-editor-${index}`;' in content:
         print("FAILURE: Block structure mismatch, but editorId found.")
    else:
         print("FAILURE: Block not found.")
