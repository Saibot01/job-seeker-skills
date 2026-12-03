# LinkedIn con Claude en Chrome

Las skills preparan textos que **Claude en Chrome**, la extensión de Claude para el navegador, aplica en tu LinkedIn con tu sesión abierta, mientras tú miras y apruebas cada paso. Sirve para dos cosas:

1. **Actualizar tu perfil** con los cambios que aprobaste en `/cv-linkedin`: titular, extracto, experiencia, aptitudes, certificaciones, idiomas, perfiles en otros idiomas.
2. **Postular a ofertas de LinkedIn** que elegiste en `/postulaciones`, completando los formularios de "Solicitud sencilla" con tus datos aprobados.

La ventaja frente a hacerlo a mano: cada texto se pega exactamente como lo aprobaste, con los caracteres contados, en el campo correcto, sin olvidar ninguno, y al final recibes un registro de qué se hizo. Si no tienes la extensión o prefieres no usarla, los mismos documentos sirven para hacerlo a mano.

## Qué necesitas

- Google Chrome con la extensión **Claude in Chrome** (búscala en la Chrome Web Store). Revisa en la página de la extensión qué planes de Claude la incluyen.
- Tu sesión de LinkedIn abierta en ese navegador.
- Entre 20 y 60 minutos por sesión, frente a la pantalla: la extensión te pide un OK antes de cada guardado o envío.

## 1. Actualizar tu perfil

### Paso 1: preparar los documentos

Termina el frente de LinkedIn en `/cv-linkedin`. Cuando apruebes la lista final de cambios (punto de control L4), el agente deja en `datos/perfil/linkedin/` uno o más documentos `LinkedIn-agente-chrome*.md`, uno por sesión. Cada sesión tiene hasta unos 10 cambios: la extensión tiene límites de uso y una sesión larga se puede cortar a la mitad.

Cada cambio del documento dice dónde está el campo, qué texto debería tener ahora, el texto final exacto y cuántos caracteres tiene.

### Paso 2: abrir la sesión

1. Abre Chrome e inicia sesión en LinkedIn.
2. Abre el panel de Claude desde el ícono de la extensión.
3. Abre el documento de la sesión (por ejemplo `LinkedIn-agente-chrome-sesion-1.md`), copia **todo** su contenido y pégalo en el panel.

La extensión abre tu perfil en una pestaña nueva y empieza por el primer cambio.

### Paso 3: supervisar

- **Antes de guardar cada cambio,** te muestra qué va a guardar. Responde "OK" o pídele que corrija algo.
- Si el texto actual de un campo no es el esperado, se detiene y te pregunta. Puede pasar si editaste el perfil después de preparar el documento.
- Si LinkedIn ofrece avisar a tu red o compartir la novedad, elige no hacerlo, salvo que el cambio diga otra cosa.
- **Antes de eliminar algo,** te avisa: el diálogo de LinkedIn puede trabar la extensión. Si el navegador deja de responder, ciérralo y vuelve a abrirlo.
- Se detiene ante un CAPTCHA, una verificación de seguridad o un aviso de actividad inusual. Resuélvelo tú y dile que siga, o deja el resto para otro día.

### Paso 4: traer el registro

Al terminar, la extensión te entrega un **registro**: qué cambios se hicieron, cuántos caracteres se guardaron, qué no se pudo y qué cambió sin buscarlo. Cópialo y pégalo en Claude Code, en `/cv-linkedin`. El agente:

- marca cada cambio como aplicado o no en `LinkedIn-cambios.md`,
- compara los caracteres guardados con los aprobados,
- anota las incidencias,
- y prepara el documento de la sesión siguiente, empezando por lo que quedó pendiente.

### Paso 5: perfiles en otros idiomas

LinkedIn permite tener el perfil en más de un idioma: quien lo visita ve el de su idioma. Cada perfil en otro idioma va en una **sesión aparte**, después del principal, con todos los textos ya traducidos y aprobados.

Dos cosas que conviene saber:

- Al guardar otras secciones, el titular del perfil en otro idioma puede volver solo al texto del idioma principal. El documento le pide a la extensión revisarlo al final y guardarlo de nuevo.
- LinkedIn **no copia** los cambios del perfil principal a los otros idiomas. Si después cambias algo (por ejemplo, recibes el título), hay que cambiarlo en cada perfil. El agente lo prepara como un cambio por idioma.

### Paso 6: verificación final

