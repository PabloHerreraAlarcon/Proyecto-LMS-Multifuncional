# Documentación Técnica de LANTA LMS

Este documento detalla el funcionamiento, la arquitectura y los procesos del software de gestión de aprendizaje (LMS) LANTA.

## 1. Módulos del Sistema

LANTA está estructurado en cuatro módulos principales que interactúan entre sí para ofrecer una experiencia educativa personalizada y controlada.

### 1.1 Módulo de Usuarios (`users`)
Gestiona la identidad y los permisos dentro de la plataforma.
*   **Roles Disponibles:**
    *   **Estudiante:** Usuario que consume los cursos y realiza evaluaciones.
    *   **Instructor:** Creador de contenido que puede gestionar sus propios cursos.
    *   **Supervisor de Organización (Org Admin):** Tiene visibilidad sobre el progreso de los usuarios de su organización y puede realizar revisiones detalladas de evaluaciones.
*   **Relación con Organizaciones:** Cada usuario puede estar vinculado a una organización específica para recibir contenido personalizado (White-labeling).

### 1.2 Módulo de Organizaciones (`organizations`)
Permite la multi-tenencia (multi-tenancy) y personalización visual.
*   **Funciones:**
    *   **White-labeling:** Define logos y paletas de colores (primario/secundario) por organización.
    *   **Tipos de Suscripción:** Diferencia entre capacitación B2B, escuelas o planes personalizados.

### 1.3 Módulo de Cursos (`courses`)
Es el núcleo educativo de la plataforma.
*   **Componentes:**
    *   **Curso (`Course`):** Entidad principal que define el título, instructor, organización y configuración de marca (colores personalizados para navegación, botones y fondos).
    *   **Módulo (`Module`):** Agrupadores lógicos de lecciones con orden específico.
    *   **Lección (`Lesson`):** Unidad mínima de aprendizaje. Puede ser de tres tipos:
        *   **Video:** Compatible con YouTube, Vimeo y Genially. Incluye transcripciones para la IA.
        *   **Artículo:** Contenido basado en texto y multimedia.
        *   **Cuestionario:** Vincula una lección con una evaluación del módulo `quizzes`.
*   **Lógica de Bloqueo:**
    *   **Secuencial:** Obliga al alumno a completar la lección actual para desbloquear la siguiente.
    *   **Por Fecha (Content Drip):** Libera contenido en una fecha específica o X días después de la inscripción.
*   **Progreso:** Se calcula automáticamente en base a las lecciones completadas frente al total del curso.

### 1.4 Módulo de Cuestionarios (`quizzes`)
Gestiona las evaluaciones y el desempeño del alumno.
*   **Configuración del Cuestionario:**
    *   Límites de tiempo, intentos máximos y nota de aprobación (Pass Mark).
    *   Diseño de visualización: Una pregunta a la vez o todas juntas.
    *   Aleatorización de preguntas.
*   **Tipos de Preguntas:**
    *   Opción única y múltiple.
    *   Verdadero/Falso.
    *   Completar espacios (Fill in the blank).
    *   Respuesta corta y pregunta abierta (requieren calificación manual).
*   **Intento de Cuestionario (`QuizAttempt`):** Registra los resultados, calcula el puntaje automáticamente y determina si el alumno aprobó o reprobó.

---

## 2. Flujo Paso a Paso del Software

A continuación se describe el ciclo de vida de un estudiante dentro de LANTA:

### Paso 1: Autenticación e Inscripción
1.  El usuario inicia sesión. El sistema identifica su organización y carga el tema visual (colores y logo) correspondiente.
2.  El usuario navega por el catálogo de cursos y accede al detalle de uno.
3.  Al hacer clic en "Empezar Curso", se crea un registro de `Enrollment` que marca el inicio de su aprendizaje.

### Paso 2: Consumo de Contenido (Lecciones)
1.  El usuario accede a la interfaz de lecciones. En el lateral (sidebar) ve el árbol de contenidos.
2.  **Si el curso es secuencial:** Las lecciones futuras aparecen con un candado hasta que complete las anteriores.
3.  **Lecciones de Video:** El sistema puede requerir que el usuario vea un % mínimo del video (ej. 80%) sin adelantar para permitir marcarla como completada.
4.  **Lecciones de Texto:** El usuario lee el contenido y marca manualmente la lección como completada.

### Paso 3: Realización de Evaluaciones
1.  Al llegar a una lección de tipo "Cuestionario", se le presenta una pantalla de inicio con las reglas (tiempo, intentos).
2.  Al comenzar, el sistema carga las preguntas (pueden ser aleatorias).
3.  El usuario responde y envía sus respuestas.
4.  **Procesamiento:** El servidor calcula el puntaje al instante.
    *   **Si aprueba:** La lección de cuestionario se marca automáticamente como completada en el progreso del curso.
    *   **Si reprueba:** Puede reintentar si tiene intentos disponibles.

### Paso 4: Revisión y Resultados
1.  El usuario puede revisar su intento para ver en qué falló (si el cuestionario lo permite).
2.  Los supervisores (Org Admin) pueden acceder a revisiones detalladas incluso si están bloqueadas para el alumno, permitiendo un acompañamiento pedagógico.

### Paso 5: Finalización del Curso
1.  Cuando el progreso llega al 100%, el curso se considera finalizado.
2.  El sistema registra la fecha de finalización, útil para certificaciones futuras.

---

## 4. Funciones Críticas del Sistema

Para los desarrolladores o administradores técnicos, estas son las funciones que gobiernan el comportamiento lógico de LANTA:

### 4.1 Lógica de Progreso y Bloqueo
*   **`get_user_progress(user)` (Modelo `Course`):** Calcula el porcentaje de avance dividiendo las lecciones marcadas como completadas por el total de lecciones del curso.
*   **`get_annotated_course_structure(course, user)` (Servicio):** Es la función más compleja. Se encarga de pre-procesar todo el árbol de contenidos, verificando si cada lección está bloqueada por:
    *   Cumplimiento secuencial (¿completó la lección anterior?).
    *   Restricción de fecha (Content Drip).
    *   Inscripción (¿han pasado suficientes días desde que empezó?).

### 4.2 Lógica de Evaluaciones
*   **`calculate_score()` (Modelo `QuizAttempt`):** Recorre todas las preguntas del intento, compara las respuestas del usuario con las respuestas correctas según el tipo de pregunta (opción única, múltiple, completar espacios) y asigna los puntos definidos. Actualiza el estado de `passed` automáticamente.
*   **`quiz_take(request, slug)` (Vista):** Gestiona el flujo de la evaluación mediante el uso de sesiones de Django para asegurar que las preguntas servidas (gratuitas o aleatorias) se mantengan consistentes durante todo el intento, evitando errores al refrescar la página.

### 4.3 Gestión de Videos
*   **`is_plyr_compatible()` (Modelo `Lesson`):** Determina si el video puede ser renderizado con el reproductor premium Plyr (usado para YouTube y Vimeo) o si requiere un iframe directo (como Genially).
*   **`min_video_percentage` (Modelo `Course`):** Controla la validación del lado del cliente para bloquear el botón de "Completar" hasta que el usuario haya visto la fracción necesaria del video.

---

## 5. Funcionalidades Especiales

*   **Tutor IA (Premium):** En las lecciones de video, el sistema utiliza la transcripción almacenada para alimentar un chat de IA que ayuda al alumno a resolver dudas específicas sobre el contenido.
*   **Ajuste Dinámico de Marca:** Los instructores pueden cambiar el color de acento y de navegación directamente desde la administración del curso, lo que actualiza la interfaz en tiempo real para todos los alumnos inscritos.
