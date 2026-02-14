
import os

path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\courses\templates\courses\lesson_detail.html'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Fix the malformed sKey line
content = content.replace('const sKey = `video_progress_${uId}_${lId}`;\n                // Utility: Show Warning Toast', 
                          'const sKey = `video_progress_${uId}_${lId}`;')

# 2. Extract the script part and replace it with a clean version
# This avoids messing up with partial replacements.

script_start_marker = "document.addEventListener('DOMContentLoaded', () => {"
script_end_marker = "});\n</script>"

start_idx = content.find(script_start_marker)
end_idx = content.find("</script>", start_idx)

if start_idx != -1 and end_idx != -1:
    new_script = """document.addEventListener('DOMContentLoaded', () => {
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

        // Init Plyr with EXPLICIT YouTube control blocking
        const player = new Plyr('#player', {
            controls: ['play-large', 'play', 'progress', 'current-time', 'mute', 'volume', 'captions', 'settings', 'pip', 'airplay', 'fullscreen'],
            settings: ['captions', 'quality', 'speed', 'loop'],
            clickToPlay: false,  // We handle clicks via the shield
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
                playsinline: 1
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
                warning.innerHTML = '<i class="fas fa-exclamation-triangle text-danger"></i> <span>Advertencia: Adelantar esta deshabilitado</span>';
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
        });"""

    content = content[:start_idx] + new_script + content[end_idx:]
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("SUCCESS: Player script reconstructed and fixed.")
else:
    print("FAILURE: Script tags not found.")
