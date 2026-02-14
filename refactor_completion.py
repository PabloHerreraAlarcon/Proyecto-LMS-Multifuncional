
import os

path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\courses\templates\courses\lesson_completion.html'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

new_script_content = """<script>
    // ===== LESSON COMPLETION FUNCTIONALITY =====
    document.addEventListener('DOMContentLoaded', () => {
        // Expose function globally for reuse (e.g., auto-completion on video end)
        window.toggleLessonCompletion = function (btn, overrideLessonId = null) {
            const completeBtn = btn || document.getElementById('complete-btn');
            if (!completeBtn && !overrideLessonId) return Promise.reject("No completion target");

            const lessonId = overrideLessonId || completeBtn.dataset.lessonId;
            const isCompleted = completeBtn ? (completeBtn.dataset.completed === 'true') : false;
            const nextLessonUrl = completeBtn ? completeBtn.dataset.nextLessonUrl : null;

            // Get CSRF token from cookie
            function getCookie(name) {
                let cookieValue = null;
                if (document.cookie && document.cookie !== '') {
                    const cookies = document.cookie.split(';');
                    for (let i = 0; i < cookies.length; i++) {
                        const cookie = cookies[i].trim();
                        if (cookie.substring(0, name.length + 1) === (name + '=')) {
                            cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                            break;
                        }
                    }
                }
                return cookieValue;
            }
            const csrftoken = getCookie('csrftoken');

            // Return promise for coordination
            return fetch(`/courses/lesson/${lessonId}/toggle-complete/`, {
                method: 'POST',
                headers: {
                    'X-CSRFToken': csrftoken,
                    'Content-Type': 'application/json',
                },
            })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        // Update button state if it exists
                        const newCompleted = data.completed;
                        if (completeBtn) {
                            completeBtn.dataset.completed = newCompleted;

                            if (newCompleted) {
                                completeBtn.classList.remove('btn-outline-light');
                                completeBtn.classList.add('btn-success');
                                const textEl = document.getElementById('complete-btn-text');
                                if (textEl) textEl.textContent = 'Completado';

                                // Navigate to next lesson if it exists
                                if (nextLessonUrl) {
                                    setTimeout(() => {
                                        window.location.href = nextLessonUrl;
                                    }, 1000); // 1s delay for visual feedback
                                }
                            } else {
                                completeBtn.classList.remove('btn-success');
                                completeBtn.classList.add('btn-outline-light');
                                const textEl = document.getElementById('complete-btn-text');
                                if (textEl) textEl.textContent = 'Marcar como Completado';
                            }
                        }

                        // Update progress percentage
                        const progressBadge = document.getElementById('course-progress-badge');
                        if (progressBadge) {
                            progressBadge.textContent = `${data.course_progress}% Completado`;
                        }

                        // Update sidebar progress
                        const sidebarProgressBar = document.getElementById('sidebar-progress-bar');
                        const sidebarProgressText = document.getElementById('sidebar-progress-text');
                        if (sidebarProgressBar) {
                            sidebarProgressBar.style.width = `${data.course_progress}%`;
                            sidebarProgressBar.setAttribute('aria-valuenow', data.course_progress);
                        }
                        if (sidebarProgressText) {
                            sidebarProgressText.textContent = `Tu progreso: ${data.course_progress}%`;
                        }

                        // Update sidebar lesson icon
                        const lessonLink = document.querySelector(`a.lesson-item[data-lesson-id="${lessonId}"]`);
                        if (lessonLink) {
                            const lessonCheck = lessonLink.querySelector('.lesson-check');
                            if (lessonCheck) {
                                if (newCompleted) {
                                    lessonCheck.classList.remove('far', 'fa-circle', 'text-muted');
                                    lessonCheck.classList.add('fas', 'fa-check-circle', 'text-success');
                                } else {
                                    lessonCheck.classList.remove('fas', 'fa-check-circle', 'text-success');
                                    lessonCheck.classList.add('far', 'fa-circle', 'text-muted');
                                }
                            }
                        }
                        return data;
                    } else {
                        throw new Error(data.error || "Failed to toggle");
                    }
                })
                .catch(error => {
                    console.error('Error:', error);
                    // Only show SweetAlert if it's a manual click or a critical error
                    if (btn) {
                        Swal.fire({
                            icon: 'error',
                            title: 'Error',
                            text: 'Hubo un error al actualizar el progreso. Por favor intenta de nuevo.'
                        });
                    }
                    throw error;
                });
        };

        const completeBtn = document.getElementById('complete-btn');
        if (completeBtn) {
            completeBtn.addEventListener('click', function () {
                window.toggleLessonCompletion(this);
            });
        }
    });
</script>"""

# Find the end of the script tag and replace everything before it with the new content
end_script_marker = "</script>"
start_style_marker = "<style>"

# We'll replace everything from <script> up to </script>
script_start = content.find("<script>")
script_end = content.find(end_script_marker) + len(end_script_marker)

if script_start != -1 and script_end != -1:
    new_content = content[:script_start] + new_script_content + content[script_end:]
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("SUCCESS: lesson_completion.html refactored.")
else:
    print("FAILURE: Script tags not found.")
