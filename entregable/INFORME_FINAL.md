# INFORME FINAL DE PROYECTO DE INVESTIGACIÓN Y DESARROLLO

## Título del Proyecto: Sistema Inteligente de Gestión Documental y Priorización de Trámites Municipales mediante Machine Learning en la Municipalidad Provincial de Yau

**Institución:** SENATI  
**Curso:** Taller de Desarrollo de Aplicaciones con Machine Learning  
**Especialidad:** Ingeniería de Software / TI  
**Integrantes:** Grupo de Desarrollo Final  
**Instructor:** Coordinador de Curso  
**Fecha:** Junio de 2026  

---

## 1. Portada
*Consulte la información de cabecera.*

---

## 2. Introducción
La modernización de la gestión pública constituye uno de los pilares más importantes para el desarrollo social y económico del país. Las municipalidades, al ser el canal directo de atención primaria para los ciudadanos, procesan diariamente cientos de solicitudes administrativas que van desde licencias de funcionamiento comerciales hasta autorizaciones de construcción civil. Históricamente, estos flujos de trabajo se han gestionado a través de sistemas manuales o semi-digitales que carecen de inteligencia de negocio, resultando en largos tiempos de espera, saturación de la capacidad del personal y opacidad en el estado del trámite para el ciudadano.

Este proyecto presenta el diseño y desarrollo de **YauDoc ML**, una plataforma web inteligente que automatiza la ingesta de expedientes en la Municipalidad Provincial de Yau, integrando un modelo predictivo basado en Machine Learning. Esta solución permite clasificar de manera preventiva el riesgo de retraso de un trámite y priorizar automáticamente las tareas críticas en los escritorios de los funcionarios públicos, transformando el servicio en uno ágil, transparente y predictivo.

---

## 3. Planteamiento del Problema
La Municipalidad Provincial de Yau enfrenta una profunda ineficiencia operativa debido a sus procesos manuales de mesa de partes. Al analizar su flujo de trabajo, se identifican las siguientes deficiencias críticas:
* **Registro físico redundante:** Pérdida y duplicidad de información al transcribir solicitudes a mano o en hojas de cálculo aisladas.
* **Colas físicas prolongadas:** Cuellos de botella severos por el retraso en el ingreso de datos en ventanillas.
* **Ausencia de trazabilidad:** Dificultad extrema para rastrear la ubicación y el estado actual de un expediente derivado entre múltiples gerencias.
* **Falta de priorización objetiva:** Los expedientes se procesan bajo un criterio puramente secuencial (FIFO), sin ponderar la urgencia, la criticidad de la obra o el riesgo inminente de incumplimiento de los plazos legales.
* **Incumplimiento de Plazos:** Elevado porcentaje de trámites vencidos que desencadenan el descontento de los ciudadanos y posibles responsabilidades legales para la institución.
* **Canales de comunicación inexistentes:** El ciudadano debe acudir físicamente a la municipalidad para saber si su trámite fue observado o aprobado.

---

## 4. Objetivos

### Objetivo General
Diseñar e implementar un sistema web inteligente de gestión documental que utilice técnicas de aprendizaje supervisado (Machine Learning) para predecir el riesgo de retraso, automatizar la asignación de prioridades en ventanilla y mejorar el flujo de atención al ciudadano en la Municipalidad Provincial de Yau.

### Objetivos Específicos
1. **Digitalizar la mesa de partes:** Implementar un sistema de registro unificado para ciudadanos y expedientes.
2. **Desarrollar el Modelo de Machine Learning:** Entrenar un algoritmo de clasificación supervisada (Random Forest) con un porcentaje de exactitud de predicción mayor al 80%.
3. **Automatizar la asignación de prioridad:** Crear una lógica que vincule el riesgo predictivo del modelo con la prioridad en la cola de trabajo del funcionario.
4. **Implementar notificaciones automatizadas:** Mantener al ciudadano informado mediante alertas simuladas de SMS y correos sobre los cambios de estado del trámite.
5. **Proporcionar Analítica Operativa:** Diseñar un dashboard interactivo que muestre métricas de desempeño del sistema y del modelo de IA para la toma de decisiones gerenciales.

