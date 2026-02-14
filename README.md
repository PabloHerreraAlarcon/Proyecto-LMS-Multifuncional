# Mi Propio Tutor - LMS Platform

**Mi Propio Tutor** es una plataforma de gestión de aprendizaje (LMS) robusta y profesional diseñada para ofrecer una experiencia educativa fluida y controlada. Desarrollada con **Django**, integra funciones avanzadas de reproducción de video, cuestionarios interactivos y un sistema de progresión secuencial.

## Características Principales

*   **Progresión Secuencial**: Las lecciones y módulos se desbloquean automáticamente a medida que el estudiante avanza.
*   **Reproductor de Video Pro**: Basado en Plyr.js, con bloqueo de adelanto (seeking) para videos restringidos y detección de porcentaje mínimo de visualización.
*   **Avance Automático**: Al terminar un video, la lección se marca como completada y el sistema navega automáticamente a la siguiente.
*   **Sistema de Cuestionarios**: Motor de exámenes con soporte para preguntas de opción única y múltiple, límites de tiempo e integración con **TinyMCE** para contenido enriquecido.
*   **Localización Chilena**: Configurado para `America/Santiago` con soporte de idioma `es-cl`.
*   **Interfaz Premium**: Diseño inspirado en Tutor LMS con temas oscuros, notificaciones de SweetAlert2 y una navegación lateral intuitiva.

## Estructura del Proyecto

```text
├── config/               # Configuración central del proyecto Django (settings, urls, wsgi)
├── courses/              # Aplicación principal de cursos, módulos y lecciones
│   ├── templates/        # Plantillas HTML para el flujo de aprendizaje
│   ├── models.py         # Modelos de Course, Module, Lesson y LessonProgress
│   └── views.py          # Lógica de renderizado y avance de lecciones
├── quizzes/              # Aplicación para la gestión de cuestionarios y exámenes
│   ├── templates/        # Interfaz de toma de exámenes y resultados
│   ├── models.py         # Modelos de Quiz, Question, Choice y Attempt
│   └── quiz_api.py       # API interna para la lógica de evaluación
├── users/                # Gestión de perfiles de usuario y autenticación
├── static/               # Archivos estáticos (CSS personalizado, JavaScript, imágenes)
├── templates/            # Plantillas base globales
├── manage.py             # Script de gestión de Django
├── requirements.txt      # Dependencias del proyecto
└── db.sqlite3            # Base de datos (Desarrollo)
```

## Instalación y Uso

1.  **Clonar el repositorio**:
    ```bash
    git clone [url-del-repositorio]
    cd "Mi propio Tutor"
    ```

2.  **Crear y activar entorno virtual**:
    ```bash
    python -m venv venv
    .\venv\Scripts\activate  # Windows
    ```

3.  **Instalar dependencias**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Ejecutar migraciones**:
    ```bash
    python manage.py migrate
    ```

5.  **Iniciar servidor**:
    ```bash
    python manage.py runserver
    ```

---
Desarrollado con ❤️ para una experiencia de aprendizaje superior.
