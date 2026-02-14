
import os

path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\quizzes\templates\quizzes\quiz_take.html'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update submitQuiz definition to support 'force' parameter
old_submit = """            submitQuiz() {
                Swal.fire({
                    title: '¿Finalizar cuestionario?',
                    text: "¿Estás seguro de que deseas enviar tus respuestas ahora?",
                    icon: 'question',
                    showCancelButton: true,
                    confirmButtonColor: '#1a1a2e',
                    cancelButtonColor: '#d33',
                    confirmButtonText: 'Sí, finalizar',
                    cancelButtonText: 'Cancelar'
                }).then((result) => {
                    if (result.isConfirmed) {
                        // Disable the native check before submitting
                        window.onbeforeunload = null;

                        // Inject all answers as hidden inputs before submitting
                        const tempContainer = document.createElement('div');

                        for (const [qId, data] of Object.entries(userAnswers)) {
                            const val = data.value;
                            const name = `question_${qId}`;

                            if (Array.isArray(val)) {
                                // Multiple choice
                                val.forEach(v => {
                                    const input = document.createElement('input');
                                    input.type = 'hidden';
                                    input.name = name;
                                    input.value = v;
                                    tempContainer.appendChild(input);
                                });
                            } else {
                                // Single value
                                const input = document.createElement('input');
                                input.type = 'hidden';
                                input.name = name;
                                input.value = val;
                                tempContainer.appendChild(input);
                            }
                        }

                        el.form.appendChild(tempContainer);
                        el.form.submit();
                    }
                });
            }"""

new_submit = """            submitQuiz(force = false) {
                const performSubmit = () => {
                    // Disable the native check before submitting
                    window.onbeforeunload = null;

                    // Inject all answers as hidden inputs before submitting
                    const tempContainer = document.createElement('div');

                    for (const [qId, data] of Object.entries(userAnswers)) {
                        const val = data.value;
                        const name = `question_${qId}`;

                        if (Array.isArray(val)) {
                            // Multiple choice
                            val.forEach(v => {
                                const input = document.createElement('input');
                                input.type = 'hidden';
                                input.name = name;
                                input.value = v;
                                tempContainer.appendChild(input);
                            });
                        } else {
                            // Single value
                            const input = document.createElement('input');
                            input.type = 'hidden';
                            input.name = name;
                            input.value = val;
                            tempContainer.appendChild(input);
                        }
                    }

                    el.form.appendChild(tempContainer);
                    el.form.submit();
                };

                if (force) {
                    performSubmit();
                } else {
                    Swal.fire({
                        title: '¿Finalizar cuestionario?',
                        text: "¿Estás seguro de que deseas enviar tus respuestas ahora?",
                        icon: 'question',
                        showCancelButton: true,
                        confirmButtonColor: '#1a1a2e',
                        cancelButtonColor: '#d33',
                        confirmButtonText: 'Sí, finalizar',
                        cancelButtonText: 'Cancelar'
                    }).then((result) => {
                        if (result.isConfirmed) {
                            performSubmit();
                        }
                    });
                }
            }"""

# 2. Update Link Interceptor to trigger submission
old_interceptor_inner = """                    Swal.fire({
                        title: '¡Atención!',
                        text: "Si sales ahora, tu intento se cerrará y se marcará como finalizado. ¿Estás seguro?",
                        icon: 'warning',
                        showCancelButton: true,
                        confirmButtonColor: '#d33',
                        cancelButtonColor: '#3085d6',
                        confirmButtonText: 'Sí, salir',
                        cancelButtonText: 'Cancelar'
                    }).then((result) => {
                        if (result.isConfirmed) {
                            // Disable the native check
                            window.onbeforeunload = null;
                            // Navigate
                            window.location.href = target;
                        }
                    });"""

new_interceptor_inner = """                    Swal.fire({
                        title: '¡Atención!',
                        text: "Si sales ahora, tu intento se cerrará y se marcará como finalizado. ¿Estás seguro?",
                        icon: 'warning',
                        showCancelButton: true,
                        confirmButtonColor: '#d33',
                        cancelButtonColor: '#3085d6',
                        confirmButtonText: 'Sí, finalizar y salir',
                        cancelButtonText: 'Cancelar'
                    }).then((result) => {
                        if (result.isConfirmed) {
                            // Trigger full submission to record the attempt as finished
                            QuizEngine.submitQuiz(true);
                        }
                    });"""

changed = False
if old_submit in content:
    content = content.replace(old_submit, new_submit)
    changed = True
    print("SUCCESS: submitQuiz updated.")
else:
    # Try with a bit more fuzzy whitespace if needed
    print("FAILURE: submitQuiz block not found. Checking exact snippet...")
    start = content.find("submitQuiz() {")
    if start != -1:
         print(f"Snippet found: {repr(content[start:start+100])}")

if old_interceptor_inner in content:
    content = content.replace(old_interceptor_inner, new_interceptor_inner)
    changed = True
    print("SUCCESS: interceptor updated.")
else:
    print("FAILURE: interceptor block not found.")

if changed:
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("File saved successfully.")
else:
    print("No changes were applied.")
