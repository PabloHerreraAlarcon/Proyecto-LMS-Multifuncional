
import os

path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Mi propio Tutor\courses\templates\courses\lesson_detail.html'

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add CSS for the warning
css_to_add = """    /* Seek Warning Overlay */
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
"""

if "</style>" in content:
    content = content.replace("</style>", css_to_add + "</style>")

# 2. Add showTutorToast function and Injection logic
# We'll insert showTutorToast near the other utility variables in the script
injection_logic = """
                // 8. Inject Warning Overlay (Right Aligned)
                const warning = document.createElement('div');
                warning.id = 'seek-warning';
                warning.className = 'plyr-warning';
                warning.innerHTML = '<i class="fas fa-exclamation-triangle text-danger"></i> <span>Advertencia: Adelantar esta deshabilitado</span>';
                plyrEl.appendChild(warning);
"""

show_toast_func = """        // Utility: Show Warning Toast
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
"""

if "console.log('[PlayerDEBUG] Shield injected inside .plyr element')" in content:
    content = content.replace("console.log('[PlayerDEBUG] Shield injected inside .plyr element');", 
                              "console.log('[PlayerDEBUG] Shield injected inside .plyr element');" + injection_logic)

if "const sKey = `video_progress_${uId}_${lId}`;" in content:
    content = content.replace("const sKey = `video_progress_${uId}_${lId}`;", 
                              "const sKey = `video_progress_${uId}_${lId}`;" + "\\n        " + show_toast_func)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("SUCCESS: Seek warning overlay implemented in lesson_detail.html.")
