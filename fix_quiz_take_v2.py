
import os

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\quizzes\templates\quizzes\quiz_take.html'

content = r"""{% extends 'base.html' %}
{% load static %}

{% block content %}
<style>
    /* ============================================= */
    /*  QUIZ ENGINE — Dark Theme (Tutor LMS Style)   */
    /* ============================================= */

    /* Layout adjustments for sidebar integration */
    .quiz-layout-wrapper {
        min-height: 100vh;
    }

    .quiz-content-area {
        background-color: #fff;
        min-height: 100vh;
        display: flex;
        flex-direction: column;
    }

    .quiz-container {
        max-width: 900px;
        margin: 40px auto;
        background: #fff;
        border-radius: 12px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
        overflow: hidden;
        flex-grow: 1;
        width: 100%;
    }

    /* Header */
    .quiz-header {
        background: #1a1a2e;
        color: #fff;
        padding: 18px 30px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .quiz-header h5 {
        margin: 0;
        font-weight: 600;
        font-size: 1.1rem;
    }

    /* Timer */
    .quiz-timer {
        display: flex;
        align-items: center;
        gap: 8px;
        font-family: 'JetBrains Mono', 'Courier New', monospace;
        font-size: 1.1rem;
        padding: 6px 14px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 8px;
    }

    .quiz-timer.warning {
        color: #ff6b6b;
        animation: pulse-timer 1s infinite;
    }

    @keyframes pulse-timer {

        0%,
        100% {
            opacity: 1;
        }

        50% {
            opacity: 0.5;
        }
    }

    /* Body */
    .quiz-body {
        padding: 40px;
    }

    /* ========= MENU ========= */
    .quiz-meta-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 30px;
        padding-bottom: 16px;
        border-bottom: 2px solid #f0f0f0;
    }

    .question-counter {
        font-weight: 600;
        color: #1a1a2e;
        font-size: 0.95rem;
    }

    .question-counter span {
        color: #6c757d;
    }

    /* Progress */
    .progress-bar-bg {
        width: 100%;
        height: 6px;
        background: #e9ecef;
        border-radius: 3px;
        overflow: hidden;
        margin-bottom: 30px;
    }

    .progress-bar-fill {
        height: 100%;
        background: linear-gradient(90deg, #1a1a2e, #16213e);
        width: 0%;
        transition: width 0.4s ease;
        border-radius: 3px;
    }

    /* Question Title */
    .question-text {
        font-size: 1.3rem;
        font-weight: 600;
        margin-bottom: 8px;
        color: #1a1a2e;
        line-height: 1.5;
    }

    .question-desc {
        color: #888;
        font-size: 0.9rem;
        margin-bottom: 24px;
    }

    .question-points {
        display: inline-block;
        background: #e9ecef;
        padding: 3px 10px;
        border-radius: 4px;
        font-size: 0.75rem;
        color: #555;
        margin-bottom: 20px;
    }

    /* ========= ANSWER OPTIONS ========= */
    .answers-list {
        margin-top: 10px;
    }

    .answer-option {
        margin-bottom: 12px;
    }

    .answer-option input[type="radio"],
    .answer-option input[type="checkbox"] {
        display: none;
    }

    .answer-label {
        display: flex;
        align-items: center;
        padding: 14px 18px;
        border: 2px solid #e9ecef;
        border-radius: 10px;
        cursor: pointer;
        transition: all 0.2s ease;
        background: #fff;
    }

    .answer-label:hover {
        background: #fafbfc;
        border-color: #c5c7ca;
    }

    .answer-option input:checked+.answer-label {
        border-color: #1a1a2e;
        background: #f0f1f5;
    }

    /* Markers */
    .answer-marker {
        width: 22px;
        height: 22px;
        min-width: 22px;
        border: 2px solid #ccc;
        margin-right: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: all 0.2s;
        border-radius: 50%;
    }

    .answer-option input[type="checkbox"]+.answer-label .answer-marker {
        border-radius: 5px;
    }

    .answer-option input:checked+.answer-label .answer-marker {
        background: #1a1a2e;
        border-color: #1a1a2e;
    }

    .answer-marker::after {
        content: '';
        width: 8px;
        height: 8px;
        background: #fff;
        opacity: 0;
        transition: opacity 0.2s;
        border-radius: 50%;
    }

    .answer-option input[type="checkbox"]+.answer-label .answer-marker::after {
        border-radius: 2px;
    }

    .answer-option input:checked+.answer-label .answer-marker::after {
        opacity: 1;
    }

    /* Text Inputs */
    .text-answer-input {
        width: 100%;
        padding: 12px 16px;
        border: 2px solid #e9ecef;
        border-radius: 10px;
        font-size: 1rem;
        transition: border-color 0.2s;
        resize: vertical;
        font-family: inherit;
    }

    .text-answer-input:focus {
        outline: none;
        border-color: #1a1a2e;
    }

    .text-answer-input.short {
        min-height: 80px;
    }

    .text-answer-input.open {
        min-height: 150px;
    }

    /* Fill in Blank */
    .fill-blank-container {
        font-size: 1.1rem;
        line-height: 2.2;
        color: #333;
    }

    .fill-blank-input {
        display: inline-block;
        width: 150px;
        padding: 4px 10px;
        border: none;
        border-bottom: 2px solid #1a1a2e;
        background: #f8f9fa;
        font-size: 1rem;
        text-align: center;
        margin: 0 4px;
    }

    .fill-blank-input:focus {
        outline: none;
        border-bottom-color: #e94560;
        background: #fff;
    }

    /* ========= NAVIGATION BUTTONS ========= */
    .quiz-nav-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 40px;
        padding-top: 20px;
        border-top: 2px solid #f0f0f0;
    }

    .btn-quiz {
        padding: 10px 24px;
        border-radius: 8px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.2s;
        border: 2px solid transparent;
        font-size: 0.95rem;
        display: inline-flex;
        align-items: center;
        gap: 8px;
        /* Proper spacing between text and icon */
        justify-content: center;
    }

    .btn-quiz-primary {
        background: #1a1a2e;
        color: #fff;
        border-color: #1a1a2e;
    }

    .btn-quiz-primary:hover {
        background: #16213e;
        box-shadow: 0 4px 12px rgba(26, 26, 46, 0.3);
    }

    .btn-quiz-primary:disabled {
        background: #b0b3b8;
        border-color: #b0b3b8;
        cursor: not-allowed;
        box-shadow: none;
    }

    .btn-quiz-outline {
        background: transparent;
        color: #1a1a2e;
        border-color: #1a1a2e;
    }

    .btn-quiz-outline:hover {
        background: #f0f1f5;
    }

    .btn-quiz-ghost {
        background: transparent;
        color: #999;
        border: none;
    }

    .btn-quiz-ghost:hover {
        color: #666;
    }

    /* Type Badge */
    .type-badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 12px;
    }

    .type-badge.radio {
        background: #e3f2fd;
        color: #1565c0;
    }

    .type-badge.checkbox {
        background: #fce4ec;
        color: #c62828;
    }
</style>

<div class="container-fluid quiz-layout-wrapper">
    <div class="row">
        <!-- Sidebar -->
        {% include 'courses/partials/sidebar.html' %}

        <!-- Content Content -->
        <div class="col-md-9 p-0 bg-white quiz-content-area">

            <!-- Top Bar (Navigation Back) -->
            <div class="d-flex justify-content-between align-items-center p-3 bg-dark text-white">
                <a href="{% if current_lesson %}{% url 'courses:lesson_detail' course.slug current_lesson.id %}{% else %}{% url 'courses:detail' course.slug %}{% endif %}"
                    class="text-white text-decoration-none">
                    <i class="fas fa-arrow-left"></i> Volver a la Lección
                </a>
                <h6 class="m-0 d-none d-sm-block">{{ quiz.title }}</h6>
                <div class="d-flex align-items-center gap-3">
                    <span class="badge bg-primary">
                        {{ user_progress|default:0 }}% Completado
                    </span>
                </div>
            </div>

            <div class="container">
                <div class="quiz-container">
                    <!-- Quiz Header -->
                    <div class="quiz-header">
                        <div>
                            <h5>{{ quiz.title }}</h5>
                            <small style="opacity:0.8; font-size:0.85rem;">Intento #{{ attempt_count|add:"1" }}</small>
                        </div>

                        <!-- Timer -->
                        <div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none"{% endif %}>
                            <i class="fas fa-clock"></i>
                            <span id="timer-display">00:00</span>
                        </div>
                    </div>

                    <!-- Quiz Body -->
                    <div class="quiz-body">
                        <form id="quiz-form" method="POST" action="">
                            {% csrf_token %}

                            <div id="quiz-app">
                                <!-- Question Screen -->
                                <div id="question-screen">
                                    <div class="progress-bar-bg">
                                        <div class="progress-bar-fill" id="progress-fill"></div>
                                    </div>

                                    <div class="quiz-meta-bar">
                                        <div class="question-counter">
                                            Pregunta <span id="current-q-num">1</span> de <span
                                                id="total-q-num">10</span>
                                        </div>
                                        <div class="type-badge" id="q-type-badge">Selección Única</div>
                                    </div>

                                    <div id="question-container">
                                        <!-- Dynamic Question Content -->
                                    </div>

                                    <div class="quiz-nav-footer">
                                        <button type="button" class="btn-quiz btn-quiz-outline" id="btn-prev">
                                            <i class="fas fa-arrow-left"></i> Anterior
                                        </button>

                                        <button type="button" class="btn-quiz btn-quiz-ghost" id="btn-skip">
                                            Omitir
                                        </button>

                                        <button type="button" class="btn-quiz btn-quiz-primary" id="btn-next">
                                            Guardar y Siguiente <i class="fas fa-arrow-right"></i>
                                        </button>

                                        <button type="button" class="btn-quiz btn-quiz-primary" id="btn-submit"
                                            style="display:none;">
                                            <i class="fas fa-check"></i> Terminar Cuestionario
                                        </button>
                                    </div>
                                </div>
                            </div>

                        </form>
                    </div>
                </div>
            </div>

        </div>
    </div>
</div>

{% endblock %}

{% block extra_js %}
<script>
    document.addEventListener('DOMContentLoaded', () => {

        // Quiz Data
        const questions = {{ questions_json|safe }};

        const config = {
            timeLimitInfo: {{ quiz.time_limit|default:0 }}, // minutes
            randomize: {{ quiz.randomize_questions|yesno:"true,false" }},
            layout: '{{ quiz.question_layout }}'
        };

        // State
        let currentQuestionIndex = 0;
        let userAnswers = {}; // { qId: { type: 'single', value: 123 } }
        let timerInterval = null;
        let timeRemaining = config.timeLimitInfo * 60; // seconds

        // Elements
        const el = {
            questionScreen: document.getElementById('question-screen'),
            questionContainer: document.getElementById('question-container'),
            qTypeBadge: document.getElementById('q-type-badge'),
            currentQNum: document.getElementById('current-q-num'),
            totalQNum: document.getElementById('total-q-num'),
            progressFill: document.getElementById('progress-fill'),
            timerDisplay: document.getElementById('timer-display'),
            quizTimer: document.getElementById('quiz-timer'),
            btnPrev: document.getElementById('btn-prev'),
            btnNext: document.getElementById('btn-next'),
            btnSkip: document.getElementById('btn-skip'),
            btnSubmit: document.getElementById('btn-submit'),
            form: document.getElementById('quiz-form')
        };

        const QuizEngine = {
            init() {
                el.totalQNum.innerText = questions.length;

                // Auto-start quiz immediately
                this.startQuiz();

                // Event Listeners
                el.btnNext.addEventListener('click', () => this.nextQuestion());
                el.btnPrev.addEventListener('click', () => this.prevQuestion());
                el.btnSkip.addEventListener('click', () => this.skipQuestion());
                el.btnSubmit.addEventListener('click', () => this.submitQuiz());

                // Prevent accidentally leaving
                window.onbeforeunload = function () {
                    return "Tienes un cuestionario en progreso. ¿Seguro que quieres salir?";
                };

                el.form.addEventListener('submit', () => {
                    window.onbeforeunload = null;
                });
            },

            startQuiz() {
                if (config.timeLimitInfo > 0) {
                    this.startTimer();
                }
                this.loadQuestion(0);
            },

            startTimer() {
                this.updateTimerDisplay();
                timerInterval = setInterval(() => {
                    timeRemaining--;
                    this.updateTimerDisplay();
                    if (timeRemaining <= 0) {
                        clearInterval(timerInterval);
                        Swal.fire({
                            icon: 'info',
                            title: '¡Tiempo agotado!',
                            text: 'El cuestionario se enviará automáticamente.',
                            timer: 3000,
                            showConfirmButton: false
                        });
                        this.submitQuiz();
                    }
                    if (timeRemaining <= 60) {
                        el.quizTimer.classList.add('warning');
                    }
                }, 1000);
            },

            updateTimerDisplay() {
                const m = Math.floor(timeRemaining / 60);
                const s = timeRemaining % 60;
                el.timerDisplay.innerText = `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
            },

            loadQuestion(index) {
                currentQuestionIndex = index;
                const q = questions[index];

                // Render content
                this.renderQuestionHTML(q);

                // Update specific UI
                el.currentQNum.innerText = index + 1;
                const progress = ((index) / questions.length) * 100;
                el.progressFill.style.width = `${progress}%`;

                // Update type badge
                const typeLabels = {
                    'single': 'Selección Única',
                    'multiple': 'Selección Múltiple',
                    'true_false': 'Verdadero o Falso',
                    'fill_in_the_blank': 'Completar Espacio',
                    'short_answer': 'Respuesta Corta',
                };
                el.qTypeBadge.innerText = typeLabels[q.question_type] || 'Pregunta';
                el.qTypeBadge.className = 'type-badge ' + (q.question_type === 'multiple' ? 'checkbox' : 'radio');

                this.updateButtons();
            },

            renderQuestionHTML(q) {
                let html = `
                    <div class="question-text">${q.text}</div>
                `;

                if (q.description) {
                    html += `<div class="question-desc">${q.description}</div>`;
                }

                html += `<div class="question-points">${q.points} Punto${q.points !== 1 ? 's' : ''}</div>`;

                // Render Answers based on type
                if (['single', 'multiple', 'true_false'].includes(q.question_type)) {
                    html += `<div class="answers-list">`;
                    const inputType = q.question_type === 'multiple' ? 'checkbox' : 'radio';

                    q.answers.forEach(ans => {
                        const isChecked = this.isAnswerSelected(q.id, ans.id);
                        html += `
                            <div class="answer-option">
                                <input type="${inputType}" 
                                    name="question_${q.id}" 
                                    id="ans_${ans.id}" 
                                    value="${ans.id}"
                                    ${isChecked ? 'checked' : ''}
                                    onchange="QuizEngine.saveAnswer(${q.id}, '${q.question_type}')">
                                <label class="answer-label" for="ans_${ans.id}">
                                    <div class="answer-marker"></div>
                                    <span class="answer-text">${ans.text}</span>
                                </label>
                            </div>
                        `;
                    });
                    html += `</div>`;
                } else if (q.question_type === 'fill_in_the_blank') {
                    // Replace blanks or show input
                    // Simple styling: just an input box
                    const val = this.getAnswerValue(q.id) || '';
                    html += `
                        <div class="mt-3">
                            <input type="text" class="text-answer-input" 
                                name="question_${q.id}" 
                                placeholder="Escribe tu respuesta aquí..."
                                value="${val}"
                                onchange="QuizEngine.saveAnswer(${q.id}, '${q.question_type}', this.value)">
                        </div>
                    `;
                } else if (['short_answer', 'open_ended'].includes(q.question_type)) {
                    const val = this.getAnswerValue(q.id) || '';
                    const isLong = q.question_type === 'open_ended';
                    html += `
                        <div class="mt-3">
                            <textarea class="text-answer-input ${isLong ? 'open' : 'short'}" 
                                name="question_${q.id}" 
                                placeholder="Escribe tu respuesta aquí..."
                                onchange="QuizEngine.saveAnswer(${q.id}, '${q.question_type}', this.value)">${val}</textarea>
                        </div>
                    `;
                }

                el.questionContainer.innerHTML = html;
            },

            isAnswerSelected(qId, ansId) {
                if (!userAnswers[qId]) return false;
                if (Array.isArray(userAnswers[qId].value)) {
                    return userAnswers[qId].value.includes(ansId.toString());
                }
                return userAnswers[qId].value == ansId;
            },

            getAnswerValue(qId) {
                if (!userAnswers[qId]) return '';
                return userAnswers[qId].value;
            },

            saveAnswer(qId, type, value) {
                if (!userAnswers[qId]) userAnswers[qId] = { type };

                if (type === 'multiple') {
                    // Get all checked checkboxes for this question
                    const checkboxes = document.querySelectorAll(`input[name="question_${qId}"]:checked`);
                    const values = Array.from(checkboxes).map(cb => cb.value);
                    userAnswers[qId].value = values;
                } else if (['single', 'true_false'].includes(type)) {
                    // Get selected radio
                    const radio = document.querySelector(`input[name="question_${qId}"]:checked`);
                    if (radio) userAnswers[qId].value = radio.value;
                } else {
                    // Text types
                    userAnswers[qId].value = value;
                }

                this.updateButtons();
            },

            hasAnswered(index) {
                const q = questions[index];
                const ans = userAnswers[q.id];
                if (!ans) return false;
                if (Array.isArray(ans.value)) return ans.value.length > 0;
                return !!ans.value;
            },

            updateButtons() {
                // Prev
                el.btnPrev.style.display = currentQuestionIndex === 0 ? 'none' : 'inline-flex';

                // Next/Submit logic
                const isLast = currentQuestionIndex === questions.length - 1;
                const answered = this.hasAnswered(currentQuestionIndex);

                if (isLast) {
                    el.btnNext.style.display = 'none';
                    el.btnSubmit.style.display = 'inline-flex';
                } else {
                    el.btnNext.style.display = 'inline-flex';
                    el.btnSubmit.style.display = 'none';

                    // "Skip" button handling
                    el.btnSkip.style.display = answered ? 'none' : 'inline-flex';
                }

                if (answered) {
                    el.btnNext.innerHTML = 'Guardar y Siguiente <i class="fas fa-arrow-right"></i>';
                    el.btnNext.disabled = false;
                } else {
                    el.btnNext.disabled = true;
                }
            },

            nextQuestion() {
                if (currentQuestionIndex < questions.length - 1) {
                    this.loadQuestion(currentQuestionIndex + 1);
                }
            },

            prevQuestion() {
                if (currentQuestionIndex > 0) {
                    this.loadQuestion(currentQuestionIndex - 1);
                }
            },

            skipQuestion() {
                // Explicitly clear answer if any? No, skip just moves on.
                if (currentQuestionIndex < questions.length - 1) {
                    this.loadQuestion(currentQuestionIndex + 1);
                }
            },

            submitQuiz() {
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
        };

        // Expose to global for onchange handlers
        window.QuizEngine = QuizEngine;

        // Init
        // Intercept internal navigation to show custom modal instead of browser dialog
        document.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', function(e) {
                // Only if onbeforeunload is active (quiz in progress) and link is navigational
                if (window.onbeforeunload && this.href && !this.href.startsWith('javascript') && !this.href.includes('#')) {
                    e.preventDefault();
                    const target = this.href;
                    Swal.fire({
                        title: '¿Salir del cuestionario?',
                        text: "Si sales ahora, se perderá tu progreso.",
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
                    });
                }
            });
        });

        QuizEngine.init();
    });
</script>
{% endblock %}"""

try:
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully wrote quiz_take.html")
except Exception as e:
    print(f"Error writing file: {e}")