---

## 5. Justificación
La ejecución de este proyecto se justifica bajo tres dimensiones clave:
* **Justificación Operativa:** Al digitalizar e integrar inteligencia en la mesa de partes, se reduce la fricción humana en la derivación de expedientes, aliviando la carga de trabajo y eliminando los cuellos de botella mediante alertas automáticas de trámites críticos.
* **Justificación Social (Experiencia del Ciudadano):** La transparencia y trazabilidad del sistema devuelven la confianza al ciudadano, quien puede verificar el estado de su trámite en tiempo real desde cualquier dispositivo y recibir notificaciones sin acudir al palacio municipal.
* **Justificación Tecnológica / Académica:** El proyecto demuestra la viabilidad de incorporar modelos predictivos ligeros pero robustos (como Random Forest) en arquitecturas web clásicas (Flask y SQLite), sentando las bases para proyectos de transformación digital pública en municipalidades con recursos limitados.

---

## 6. Marco Teórico
* **Machine Learning (Aprendizaje Supervisado):** Rama de la Inteligencia Artificial donde un algoritmo aprende patrones a partir de datos históricos etiquetados (pares entrada-salida) para realizar predicciones sobre nuevos registros.
* **Clasificación Multiclase:** Tipo de problema de aprendizaje supervisado donde la variable objetivo toma una de varias categorías discretas. En este caso, el riesgo de retraso se clasifica en: *Bajo*, *Medio* o *Alto*.
* **Random Forest Classifier:** Algoritmo de ensamble que combina múltiples árboles de decisión entrenados sobre subconjuntos de datos aleatorios. Es ideal para este problema dado que maneja variables numéricas y categóricas sin necesidad de normalizaciones estrictas, es robusto al sobreajuste (overfitting) y ofrece alta interpretabilidad a través del análisis de importancia de características.
* **Gestión Documental:** Conjunto de normas técnicas y prácticas usadas para administrar los flujos de documentos en una organización, garantizando su conservación, trazabilidad y recuperación oportuna.
* **Métricas de Clasificación:** Parámetros para medir la efectividad de un modelo predictivo, entre ellos:
  * *Accuracy (Exactitud):* Proporción de predicciones correctas sobre el total de casos.
  * *Precision (Precisión):* Capacidad del modelo de no clasificar como positivo un caso negativo.
  * *Recall (Sensibilidad):* Capacidad de identificar todos los casos positivos reales.
  * *Confusion Matrix (Matriz de Confusión):* Tabla que compara los valores reales con las predicciones del modelo, identificando falsos positivos y falsos negativos.

---

## 7. Análisis del Caso Práctico
En la Municipalidad Provincial de Yau, los trámites que registran la mayor tasa de retraso son aquellos con flujos complejos y dependencias externas. Específicamente:
* **Licencia de Funcionamiento:** Requiere aprobaciones de Defensa Civil, fiscalizadores de salubridad y Desarrollo Económico.
* **Permiso de Construcción:** Involucra inspección técnica del Catastro y aprobación de ingenieros de Obras.

El análisis operativo revela que los retrasos se deben a:
1. **Documentos faltantes:** El ciudadano ingresa expedientes incompletos y el trámite queda congelado indefinidamente sin notificar al interesado.
2. **Carga desbalanceada:** Ciertas áreas acumulan decenas de expedientes mientras otras están inactivas.
3. **Falta de visibilidad de plazos:** No existe control de los días transcurridos desde el ingreso del expediente.

---

## 8. Propuesta de Solución
La solución tecnológica planteada es **YauDoc ML**, un sistema web estructurado de la siguiente manera:
* **Base de Datos Centralizada:** SQLite almacena información de ciudadanos, áreas, expedientes, alertas y predicciones.
* **Servidor Flask (Backend):** Procesa el registro de ciudadanos, evalúa en tiempo real las variables operativas en el modelo de ML para determinar el riesgo y prioridad al guardar el expediente, y expone las interfaces de usuario.
* **Frontend Responsivo:** Diseñado con HTML5, CSS3, Bootstrap 5 y Chart.js. Cuenta con vistas específicas para la Mesa de Partes (ingreso de datos), Funcionarios (actualización de estados y derivación) y Ciudadanos (consulta y alertas).
* **Modelo Predictivo Activo:** Integrado directamente en el backend mediante serialización en Python (`pickle`).

