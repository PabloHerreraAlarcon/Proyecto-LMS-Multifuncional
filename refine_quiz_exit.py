
import os

path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\quizzes\templates\quizzes\quiz_take.html'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update onbeforeunload text
old_beforeunload = """                // Prevent accidentally leaving
                window.onbeforeunload = function () {
                    return "Tienes un cuestionario en progreso. ¿Seguro que quieres salir?";
                };"""
new_beforeunload = """                // Prevent accidentally leaving
                window.onbeforeunload = function () {
                    return "¡Atención! Si sales ahora, tu intento se cerrará y se marcará como finalizado. ¿Estás seguro?";
                };"""

# 2. Update link interceptor text
old_interceptor = """                    Swal.fire({
                        title: '¿Salir del cuestionario?',
                        text: "Si sales ahora, se perderá tu progreso.",
                        icon: 'warning',
                        showCancelButton: true,
                        confirmButtonColor: '#d33',
                        cancelButtonColor: '#3085d6',
                        confirmButtonText: 'Sí, salir',
                        cancelButtonText: 'Cancelar'
                    })"""
new_interceptor = """                    Swal.fire({
                        title: '¡Atención!',
                        text: "Si sales ahora, tu intento se cerrará y se marcará como finalizado. ¿Estás seguro?",
                        icon: 'warning',
                        showCancelButton: true,
                        confirmButtonColor: '#d33',
                        cancelButtonColor: '#3085d6',
                        confirmButtonText: 'Sí, salir',
                        cancelButtonText: 'Cancelar'
                    })"""

# 3. Update submitQuiz with confirmation
old_submit = """            submitQuiz() {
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
            }"""

new_submit = """            submitQuiz() {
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

changed = False
if old_beforeunload in content:
    content = content.replace(old_beforeunload, new_beforeunload)
    changed = True
    print("SUCCESS: onbeforeunload updated.")
else:
    print("FAILURE: onbeforeunload block not found.")

if old_interceptor in content:
    content = content.replace(old_interceptor, new_interceptor)
    changed = True
    print("SUCCESS: interceptor updated.")
else:
    print("FAILURE: interceptor block not found.")

if old_submit in content:
    content = content.replace(old_submit, new_submit)
    changed = True
    print("SUCCESS: submitQuiz updated.")
else:
    print("FAILURE: submitQuiz block not found.")

if changed:
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("File saved successfully.")
else:
    print("No changes made.")
