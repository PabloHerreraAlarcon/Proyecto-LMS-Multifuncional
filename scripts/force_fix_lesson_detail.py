import os

file_path = "c:\\Users\\pablo_f7q\\OneDrive\\OneDrive - INACAP\\Documentos\\Proyecto-LMS-Multifuncional\\courses\\templates\\courses\\lesson_detail.html"

content = """{% extends 'base.html' %}

{% block extra_css %}
<!-- Plyr / Presto Player Custom Styles -->
<link rel="stylesheet" href="/static/css/player.css">
<style>
    /* Custom layout for Tutor LMS style */
    :root {
        --course-nav-bg: {{ course.color_nav_bg|default:"#1f2937" }};
        --course-text: {{ course.color_text|default:"#ffffff" }};
        --course-accent: {{ course.color_accent|default:"#ef4444" }};
    }

    .lesson-content-wrapper {
        max-width: 900px;
        margin: 0 auto;
        color: #212529 !important;
        /* Keep content text dark by default */
    }

    /* Override Sidebar & Navbar colors */
    .themed-nav-bg {
        background-color: var(--course-nav-bg) !important;
        color: var(--course-text) !important;
    }

    .themed-accent-bg {
        background-color: var(--course-accent) !important;
        color: white !important;
    }

    .themed-accent-text {
        color: var(--course-accent) !important;
    }

    .themed-btn-accent {
        background-color: var(--course-accent) !important;
        border-color: var(--course-accent) !important;
        color: white !important;
    }

    .themed-btn-accent:hover {
        opacity: 0.9;
    }

    .video-section {
        background-color: #000 !important;
        width: 100%;
        display: flex;
        justify-content: center;
        min-height: 400px;
    }

    /* Video wrapper styling */
    .output_wrapper {
        position: relative;
        width: 100%;
        max-width: 100%;
        aspect-ratio: 16 / 9;
    }

    .output_wrapper #player {
        width: 100%;
        height: 100%;
    }

    .content-section {
        background-color: #fff !important;
        width: 100%;
        color: #212529 !important;
    }

    /* Fix for large images in content */
    .lesson-content-wrapper img {
        max-width: 100%;
        height: auto;
        border-radius: 8px;
        margin: 20px auto;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        display: block;
    }

    /* Presto-style Curtain Overlay */
    .presto-curtain {
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: #000;
        background-size: cover;
        background-position: center;
        z-index: 10;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: opacity 0.8s ease, visibility 0.8s;
        cursor: pointer;
    }

    .presto-curtain.hidden {
        opacity: 0;
        visibility: hidden;
    }

    .presto-curtain .play-btn {
        width: 80px;
        height: 80px;
        background: rgba(255, 0, 0, 0.9);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 30px;
        transition: transform 0.3s ease;
        box-shadow: 0 0 20px rgba(0, 0, 0, 0.5);
    }

    .presto-curtain:hover .play-btn {
        transform: scale(1.1);
    }

    /* Seek Warning Overlay */
    .plyr-warning {
        position: absolute;
        top: 20px;
        right: 20px;
        background: rgba(0, 0, 0, 0.85);
        border-left: 4px solid #ff0000;
        color: #fff;
        padding: 12px 20px;
        border-radius: 4px;
        font-size: 14px;
        font-weight: 500;
        z-index: 100;
        opacity: 0;
        visibility: hidden;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.5);
        pointer-events: none;
        display: flex;
        align-items: center;
        gap: 10px;
    }

    .plyr-warning.show {
        opacity: 1;
        visibility: visible;
        transform: translateX(-10px);
    }

    /* Hide Global Navbar */
    nav.navbar {
        display: none !important;
    }

    /* Remove top margin from main container */
    body>div.container-fluid.mt-4 {
        margin-top: 0 !important;
    }
</style>
{% endblock %}

{% block content %}
<div class="container-fluid p-0">
    <div class="row g-0">
        <!-- Sidebar Navigation (Modules & Lessons) -->
        {% include 'courses/partials/sidebar.html' %}

        <!-- Main Content Area -->
        <div class="col p-0 bg-white" style="min-height: 100vh;">
            <!-- Top Bar (Navigation Back + Complete Button) -->
            <div class="d-flex justify-content-between align-items-center p-3 sticky-top themed-nav-bg"
                style="z-index: 1000; top: 0;">
                <div class="d-flex align-items-center">
                    <h6 class="m-0 ms-3 text-white fw-bold" style="font-size: 0.95rem;">{{ current_lesson.title }}</h6>
                </div>
                <div class="d-flex align-items-center gap-3">
                    <!-- Progress Percentage -->
                    <span class="badge themed-accent-bg" id="course-progress-badge">
                        {{ user_progress|default:0 }}% Completado
                    </span>

                    <!-- Mark as Complete Button -->
                    {% if not current_lesson_completed %}

                    {% if current_lesson.type == 'quiz' and course.is_sequential %}
                    <!-- Hidde Mark as Complete for Quizzes in Sequential Mode -->
                    <span class="badge bg-warning text-dark"><i class="fas fa-exclamation-triangle me-1"></i> Debes
                        aprobar el cuestionario</span>
                    {% else %}

                    {% if show_video_requirement %}
                    <!-- Version with Tooltip and Disabled State -->
                    <span class="d-inline-block" tabindex="0" id="complete-btn-wrapper" data-bs-toggle="tooltip"
                        data-bs-placement="bottom"
                        title="Mira al menos el {{ course.min_video_percentage }}% para completar la lección.">
                        <button id="complete-btn" class="btn btn-sm btn-outline-light complete-button"
                            data-lesson-id="{{ current_lesson.id }}" data-completed="false"
                            data-next-lesson-url="{% if next_lesson %}{% url 'courses:lesson_detail' course.slug next_lesson.id %}{% endif %}"
                            disabled style="pointer-events: none;">
                            <i class="fas fa-check-circle me-1"></i>
                            <span id="complete-btn-text">Marcar como Completado</span>
                        </button>
                    </span>
                    {% else %}
                    <!-- Normal Version -->
                    <span class="d-inline-block" tabindex="0" id="complete-btn-wrapper">
                        <button id="complete-btn" class="btn btn-sm btn-outline-light complete-button"
                            data-lesson-id="{{ current_lesson.id }}" data-completed="false"
                            data-next-lesson-url="{% if next_lesson %}{% url 'courses:lesson_detail' course.slug next_lesson.id %}{% endif %}"
                            >
                            <i class="fas fa-check-circle me-1"></i>
                            <span id="complete-btn-text">Marcar como Completado</span>
                        </button>
                    </span>
                    {% endif %}

                    {% endif %}

                    {% else %}
                    <span class="badge bg-success"><i class="fas fa-check-circle me-1"></i> Completado</span>
                    {% endif %}
                    <!-- Exit Button -->
                    <a href="{% url 'courses:detail' course.slug %}" class="btn btn-outline-light btn-sm"
                        title="Salir de la lección">
                        <i class="fas fa-times"></i> <span class="d-none d-sm-inline">Salir</span>
                    </a>
                </div>
            </div>

            <!-- LOCK SCREEN -->
            {% if is_locked %}
            <div class="d-flex flex-column align-items-center justify-content-center p-5 text-center"
                style="min-height: 400px;">
                <div class="mb-4 text-muted">
                    <i class="fas fa-lock fa-5x"></i>
                </div>
                <h2 class="fw-bold mb-3">Contenido Bloqueado</h2>
                <p class="lead text-muted">{{ lock_message }}</p>
                {% if lock_date %}
                <div class="alert alert-warning mt-3">
                    <i class="far fa-clock me-2"></i> Disponible: <strong>{{ lock_date|date:"l d F Y, H:i" }}</strong>
                </div>
                {% endif %}
            </div>
            {% else %}

            <!-- 1. VIDEO SECTION (Dark Background, Full Width) - Only show if lesson has video -->
            {% if current_lesson.video_url %}
            <div class="video-section">
                {% if current_lesson.is_plyr_compatible %}
                <!-- Plyr Player Container -->
                <div class="output_wrapper w-100">
                    {% if current_lesson.get_video_provider == 'youtube' %}
                    <div id="player-container" class="position-relative" oncontextmenu="return false;">
                        <!-- Custom Curtain Overlay -->
                        <div id="video-curtain" class="presto-curtain">
                            <div class="play-btn">
                                <i class="fas fa-play"></i>
                            </div>
                        </div>
                        <div id="player" data-plyr-provider="youtube"
                            data-plyr-embed-id="{{ current_lesson.get_youtube_id }}">
                        </div>
                    </div>
                    {% elif current_lesson.get_video_provider == 'vimeo' %}
                    <div id="player" data-plyr-provider="vimeo" data-plyr-embed-id="{{ current_lesson.video_url }}">
                    </div>
                    {% endif %}


                </div>
                {% else %}
                <!-- Generic Embed -->
                <div class="w-100 output_wrapper">
                    <div class="ratio ratio-16x9">
                        <iframe src="{{ current_lesson.get_embed_url }}" title="Content" allowfullscreen></iframe>
                    </div>
                </div>
                {% endif %}
            </div>
            {% endif %}

            <!-- 2. CONTENT SECTION (White Background, Centered Content) -->
            <div class="content-section py-5">
                <div class="lesson-content-wrapper px-4">

                    <!-- Content/Description -->
                    {% if current_lesson.content %}
                    <div class="mb-4">


                        <!-- Detailed Content -->
                        <div>
                            {{ current_lesson.content|safe }}
                        </div>
                    </div>
                    {% endif %}

                    <!-- Quiz Prompt (Tutor LMS Style) -->
                    {% if current_lesson.type == 'quiz' %}

                    <!-- Show Result if just completed -->
                    {% if attempt %}
                    <div class="d-flex justify-content-center my-5">
                        <div class="card border-0 shadow-lg p-5 text-center" style="max-width: 600px; width: 100%;">
                            {% if attempt.passed %}
                            <div class="text-success mb-4">
                                <i class="fas fa-check-circle fa-5x"></i>
                            </div>
                            <h1 class="card-title text-success">¡Aprobado!</h1>
                            {% else %}
                            <div class="text-danger mb-4">
                                <i class="fas fa-times-circle fa-5x"></i>
                            </div>
                            <h1 class="card-title text-danger">Reprobado</h1>
                            {% endif %}

                            <h2 class="display-1 fw-bold my-4">{{ attempt.score }}%</h2>

                            <p class="lead text-muted mb-4">
                                Obtuviste una calificación de <strong>{{ attempt.score }}%</strong>.
                                Se requiere un <strong>{{ current_lesson.quiz.pass_mark }}%</strong> para aprobar.
                            </p>

                            <div class="d-grid gap-2 d-sm-flex justify-content-sm-center">
                                <a href="{% url 'quizzes:quiz_take' current_lesson.quiz.slug %}"
                                    class="btn btn-primary btn-lg px-4">Reintentar Cuestionario</a>
                            </div>
                        </div>
                    </div>
                    {% else %}
                    <!-- Show Start Quiz Card -->
                    <div class="d-flex justify-content-center my-5">
                        <div class="card border-0 shadow-sm p-5 text-center" style="max-width: 600px; width: 100%;">
                            <h3 class="mb-4">{{ current_lesson.quiz.title }}</h3>

                            {% if current_lesson.quiz.description %}
                            <div class="card-text text-muted mb-4 text-start">
                                {{ current_lesson.quiz.description|safe }}
                            </div>
                            {% endif %}

                            <div class="d-flex justify-content-center gap-5 mb-4 text-start">
                                <div>
                                    <small class="text-muted d-block text-uppercase"
                                        style="letter-spacing: 1px;">Preguntas</small>
                                    <span class="fw-bold fs-5">
                                        {% if current_lesson.quiz.max_questions > 0 and current_lesson.quiz.max_questions < current_lesson.quiz.questions.count %}
                                            {{ current_lesson.quiz.max_questions }}
                                        {% else %}
                                            {{ current_lesson.quiz.questions.count }}
                                        {% endif %}
                                    </span>
                                </div>
                                <div>
                                    <small class="text-muted d-block text-uppercase"
                                        style="letter-spacing: 1px;">Aprobación</small>
                                    <span class="fw-bold fs-5">{{ current_lesson.quiz.pass_mark }}%</span>
                                </div>
                            </div>

                            <a href="{% url 'quizzes:quiz_take' current_lesson.quiz.slug %}"
                                class="btn btn-primary btn-lg px-5 py-2 themed-btn-accent"
                                style="border: none; border-radius: 4px;">
                                Iniciar Cuestionario
                            </a>
                        </div>
                    </div>
                    {% endif %}

                    <!-- Previous Attempts -->
                    {% if previous_attempts %}
                    <div class="mt-5">
                        <h4>Intentos Anteriores</h4>
                        <div class="list-group">
                            {% for prev_attempt in previous_attempts %}
                            <div class="list-group-item d-flex justify-content-between align-items-center">
                                <div>
                                    Fecha: {{ prev_attempt.timestamp|date:"d/m/Y H:i" }}
                                </div>
                                <div>
                                    <div>
                                        {% if prev_attempt.passed %}
                                        <span class="badge bg-success rounded-pill">
                                            {{ prev_attempt.score }}% - Aprobado
                                        </span>
                                        {% else %}
                                        <span class="badge bg-danger rounded-pill">
                                            {{ prev_attempt.score }}% - Reprobado
                                        </span>
                                        {% endif %}
                                    </div>
                                </div>
                            </div>
                            {% endfor %}
                        </div>
                    </div>
                    {% endif %}

                    {% endif %} <!-- End of quiz type -->

                    {% endif %} <!-- End of is_locked check -->

                    <!-- Action Buttons -->
                    <div class="mt-5 d-flex justify-content-between">
                        {% if previous_lesson %}
                        <a href="{% url 'courses:lesson_detail' course.slug previous_lesson.id %}"
                            class="btn btn-outline-dark">Anterior</a>
                        {% else %}
                        <button class="btn btn-outline-secondary" disabled>Anterior</button>
                        {% endif %}

                        {% if next_lesson %}
                        <a href="{% url 'courses:lesson_detail' course.slug next_lesson.id %}"
                            class="btn btn-success">Siguiente Lección <i class="fas fa-chevron-right"></i></a>
                        {% else %}
                        <a href="{% url 'courses:detail' course.slug %}" class="btn btn-primary">Finalizar Curso</a>
                        {% endif %}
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
        // Init tooltips
        const ttList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        ttList.map(tEl => new bootstrap.Tooltip(tEl));

        const pEl = document.getElementById('player');
        if (!pEl) return;

        // Config from Django (Safe string-wrapped variables)
        const vProv = "{{ video_provider|default:'other' }}";
        const mPerc = Number("{{ course.min_video_percentage|default:80 }}");
        const isStrict = ("{{ course.is_video_strict|yesno:'true,false' }}" === "true") && vProv === 'youtube';
        const isComp = ("{{ current_lesson_completed|yesno:'true,false' }}" === "true");
        const uId = "{{ request.user.id|default:'anon' }}";
        const lId = "{{ current_lesson.id }}";
        const sKey = `video_progress_${uId}_${lId}`;

        // Utility: Show Warning Toast
        function showTutorToast() {
            const warning = document.getElementById('seek-warning');
            if (warning) {
                warning.classList.add('show');
                clearTimeout(window.warningTimeout);
                window.warningTimeout = setTimeout(() => {
                    warning.classList.remove('show');
                }, 3000);
            }
        }

        console.log(`[PlayerDEBUG] Prov: ${vProv}, Strict: ${isStrict}, Comp: ${isComp}, Req: ${mPerc}%`);

        // Fetch YouTube Poster Image dynamically
        let posterUrl = '';
        const ytId = "{{ current_lesson.get_youtube_id }}";
        if (vProv === 'youtube' && ytId) {
            posterUrl = `https://img.youtube.com/vi/${ytId}/maxresdefault.jpg`;
        }

        // Handle Curtain
        const curtain = document.getElementById('video-curtain');
        if (curtain && ytId) {
            curtain.style.backgroundImage = `url('https://img.youtube.com/vi/${ytId}/maxresdefault.jpg')`;
            curtain.addEventListener('click', () => {
                curtain.classList.add('hidden');
                if (player) {
                    player.play();
                }
            });
        }

        // Init Plyr with EXPLICIT YouTube control blocking
        const player = new Plyr('#player', {
            controls: ['play-large', 'play', 'progress', 'current-time', 'mute', 'volume', 'captions', 'settings', 'pip', 'airplay', 'fullscreen'],
            settings: ['captions', 'quality', 'speed', 'loop'],
            quality: {
                default: 1080,
                // YouTube might ignore these, but we suggest them to Plyr
                options: [4320, 2880, 2160, 1440, 1080, 720, 576, 480, 360, 240],
                forced: true,
                onChange: (e) => console.log(`[PlayerDEBUG] Quality changed to: ${e}`)
            },
            clickToPlay: false,  // We handle clicks via the shield/curtain
            speed: { selected: 1, options: [0.5, 0.75, 1, 1.25, 1.5, 1.75, 2] },
            youtube: {
                noCookie: true,
                rel: 0,
                showinfo: 0,
                iv_load_policy: 3,
                modestbranding: 1,
                controls: 0,  // CRITICAL: Disable YouTube controls
                disablekb: 1, // Disable keyboard controls
                fs: 0,        // Disable fullscreen button
                playsinline: 1,
                // Attempting to force highres via vq parameter (internal Plyr behavior varies)
                vq: 'hd1080'
            },
            poster: posterUrl,
            listeners: {
                seek(e) {
                    if (isStrict && !isComp) {
                        let target = 0;
                        if (typeof e === 'object' && (e.type === 'input' || e.type === 'change')) {
                            target = (e.target.value / e.target.max) * (player.duration || 0);
                        } else {
                            target = Number(e);
                        }

                        if (target > maxW + 2) {
                            e.preventDefault();
                            showTutorToast();
                            return false;
                        }
                    }
                    return true;
                }
            }
        });

        // Ensure curtain hides if player starts by other means
        player.on('playing', () => {
            if (curtain && !curtain.classList.contains('hidden')) {
                curtain.classList.add('hidden');
            }
        });

        // Global reference for listeners
        let videoIframe = null;

        // ========== DEFINITIVE YOUTUBE BLOCK & SETUP ==========
        player.on('ready', () => {
            const plyrEl = document.querySelector('.plyr');
            videoIframe = document.querySelector('.plyr__video-embed iframe');

            if (videoIframe) {
                // 1. SANDBOX: Physically prevent iframe from navigating parent
                videoIframe.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-presentation');
                videoIframe.setAttribute('tabindex', '-1');
                videoIframe.style.pointerEvents = 'none';
                console.log('[PlayerDEBUG] Sandbox + pointer-events applied to iframe');
            }

            if (plyrEl) {
                // 2. Shield (Internal Click Bridge)
                const shield = document.createElement('div');
                shield.className = 'video-shield';
                shield.style.cssText = 'position:absolute;top:0;left:0;width:100%;height:100%;z-index:3;background:transparent;pointer-events:auto;cursor:default;';

                const controls = plyrEl.querySelector('.plyr__controls');
                if (controls) {
                    plyrEl.insertBefore(shield, controls);
                } else {
                    plyrEl.appendChild(shield);
                }

                shield.addEventListener('click', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    player.togglePlay();
                });

                shield.addEventListener('dblclick', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    player.fullscreen.toggle();
                });

                shield.addEventListener('mousemove', () => {
                    player.toggleControls(true);
                });

                shield.addEventListener('contextmenu', (e) => {
                    e.preventDefault();
                    return false;
                });

                // 3. Warning Overlay
                const warning = document.createElement('div');
                warning.id = 'seek-warning';
                warning.className = 'plyr-warning';
                warning.innerHTML = '<i class="fas fa-exclamation-triangle text-danger"></i> <span>Advertencia: Adelantar está deshabilitado</span>';
                plyrEl.appendChild(warning);

                console.log('[PlayerDEBUG] UI Components (Shield & Warning) Injected');
            }

            // 4. Progress Restoration
            if (maxW > 0 && maxW !== Infinity && !isComp) {
                setTimeout(() => {
                    player.currentTime = maxW;
                    console.log(`[PlayerDEBUG] Restored progression to ${maxW}`);
                }, 1000);
            }
        });

        // Restore Config
        if (localStorage.getItem('plyr_speed')) player.speed = parseFloat(localStorage.getItem('plyr_speed'));
        if (localStorage.getItem('plyr_volume')) player.volume = parseFloat(localStorage.getItem('plyr_volume'));

        // Progress Variable
        let maxW = parseFloat(localStorage.getItem(sKey)) || 0;
        if (isComp) maxW = Infinity;

        player.on('ratechange', () => localStorage.setItem('plyr_speed', player.speed));
        player.on('volumechange', () => localStorage.setItem('plyr_volume', player.volume));

        // Progression Logic
        player.on('timeupdate', () => {
            const ct = player.currentTime;
            const dur = player.duration;

            // Update Max Watch
            if (ct > maxW && ct < (dur || Infinity)) {
                maxW = ct;
                if (!isComp) {
                    localStorage.setItem(sKey, maxW.toFixed(2));
                }
            }

            // Re-enforce iframe blocking
            if (videoIframe && videoIframe.style.pointerEvents !== 'none') {
                videoIframe.style.pointerEvents = 'none';
            }

            // Requirements Check (Complete Button)
            if (dur > 0 && !isComp && mPerc > 0 && vProv === 'youtube') {
                const perc = (ct / dur) * 100;
                const btn = document.getElementById('complete-btn');
                if (btn && btn.hasAttribute('disabled') && perc >= mPerc) {
                    btn.removeAttribute('disabled');
                    btn.style.pointerEvents = 'auto';
                    btn.classList.remove('btn-outline-light');
                    btn.classList.add('btn-light');
                    const wrap = document.getElementById('complete-btn-wrapper');
                    if (wrap) {
                        const tt = bootstrap.Tooltip.getInstance(wrap);
                        if (tt) tt.dispose();
                        wrap.removeAttribute('title');
                        wrap.removeAttribute('data-bs-toggle');
                    }
                }
            }
        });

        // Backup Seek Block (Event Layer)
        player.on('seeking', () => {
            if (isStrict && !isComp) {
                if (player.currentTime > maxW + 2) {
                    player.currentTime = maxW;
                    showTutorToast();
                }
            }
        });

        // AUTO-COMPLETE & ADVANCE ON END
        player.on('ended', () => {
            console.log('[PlayerDEBUG] Video ended');
            const btn = document.getElementById('complete-btn');

            if (!isComp) {
                const canComplete = btn ? !btn.hasAttribute('disabled') : true;

                if (canComplete) {
                    Swal.fire({
                        title: '¡Lección terminada!',
                        text: 'Marcando como completada y avanzando...',
                        icon: 'success',
                        timer: 2000,
                        showConfirmButton: false,
                        toast: true,
                        position: 'top-end'
                    });

                    if (window.toggleLessonCompletion) {
                        window.toggleLessonCompletion(btn).catch(err => {
                            console.error('[PlayerDEBUG] Auto-completion failed:', err);
                        });
                    }
                } else {
                    Swal.fire({
                        title: 'Atención',
                        text: `Debes ver al menos el ${mPerc}% del video para completar.`,
                        icon: 'warning',
                        confirmButtonText: 'Entendido'
                    });
                }
            }
        });
    });
</script>

{% include 'courses/lesson_completion.html' %}
{% endblock %}"""

try:
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("SUCCESS")
except Exception as e:
    print(f"ERROR: {e}")