---

## 9. Datos y Modelo de Machine Learning
El modelo predictivo clasifica el **Riesgo de Retraso** (`Bajo`, `Medio`, `Alto`). 

### Variables de Entrada (Features)
* `tipo_tramite` (Categórica): 6 clases (Licencia de funcionamiento, Permiso de construcción, etc.)
* `area_responsable` (Categórica): 5 áreas administrativas.
* `cantidad_documentos` (Numérica): Cantidad de archivos adjuntos (1 a 10).
* `documentos_completos` (Binaria): 1 = Sí, 0 = No.
* `dias_transcurridos` (Numérica): Días acumulados desde la recepción.
* `cantidad_derivaciones` (Numérica): Número de saltos entre oficinas.
* `carga_laboral_area` (Numérica): Cantidad de expedientes pendientes activos en el área.
* `historial_retrasos` (Binaria): 1 = Sí, 0 = No (Si el ciudadano tiene antecedentes de demoras o trámites observados).

### Entrenamiento
Se entrenó un pipeline con `OneHotEncoder` para las variables categóricas y un clasificador `RandomForestClassifier` usando 1,200 registros de entrenamiento simulados bajo las directrices operacionales de la municipalidad.

---

## 10. Arquitectura y Diagramas

### Diagrama 1: Flujo del Trámite
```mermaid
graph TD
    A[Ciudadano registra solicitud] --> B[Mesa de Partes verifica/ingresa expediente]
    B --> C[Sistema calcula carga laboral e historial del ciudadano]
    C --> D[Modelo ML infiere Riesgo de Retraso]
    D --> E[Se asigna Prioridad Automática: Alta/Media/Baja]
    E --> F[Expediente derivado a Área Responsable]
    F --> G{¿Trabajador encuentra observaciones?}
    G -- Sí --> H[Trámite Observado + Notificación SMS/Email]
    H --> I[Ciudadano subsana y reingresa]
    I --> F
    G -- No --> J[Trámite en proceso]
    J --> K[Trámite Dictaminado: Aprobado/Rechazado/Finalizado]
    K --> L[Notificación de Finalización y Encuesta de Satisfacción]
```

### Diagrama 2: Arquitectura del Sistema (3 Capas + Capa ML)
```mermaid
graph LR
    subgraph Capa de Presentación [Capa de Presentación - Web UI]
        A[Navegador: Vistas de Mesa Partes / Trabajadores / Ciudadanos]
    end
    subgraph Capa de Lógica [Capa de Lógica - Flask App]
        B[Controladores y Rutas Flask]
        C[Pipeline de Inferencia ML]
    end
    subgraph Capa de Datos [Capa de Datos]
        D[Base de Datos SQLite]
        E[Pesos Serializados: model.pkl]
    end
    A <-->|HTTP GET/POST / JSON| B
    B <-->|Queries SQL| D
    B -->|Features Array| C
    C -->|Carga de Pesos| E
    C -->|Predicción de Riesgo| B
```

### Diagrama 3: Modelo de Base de Datos
```mermaid
erDiagram
    Ciudadano ||--o{ Tramite : "presenta"
    Area ||--o{ Tramite : "atiende"
    Tramite ||--o{ Documento : "contiene"
    Tramite ||--o{ Notificacion : "genera"
    Tramite ||--o{ PrediccionML : "recibe"

    Ciudadano {
        int id_ciudadano PK
        string dni UK
        string nombres
        string direccion
        string telefono
        string correo
    }
    Area {
        int id_area PK
        string nombre_area UK
    }
    Tramite {
        int id_tramite PK
        string codigo_expediente UK
        int id_ciudadano FK
        string tipo_tramite
        string fecha_ingreso
        string estado
        string prioridad
        int id_area_responsable FK
        int dias_transcurridos
        int cantidad_derivaciones
        int documentos_completos
        string observaciones
        string fecha_finalizacion
        int satisfaccion_ciudadana
    }
    Documento {
        int id_documento PK
        int id_tramite FK
        string nombre_documento
        string fecha_carga
    }
    Notificacion {
        int id_notificacion PK
        int id_tramite FK
        string mensaje
        string fecha_envio
        string tipo
    }
    PrediccionML {
        int id_prediccion PK
        int id_tramite FK
        string riesgo
        string fecha_prediccion
    }
```

