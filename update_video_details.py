
import os

path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\courses\templates\courses\lesson_detail.html'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update the player initialization to include poster and ended event
# We'll target the Plyr initialization block

old_plyr_init = """        // Init Plyr with EXPLICIT YouTube control blocking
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
            },"""

new_plyr_init = """        // Fetch YouTube Poster Image dynamically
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
            poster: posterUrl,"""

# 2. Add the ended event listener
old_timeupdate_end = """            if (iframe && iframe.style.pointerEvents !== 'none') {
                iframe.style.pointerEvents = 'none';
            }
        });"""

new_timeupdate_end = """            if (iframe && iframe.style.pointerEvents !== 'none') {
                iframe.style.pointerEvents = 'none';
            }
        });

        // AUTO-COMPLETE & ADVANCE ON END
        player.on('ended', () => {
            console.log('[PlayerDEBUG] Video ended');
            const btn = document.getElementById('complete-btn');
            
            // Requirements check: 
            // 1. If it's NOT completed yet
            // 2. If it's NOT already disabled (meaning requirements met or no strict requirements)
            if (!isComp) {
                const canComplete = btn ? !btn.hasAttribute('disabled') : true;
                
                if (canComplete) {
                    console.log('[PlayerDEBUG] Auto-completing lesson...');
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
                    console.log('[PlayerDEBUG] Cannot auto-complete: requirements NOT met');
                    Swal.fire({
                        title: 'Atención',
                        text: `Debes ver al menos el ${mPerc}% del video para completar.`,
                        icon: 'warning',
                        confirmButtonText: 'Entendido'
                    });
                }
            }
        });"""

changed = False
if old_plyr_init in content:
    content = content.replace(old_plyr_init, new_plyr_init)
    changed = True
    print("SUCCESS: Plyr init updated (poster).")
else:
    print("FAILURE: Plyr init block not found.")

if old_timeupdate_end in content:
    # Use replace with count=1 to be safe
    content = content.replace(old_timeupdate_end, new_timeupdate_end, 1)
    changed = True
    print("SUCCESS: Ended event listener added.")
else:
    print("FAILURE: Timeupdate end marker not found.")

if changed:
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("File saved successfully.")
else:
    print("No changes were made.")
