import os

file_path = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\partials\sidebar.html'

# Refining sizing as requested:
# - Lesson/Status Icons: 1.1rem -> 1.0rem ("un poco más pequeños")
# - Course Title: h5 (1.25rem) -> 1.1rem ("un poco más pequeño")
# - Maintained structure: fa-fw, fixed width containers, 0.9rem text.

content = """<style>
    .lesson-item.active .text-muted {
        color: rgba(255, 255, 255, 0.8) !important;
    }
    /* Ensure icon container is rigid */
    .icon-container {
        width: 28px; 
        text-align: center; 
        display: flex; 
        justify-content: center;
        margin-top: 2px; /* Precision offset for 0.9rem text */
        flex-shrink: 0;
    }
    .lesson-icon {
        font-size: 1.0rem; /* Reduced from 1.1rem */
    }
</style>
<div class="bg-white border-end vh-100 overflow-auto d-none d-md-block"
    style="position: sticky; top: 0; z-index: 100; width: 400px; min-width: 400px;">
    <div class="p-3">
        <h5 style="font-size: 1.1rem; font-weight: 700;">{{ course.title }}</h5>
        <div class="progress mb-3" style="height: 5px;">
            <div class="progress-bar bg-success" role="progressbar" style="width: {{ user_progress|default:0 }}%;"
                aria-valuenow="{{ user_progress|default:0 }}" aria-valuemin="0" aria-valuemax="100"
                id="sidebar-progress-bar"></div>
        </div>
        <small class="text-muted" id="sidebar-progress-text">Tu progreso: {{ user_progress|default:0 }}%</small>
    </div>

    <div class="accordion" id="accordionSidebar">
        {% for module in modules %}
        <div class="accordion-item border-0 mb-1">
            <h2 class="accordion-header" id="headingSide{{ module.id }}">
                <button class="accordion-button {% if current_lesson.module.id != module.id %}collapsed{% endif %} py-2"
                    style="background-color: #f7f9fa; font-weight: 600; color: #333; font-size: 0.9rem;"
                    type="button" data-bs-toggle="collapse" data-bs-target="#collapseSide{{ module.id }}">
                    {{ module.title }}
                </button>
            </h2>
            <div id="collapseSide{{ module.id }}"
                class="accordion-collapse collapse {% if current_lesson.module.id == module.id %}show{% endif %}"
                data-bs-parent="#accordionSidebar">
                <div class="list-group list-group-flush">
                    {% for lesson in module.lessons.all %}
                    <a href="{% if not lesson.is_locked %}{% url 'courses:lesson_detail' course.slug lesson.id %}{% else %}#{% endif %}"
                        class="list-group-item list-group-item-action {% if current_lesson.id == lesson.id %}active{% endif %} border-0 d-flex align-items-start py-2 lesson-item {% if lesson.is_locked %}text-muted{% endif %}"
                        data-lesson-id="{{ lesson.id }}">

                        <div class="me-2 icon-container">
                            {% if lesson.type == 'video' %}
                            <i class="fas fa-play-circle fa-fw lesson-icon"></i>
                            {% elif lesson.type == 'quiz' %}
                            <i class="fas fa-question-circle fa-fw lesson-icon"></i>
                            {% else %}
                            <i class="fas fa-file-alt fa-fw lesson-icon"></i>
                            {% endif %}
                        </div>

                        <div class="flex-grow-1">
                            <div class="d-flex justify-content-between align-items-start">
                                <span class="lh-sm" style="font-size: 0.9rem;">{{ lesson.title }}</span>
                                {% if lesson.duration %}<span class="text-muted ms-2 text-nowrap" style="font-size: 0.75rem; margin-top: 2px;">{{ lesson.duration }}</span>{% endif %}
                            </div>
                        </div>

                        <div class="ms-2 icon-container">
                            {% if lesson.is_locked %}
                            <i class="fas fa-lock fa-fw text-muted lesson-icon" title="Bloqueado"></i>
                            {% elif lesson.is_completed_status %}
                            <i class="fas fa-check-circle fa-fw text-success lesson-icon"></i>
                            {% else %}
                            <i class="far fa-circle fa-fw text-muted lesson-icon"></i>
                            {% endif %}
                        </div>
                    </a>
                    {% endfor %}
                </div>
            </div>
        </div>
        {% endfor %}
    </div>
</div>
"""

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("sidebar.html sizing refined.")
