
import os
import re

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. CSS Fixes: Uniform buttons
    # Look for .answer-label CSS and modify it
    # We want width: 100%; display: flex; align-items: center; justify-content: flex-start (or center? "mas al medio" usually means the container is centered, but the text is left aligned, or the text is centered? "uniformes" usually means equal width)
    # The user said "bar is equal size to number of letters" -> this means inline-block behavior. We want block behavior.
    
    css_fix = """
    .answer-option {
        margin-bottom: 15px; /* More spacing */
        width: 100%; /* Force full width */
    }

    .answer-label {
        display: flex;
        align-items: center;
        padding: 16px 20px; /* Bigger padding for elegance */
        border: 2px solid #e9ecef;
        border-radius: 12px;
        cursor: pointer;
        transition: all 0.2s ease;
        background: #fff;
        width: 100%; /* Uniform width */
        font-size: 1.05rem;
        box-shadow: 0 2px 5px rgba(0,0,0,0.02);
    }
    
    .answer-label:hover {
         transform: translateY(-2px);
         box-shadow: 0 5px 15px rgba(0,0,0,0.05);
         border-color: #c5c7ca;
    }
    """
    
    # Replace the existing .answer-label block if possible, or appending. Since I just rewrote it, I know the structure.
    # regex for .answer-label { ... }
    content = re.sub(r'\.answer-label\s*{[^}]*}', '.answer-label {\n        display: flex;\n        align-items: center;\n        padding: 16px 20px;\n        border: 2px solid #e9ecef;\n        border-radius: 12px;\n        cursor: pointer;\n        transition: all 0.2s ease;\n        background: #fff;\n        width: 100%;\n        font-size: 1.05rem;\n        box-shadow: 0 2px 5px rgba(0,0,0,0.02);\n    }', content)

    # Check .answer-option too
    content = re.sub(r'\.answer-option\s*{[^}]*}', '.answer-option {\n        margin-bottom: 15px;\n        width: 100%;\n    }', content)

    # 2. JS Fixes: Abandonment Logic
    # We need to add beforeunload listener
    # And potentially logic to submit on unload if not submitted
    
    js_addition = """
        // --- Abandonment / Navigation Protection ---
        let isSubmitting = false;

        window.addEventListener('beforeunload', (e) => {
            if (!isSubmitting && !window.quizCompleted) { // Assuming we track completion
                // Standard way to trigger browser warning
                e.preventDefault();
                e.returnValue = ''; 
                return '';
            }
        });

        // Attempt to save/submit on unload if meaningful?
        // Actually, the user wants "checks score" if they leave. This implies we MUST submit the form.
        // reliably submitting on 'unload' is hard. default is usually just a warning.
        // User said: "estaba configurado que si... sale, se cierra el intento".
        // This implies we should try to submit via beacon or fetch on visibilitychange/pagehide? 
        // Or just rely on the warning preventing accidental exit, and explicit "Save & Exit" button?
        
        // Let's implement the 'unload' submission attempt 
        window.addEventListener('unload', () => {
             if (!isSubmitting && !window.quizCompleted) {
                 // Try to send form data via Beacon? 
                 // Or just let it be abandoned?
                 // The user said "contabiliza su puntaje".
                 // Detailed implementation: capture form data, send via navigator.sendBeacon
                 const formData = new FormData(quizForm);
                 navigator.sendBeacon(window.location.href, formData);
             }
        });

        // Intercept internal links to allow "clean" exit?
        document.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', (e) => {
                if (!isSubmitting && !window.quizCompleted) {
                     if (!confirm("¿Estás seguro de que quieres salir? Se cerrará tu intento y se calculará tu puntaje actual.")) {
                         e.preventDefault();
                     } else {
                         // User confirmed exit. We should SUBMIT properly then redirect?
                         // Or submit synchronously?
                         e.preventDefault();
                         isSubmitting = true; // Prevent double submit loops
                         
                         // Create a hidden input to signal "abandoned/force_submit"
                         const input = document.createElement('input');
                         input.type = 'hidden';
                         input.name = 'force_submit';
                         input.value = 'true';
                         quizForm.appendChild(input);
                         
                         // We can't easily hijack the form submit to redirect to the link *after*.
                         // But we can submit, and the server calculates score. 
                         // The server typically redirects to "Results".
                         // If the user clicked "Back", they might expect to go Back. 
                         // For now, let's just Submit. The server result page is safer than losing data.
                         handleSubmit();
                     }
                }
            });
        });
    """
    
    # Inject JS inside DOMContentLoaded
    # Look for "const config =" to ensure we are in the script block
    if "const config =" in content:
        content = content.replace("const config =", "window.quizCompleted = false;\n        const config =")
    
    # Inject the listener at the end of the script, before closing tag
    if "});\n</script>" in content:
        content = content.replace("});\n</script>", js_addition + "\n    });\n</script>")
    
    # Also update handleSubmit to set isSubmitting
    if "function handleSubmit() {" in content:
        content = content.replace("function handleSubmit() {", "function handleSubmit() {\n            isSubmitting = true;\n            window.quizCompleted = true;")

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
        print("Updated quiz_take.html with CSS and JS fixes.")

except Exception as e:
    print(f"Error: {e}")
