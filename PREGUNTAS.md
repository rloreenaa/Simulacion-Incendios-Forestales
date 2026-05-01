## 1. El endpoint /api/simulations/{id}/step/ usa POST en lugar de GET, aunque podría parecer que solo “lee” el siguiente estado. Explica por qué POST es la elección correcta según la semántica HTTP. ¿Qué propiedad de GET se viola si lo implementaras con ese método?

En la arquitectura REST, el método GET debe ser seguro de modo que su ejecución no provoque efectos secundarios en el estado del recurso ni alterar los datos en el servidor.  

El endpoint /step/ es una operación que modifica activamente el estado de la simulación:
-Calcula y actualiza la nueva disposición de la cuadrícula.  
-Incrementa el contador de pasos ejecutados.  
-Actualiza las estadísticas acumuladas y el histograma de incendios.  

Si usáramos GET, estaríamos violando la semántica de HTTP, ya que cada "lectura" transformaría el recurso. POST es la mejor elección  porque indica que la petición realiza un procesamiento que cambia el estado del servidor y no garantiza la idempotencia por defecto. 

## 2. ¿En este proyecto el estado de la cuadrícula vive en el servidor. Sin embargo, en la simulación original de Veritasium corre íntegramente en el navegador. ¿dónde debería vivir el estado y por qué? No hay una única respuesta correcta; lo que se evalúa es la calidad del razonamiento.

La ubicación del estado depende de los objetivos de la aplicación:

-Estado en el Servidor: Es ideal para este proyecto porque permite la persistencia (los datos no se pierden al cerrar el navegador), facilita la generación de estadísticas globales y permite que diferentes clientes (o dispositivos) consulten una misma simulación mediante su UUID.  

-Estado en el Cliente: Sería preferible si el objetivo fuera maximizar el rendimiento visual y eliminar la latencia de red. Al ejecutar la lógica en el navegador, la simulación puede correr a muchos más fotogramas por segundo sin cargar el servidor, aunque se pierde la capacidad de gestionar los datos de forma centralizada.

## 3. ¿Qué ocurre con el tamaño medio de los incendios si aumentas p manteniendo f constante? ¿Y si mantienes constante el cociente p/f pero aumentas ambos valores proporcionalmente? Ejecuta la simulación con distintos valores y razona tu respuesta con los datos observados.

Tras observar el comportamiento del modelo de Drossel-Schwabl, se concluye lo siguiente:

-Aumento de "p" (f constante): Al incrementar la probabilidad de crecimiento, aumenta la densidad de árboles. Esto genera unos clústeres de combustible más grandes y luego los conecta, lo que resulta en incendios mucho más extensos y frecuentes.
  
-Aumento proporcional de "p" y "f": Si se mantiene el cociente p/f pero se aumentan ambos valores, el sistema mantiene un régimen crítico similar, pero la dinámica se acelera. El bosque se repuebla rápidamente y los rayos caen con más frecuencia, provocando que los ciclos de vida del incendio ocurran en intervalos de tiempo más cortos. 

## 4. El parámetro size que se pasa al crear la simulación debe ser un entero entre 20 y 200. ¿Dónde validaste este valor en tu implementación y por qué elegiste ese lugar? Describe al menos dos lugares alternativos donde podrías haberlo validado y qué implicaciones tendría cada opción.

Se implementa la validación del parámetro size en el Serializer (CreateSimulationSerializer), utilizando los argumentos min_value=20 y max_value=200 de Django REST Framework. El motivo de esta elección es porque permite devolver un error "400 Bad Request" de forma automática y limpia antes de que la lógica llegue siquiera a la base de datos o al motor de simulación.  

Otras alternativas de validación:
-En el Modelo: Usando un MinValueValidator en el campo del modelo. Es muy seguro porque protege la base de datos a nivel global, pero es más complejo de gestionar para devolver errores amigables en la API. 
-En el Engine (engine.py): Validarlo en la lógica pura asegura que el motor nunca reciba datos inválidos, pero este nivel no debería conocer nada sobre protocolos de red o respuestas HTTP. 

## 5. El proyecto se gestiona con uv y pyproject.toml. ¿Qué ventaja tiene este enfoque frente a un requirements.txt generado con pip freeze? Explica la diferencia entre dependencias directas y transitivas y cómo las trata cada herramienta.

El uso de uv supone una mejora sustancial en la gestión de entornos:

-Dependencias Directas vs. Transitivas: Un archivo requirements.txt generado con pip freeze mezcla las librerías que uno decida (directas, como Django) con todas las librerías que estas necesitan para funcionar (transitivas, como asgiref). Esto hace que el archivo sea ilegible y difícil de actualizar.  

-Gestión con pyproject.toml: Este archivo solo lista las dependencias directas. El archivo uv.lock se encarga de registrar las versiones exactas de las transitivas de forma invisible. Esto garantiza que cualquier persona que descargue el proyecto tenga exactamente el mismo entorno de forma rápida y determinista.