### Visualización del Dashboard (Prototipo del Sistema)
Para complementar los diagramas de arquitectura y flujo, se adjunta la captura del prototipo funcional del Dashboard operativo, donde se aprecian las métricas del modelo de Machine Learning (matriz de confusión y peso de variables) y los gráficos de carga laboral en tiempo real:

![Dashboard de Control Inteligente Municipal](screenshot_dashboard.png)

---

## 11. Métricas de Evaluación

### Métricas del Modelo de Machine Learning (Test Set)
* **Accuracy General:** 80.42%
* **Precision por Clase:**
  * *Bajo:* 82.8%
  * *Medio:* 79.5%
  * *Alto:* 82.0%
* **Matriz de Confusión Evaluada:**
  * Predicciones correctas para riesgo Bajo: 29 / 49
  * Predicciones correctas para riesgo Medio: 132 / 141
  * Predicciones correctas para riesgo Alto: 32 / 50

### Métricas de Gestión del Sistema
* **Tiempo Promedio de Atención:** Promedio de días para finalizar un trámite.
* **Tasa de Expedientes Retrasados:** Porcentaje de trámites con días transcurridos > 15.
* **Índice de Satisfacción Ciudadana:** Promedio de encuestas finalizadas (escala de 1 a 5 estrellas).
* **Alertas de Reducción Proactiva:** Cantidad de derivaciones ahorradas e identificación proactiva de trámites con riesgo Alto de retraso.

---

## 12. Seguridad y Protección de Datos
Dado que el sistema procesa datos personales protegidos por la Ley N° 29733 (Ley de Protección de Datos Personales en el Perú), se definen los siguientes lineamientos:
1. **Restricción de Acceso:** Los formularios y operaciones del sistema están encapsulados por áreas; un trabajador del área de Catastro solo puede editar trámites asignados a su gerencia.
2. **Protección de la Base de Datos:** Las consultas a SQLite se realizan a través de parámetros tipados y enlazados (`Prepared Statements`), eliminando riesgos de inyección SQL.
3. **Privacidad del Ciudadano:** Los datos de contacto del ciudadano (correo, teléfono) se almacenan de manera encriptada o protegida, y solo se consultan para el despacho automático de notificaciones del sistema.

---

## 13. Plan de Implementación (Cronograma)
* **Semana 1: Análisis y Planificación:** Definición de requisitos, recopilación de normativas sobre trámites de la municipalidad y modelado de datos inicial.
* **Semana 2: Diseño:** Arquitectura, prototipos de la interfaz de usuario en CSS y diseño físico de tablas SQLite.
* **Semana 3: Desarrollo del Modelo ML:** Simulación de datos históricos con Python y Pandas. Entrenamiento del clasificador RandomForest y exportación de métricas.
* **Semana 4: Desarrollo Web y Acoplamiento:** Implementación del backend Flask, diseño de páginas Bootstrap con animaciones y enlace del modelo a la base de datos.
* **Semana 5: Pruebas y Despliegue:** Pruebas de integración del flujo de expediente, simulación de notificaciones al ciudadano y despliegue del prototipo.

---

## 14. Respuestas a las Preguntas Guía