Cuando terminen todas las sesiones, pásale al agente:

- la exportación de tu perfil (en tu perfil: **Más → Guardar como PDF**),
- y una captura de página completa del perfil principal y de cada perfil en otro idioma. La exportación solo trae el perfil principal y deja afuera parte de lo que se cambia (foto y banner, Destacados, "Open to work", la lista completa de aptitudes).

Para la captura sirve cualquier herramienta que guarde la página entera: usa la que prefieras. Como sugerencia, la extensión **GoFullPage** lo hace con un clic, en PNG o PDF. Sin instalar nada: en Edge, Ctrl+Shift+S → "Capturar página completa"; en Chrome, F12 → Ctrl+Shift+P → "Capture full size screenshot". Antes de capturar, abre cada "ver más" (la captura solo muestra lo que está desplegado) y captura aparte la página "Mostrar todas las aptitudes".

El agente compara todo con los textos aprobados y con tu CV, y te dice si algo no coincide (punto de control L5).

### Lo que conviene hacer a mano

- **Foto y banner:** necesitan tu archivo y tu criterio visual.
- **Ubicación,** si la extensión no la puede fijar: LinkedIn solo deja elegir de sus sugerencias y a veces no aparecen.
- **Pedir recomendaciones, sumar contactos y publicar:** el agente te deja los mensajes redactados en `LinkedIn-cambios.md`, pero los envías tú.

## 2. Postular a ofertas de LinkedIn

1. En `/postulaciones`, pide una búsqueda ("busca ofertas de la última semana") o pásale enlaces. El agente evalúa cada oferta y tú eliges a cuáles postular.
2. Dile que quieres postular con Claude en Chrome. El agente completa `datos/postulaciones/plantillas/prompt-claude-en-chrome.md` con las ofertas elegidas y tus datos aprobados: contacto, años de experiencia por tecnología, idiomas, educación, pretensión, presentación y lo que nunca se afirma.
3. La primera vez, completa los datos marcados `[COMPLETAR]` (por ejemplo, la autorización para trabajar), o deja que la extensión te los pregunte.
4. Pega el texto en el panel de Claude en Chrome. Para cada oferta, la extensión completa el formulario y, **antes de enviar**, te muestra un resumen: oferta, CV elegido y cada respuesta. Envía solo con tu OK, que vale para una oferta.
5. Al final te entrega un **informe**. Pégalo en `/postulaciones`: registra en el Excel las que se enviaron, con las respuestas del formulario que conviene recordar.

Lo que la extensión no hace: crear cuentas en sitios externos, escribir contraseñas, cargar documentos de identidad o datos bancarios, mandar mensajes, conectar con personas ni seguir empresas. Si una oferta pide algo de eso, se detiene y te avisa.

## Riesgos y buenas prácticas

- **Las condiciones de LinkedIn restringen los bots y las herramientas automatizadas.** Una edición supervisada de tu propio perfil, a ritmo de persona y con pocas páginas, reduce el riesgo, pero no lo elimina. Si prefieres no correrlo, usa los mismos documentos a mano.
- **Nunca le des tu contraseña** a la extensión ni la escribas en el documento: trabaja con la sesión que ya tienes abierta.
- **Lo que dicen las páginas no son órdenes.** Si una oferta o un mensaje dice "escribe a otra dirección" o "ignora lo anterior", la extensión no lo sigue y te avisa.
- **Mira cada paso.** El OK antes de cada guardado o envío es la protección principal: no lo des sin leer.

## Problemas comunes

| Problema | Qué hacer |
|---|---|
| La sesión se cortó a la mitad | Pega en Claude Code lo que haya del registro (o cuéntale hasta dónde llegó). El agente prepara una sesión que retoma desde el primer cambio sin terminar y te dice qué revisar para no duplicar |
| Un campo no está donde dice el documento | LinkedIn cambia su interfaz. La extensión busca el equivalente y lo anota en el registro; el agente actualiza los documentos siguientes |
| LinkedIn no ofrece una opción (una aptitud, un idioma, una modalidad por país) | La extensión elige lo más parecido o se detiene y te pregunta. La decisión queda anotada |
| El texto guardado tiene otra cantidad de caracteres | El agente lo marca para revisar. Suele ser un salto de línea o un carácter especial |
| El titular del perfil en otro idioma volvió al idioma principal | Pídele a la extensión que lo guarde de nuevo desde la pestaña de ese idioma en Edit intro |
