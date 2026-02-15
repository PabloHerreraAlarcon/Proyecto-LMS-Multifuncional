import os

file_path = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\partials\sidebar.html'

content = """<style>
    .lesson-item.active .text-muted {
        color: rgba(255, 255, 255, 0.8) !important;
    }
</style>
<div class="bg-white border-end vh-100 overflow-auto d-none d-md-block"
    style="position: sticky; top: 0; z-index: 100; width: 400px; min-width: 400px;">
    <div class="p-3">
        <h5>{{ course.title }}</h5>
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

                        <div class="me-2" style="width: 25px; text-align: center; font-size: 1.15rem; line-height: 1.2; margin-top: 0;">
                            {% if lesson.type == 'video' %}
                            <i class="fas fa-play-circle"></i>
                            {% elif lesson.type == 'quiz' %}
                            <i class="fas fa-question-circle"></i>
                            {% else %}
                            <i class="fas fa-file-alt"></i>
                            {% endif %}
                        </div>

                        <div class="flex-grow-1">
                            <div class="d-flex justify-content-between align-items-start">
                                <span class="lh-sm" style="font-size: 0.95rem;">{{ lesson.title }}</span>
                                {% if lesson.duration %}<span class="text-muted ms-2 text-nowrap" style="font-size: 0.75rem; margin-top: 0.2rem;">{{ lesson.duration }}</span>{% endif %}
                            </div>
                        </div>

                        <div class="ms-3" style="font-size: 1.15rem; line-height: 1.2; margin-top: 0;">
                            {% if lesson.is_locked %}
                            <i class="fas fa-lock text-muted" title="Bloqueado"></i>
                            {% elif lesson.is_completed_status %}
                            <i class="fas fa-check-circle text-success lesson-check"></i>
                            {% else %}
                            <i class="far fa-circle text-muted lesson-check"></i>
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

print("sidebar.html definitive fixed.")