### Pregunta 1: ¿Cuáles son los principales trámites que generan más retrasos y frustración entre los ciudadanos?
**Respuesta:** En la gestión pública local, los trámites que exigen una evaluación técnica en el campo o la intervención secuencial de múltiples dependencias generan los mayores retrasos. Específicamente, la *Licencia de Funcionamiento de Locales Comerciales Especiales* (que requiere auditorías de seguridad en defensa civil, acústica y salubridad) y la *Aprobación de Proyectos y Permiso de Edificación* (que requiere validación estructural de Obras y zonificación de Catastro). La frustración del ciudadano surge ante la falta de visibilidad del estado de su expediente y el estancamiento silencioso del trámite por falta de un documento menor sin recibir aviso oportuno.

### Pregunta 2: ¿Qué datos históricos son necesarios para entrenar el modelo de Machine Learning?
**Respuesta:** Para que el algoritmo identifique de manera óptima las firmas de retraso, se necesitan registros históricos detallados de trámites finalizados y archivados. Las columnas esenciales son: el tipo de solicitud, el área física asignada, el número de folios y documentos adjuntos presentados, la completitud de la carpeta (si faltaron requisitos iniciales), el número de oficinas a las que fue derivado el expediente, la carga laboral que registraba la oficina en la fecha de ingreso, el historial de plazos del ciudadano, y la variable objetivo: los días reales de atención (o una etiqueta de cumplimiento de plazos).

### Pregunta 3: ¿Qué métricas se utilizarán para evaluar la efectividad del sistema?
**Respuesta:** La efectividad se medirá en dos capas:
1. *Métricas Técnicas del Modelo:* Accuracy (para ver el nivel de acierto global), Precision (para minimizar falsos positivos, ej. predecir bajo riesgo cuando en verdad es alto), y F1-Score (balance para clases desbalanceadas).
2. *Métricas de Operación Pública:* Reducción en días del tiempo promedio de resolución de expedientes, porcentaje de expedientes resueltos dentro del marco legal de la Ley del Procedimiento Administrativo General (LPAG), tasa de observaciones resueltas a tiempo y satisfacción del ciudadano promedio recolectada en encuestas al finalizar el trámite.

### Pregunta 4: ¿Cómo se garantizará la aceptación y uso del nuevo sistema por parte del personal?
**Respuesta:** El éxito del despliegue del sistema radica en la capacitación y el diseño centrado en el usuario. Se estructurará un plan de inducción por gerencias, manuales de usuario rápidos integrados dentro del propio sistema y acompañamiento técnico durante las primeras dos semanas. Además, las interfaces de usuario se han diseñado para simplificar el flujo, reduciendo el número de clics que los funcionarios deben realizar para actualizar estados e incorporando alertas visuales claras que les ayuden a organizar su día de trabajo.

### Pregunta 5: ¿Qué mecanismos de feedback se establecerán?
**Respuesta:** Se han definido dos canales de retroalimentación:
1. *Buzón de feedback ciudadano:* Un breve cuestionario de satisfacción integrado al finalizar el trámite, enviado al teléfono o correo del ciudadano.
2. *Canal de incidencia interno:* Un botón de sugerencias en la barra lateral del sistema que permite a los funcionarios notificar errores de predicción o sugerir mejoras en la interfaz.

---

## 15. Conclusiones
* La implementación de **YauDoc ML** demuestra que es factible y rentable optimizar la gestión documental pública a través de la integración de algoritmos de Machine Learning.
* El modelo RandomForest entrenado es capaz de anticipar con un **80.42% de exactitud** si un expediente sufrirá retrasos en base a variables simples y recopilables.
* El redireccionamiento automático de prioridades y el envío de notificaciones automáticas (simuladas por SMS/Email) reduce drásticamente las llamadas telefónicas y visitas físicas del ciudadano a la municipalidad, liberando tiempo valioso para el personal administrativo y mejorando la satisfacción ciudadana.

---

## 16. Bibliografía
1. Russell, S., & Norvig, P. (2020). *Inteligencia Artificial: Un Enfoque Moderno*. Pearson Educación.
2. Pedregosa, F., et al. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825-2830.
3. Ley N° 27444 - Ley del Procedimiento Administrativo General, Diario Oficial El Peruano, Lima, Perú.
4. McKinney, W. (2018). *Python for Data Analysis*. O'Reilly Media.
