**Español** · [English](README.en.md)

# Job Seeker Skills para Claude Code

Dos skills de [Claude Code](https://claude.com/claude-code) para buscar trabajo con método: una deja tu **CV y tu LinkedIn** al día con datos verificados, y la otra maneja tus **postulaciones por correo** de punta a punta, desde evaluar la oferta y redactar el correo hasta el seguimiento, la entrevista y las métricas.

Se adaptan a tu perfil: el agente te entrevista, aprende qué buscas y qué no se puede decir, y guarda todo en tu carpeta. Nada sale de tu computadora sin tu OK.

> Las skills trabajan en español, conversan contigo en tu idioma y redactan correos en español, inglés, portugués o el idioma que configures. Si no hablas español, lee el [README en inglés](README.en.md): explica qué partes quedan en español.

## Qué incluye

| Skill | Qué hace |
|---|---|
| **`cv-linkedin`** | Lee tu CV y tu perfil de LinkedIn, hace un diagnóstico, te entrevista para reconstruir logros con cifras reales y arma una base de hechos verificados. Escribe el CV en texto y genera los PDF: versión para personas y versión para sistemas ATS, en varios idiomas, 1 o 2 páginas, A4, Carta u Oficio, con o sin foto. Verifica cómo lee un ATS el PDF. Audita tu LinkedIn y deja cada cambio listo para pegar o para aplicar con Claude en Chrome. |
| **`postulaciones`** | Lee ofertas (capturas, enlaces o búsquedas en LinkedIn y portales) y listas de correos de empresas. Evalúa cada oferta con un puntaje de 1 a 5, una tabla de evidencia contra tu CV, el salario en neto y un chequeo de legitimidad contra fraudes. Redacta correos personalizados con tu CV adjunto y los deja en Borradores de Gmail o los envía, siempre con tu OK. Registra todo en un Excel, frena duplicados, detecta respuestas y rebotes, propone seguimientos, prepara cada entrevista con un banco de historias STAR y genera un dashboard. |

Las dos skills se usan por separado o juntas: `postulaciones` toma como fuente de hechos lo que verificó `cv-linkedin`.

**LinkedIn sin copiar y pegar campo por campo.** Las dos skills preparan textos para [Claude en Chrome](docs/linkedin-con-claude-en-chrome.md), la extensión de Claude para el navegador. Con tu sesión abierta y tu OK en cada paso, aplica en tu perfil todos los cambios aprobados (incluidos los perfiles en otros idiomas) o completa los formularios de "Solicitud sencilla" de las ofertas que elegiste. Al final te entrega un registro, y Claude Code lo verifica y prepara la sesión siguiente.

```mermaid
flowchart LR
    F["datos/fuentes<br/>CV actual, LinkedIn,<br/>certificados"] --> CV["/cv-linkedin"]
    CV --> P["datos/perfil<br/>hechos verificados,<br/>CV en PDF, cambios<br/>de LinkedIn"]
    P --> PO["/postulaciones"]
    O["Ofertas y listas<br/>de empresas"] --> PO
    PO --> G["Gmail<br/>borradores o envíos"]
    PO --> X["Excel, entrevistas<br/>y dashboard"]
```

## Requisitos

- [Claude Code](https://claude.com/claude-code) (terminal, escritorio o extensión de VS Code).
- Python 3.10 o superior, con `pip install openpyxl pypdf`. Opcional: `pip install pymupdf`, para revisar el CV página por página como imagen.
- Google Chrome, Microsoft Edge o Chromium, para generar los PDF del CV.
- Para enviar o crear borradores desde el script: una cuenta de Gmail con verificación en 2 pasos (ver [Configurar Gmail](#configurar-gmail)). Sin eso, el agente prepara los correos igual y los mandas tú.

## Instalación

### Opción A: clonar el repositorio (recomendada)

Tu búsqueda vive dentro de la carpeta del repositorio, en `datos/`, que git ignora.

```bash
git clone https://github.com/Saibot01/job-seeker-skills.git mi-busqueda
cd mi-busqueda
pip install openpyxl pypdf
claude
```

Dentro de Claude Code, las skills aparecen como `/cv-linkedin` y `/postulaciones`.

### Opción B: instalarlo como plugin

Las skills quedan disponibles en cualquier carpeta. Dentro de Claude Code:

```text
/plugin marketplace add Saibot01/job-seeker-skills
/plugin install job-seeker@job-seeker-skills
```

Después, abre Claude Code en la carpeta donde quieras guardar tu búsqueda. Las skills se llaman `/job-seeker:cv-linkedin` y `/job-seeker:postulaciones`, y crean ahí la carpeta `datos/`. Si esa carpeta es un repositorio git, agrega `datos/` a su `.gitignore`.

## Primeros pasos

1. **Deja tus archivos en `datos/fuentes/`:** tu CV actual (PDF o Word), el PDF de tu perfil de LinkedIn (en tu perfil: **Más → Guardar como PDF**), certificados y, si quieres, 3 a 5 ofertas que te interesen.
   - Suma una **captura de página completa** de tu perfil: la exportación de LinkedIn deja afuera parte de lo que se ve (Destacados, "Open to work", estadísticas, la lista completa de aptitudes). Sirve cualquier extensión o herramienta que capture la página entera. Como sugerencia, [GoFullPage](https://chromewebstore.google.com/search/GoFullPage) lo hace con un clic; sin instalar nada, en Edge usa Ctrl+Shift+S → "Capturar página completa". Antes, abre cada "ver más" y captura aparte la página "Mostrar todas las aptitudes".
2. **Escribe `/cv-linkedin`.** El agente lee todo, te muestra un diagnóstico y te hace preguntas en rondas cortas. Aprueba cada decisión antes de seguir: base de hechos, contenido del CV, diseño, PDF para personas, PDF para ATS y cambios de LinkedIn. Puedes cortar cuando quieras: al volver, retoma desde `datos/perfil/datos-y-decisiones.md`.
3. **Escribe `/postulaciones`.** La primera vez te guía por la configuración: tus datos de remitente y firma, qué CV adjuntar en cada idioma, tu pretensión salarial, qué buscas, qué no se puede decir y tus textos de presentación. Apruebas cada parte.
4. **Configura Gmail** si quieres que los correos queden en Borradores con el CV adjunto ([cómo](#configurar-gmail)). Antes del primer envío real, el agente te manda una prueba a tu propia casilla.
5. **Carga lo que tengas para postular:** capturas de ofertas, enlaces o una lista de correos de empresas ([dónde y cómo](#cargar-ofertas-y-listas-de-empresas)). Si no tienes nada, pídele que busque ofertas.

### Uso diario

Abre Claude Code en tu carpeta y escribe `/postulaciones`. El agente revisa Gmail y te dice qué hay: respuestas nuevas, entrevistas por preparar, seguimientos vencidos, borradores sin enviar y cuántos envíos te quedan hoy. Después puedes pedirle, por ejemplo:

- "Dejé 3 capturas de ofertas, evalúalas."
- "Busca ofertas de la última semana."
- "Dejé una lista de correos de empresas de software, armemos un lote."
- "Me respondió Acme, ¿qué etapa le pongo?"
- "El jueves tengo entrevista técnica con P-0012, prepárame."
- "¿Cuánto me queda neto si la oferta paga 3.500 brutos?"

Para ver las métricas sin abrir Claude Code, haz doble clic en `actualizar-dashboard.bat` (Windows) o ejecuta `sh actualizar-dashboard.sh` (macOS y Linux).

## Cargar ofertas y listas de empresas

Al agente de postulaciones se le puede dar trabajo de cuatro maneras. No hace falta ningún comando: dejas el archivo en su carpeta, o pegas el texto en el chat, y se lo pides. Las carpetas se crean en la primera configuración de `/postulaciones`.

| Lo que tienes | Dónde va | Qué le pides |
|---|---|---|
| **Capturas o PDF de ofertas** (de LinkedIn, Instagram, WhatsApp, un portal...) | `datos/postulaciones/entrada/ofertas/`, en png, jpg o pdf. Una captura puede tener varias ofertas | "Evalúa las ofertas nuevas" |
| **Enlaces o texto de ofertas** | Pégalos en el chat | "Evalúa esta oferta: ..." |
| **Una lista de correos de empresas,** para postulaciones espontáneas | `datos/postulaciones/entrada/empresas/`, en Excel, CSV, texto o captura. También puedes pegarla en el chat | "Armemos un lote con la lista de empresas" |
| **Nada todavía** | No hace falta cargar nada | "Busca ofertas de la última semana": revisa LinkedIn Empleos y portales según tu perfil de búsqueda |

**Para la lista de empresas** sirve cualquier formato. Lo ideal es una fila por empresa con el nombre, el correo y, si los tienes, el sitio web, el rubro y el país, pero alcanza con una dirección por línea.

**Qué pasa con las ofertas.** El agente evalúa cada una (puntaje, tabla de evidencia contra tu CV, salario y legitimidad) y te recomienda postular o no. Las que apruebas quedan en el Excel con un ID (`P-0001`, `P-0002`...). Las capturas pasan a `entrada/ofertas/procesadas/` con el ID delante del nombre, para que no se procesen dos veces. Si la oferta pide postular por un portal o un formulario, te da el enlace y el CV para portales.

**Qué pasa con la lista.** El agente arma una tabla y separa las direcciones buenas (RR. HH., talento, empleos, careers, jobs) de las dudosas (info@, ventas@, direcciones personales), y te pregunta qué hacer con estas. Después descarta las empresas que ya contactaste o bloqueaste, prioriza según los rubros de tu perfil de búsqueda y te propone un lote que no supera tu límite diario. El archivo queda en la carpeta: puedes seguir usándolo en días siguientes, y el agente omite las direcciones que ya registró.

Al empezar cada sesión, el agente te avisa si hay capturas nuevas o listas en esas carpetas.

## LinkedIn con Claude en Chrome

Cuando apruebas los cambios de tu perfil en `/cv-linkedin`, el agente prepara uno o más documentos, uno por sesión, para [Claude in Chrome](docs/linkedin-con-claude-en-chrome.md). Cada cambio dice en qué campo va, qué texto debería tener ahora y el texto final exacto, con los caracteres contados.

1. Abre Chrome con tu sesión de LinkedIn y el panel de la extensión.
2. Pega el documento de la sesión.
3. Aprueba cada guardado: la extensión te muestra el cambio antes de hacerlo y se detiene ante cualquier diferencia, CAPTCHA o aviso de LinkedIn.
4. Pega en Claude Code el registro que te entrega al final. El agente verifica los caracteres guardados, anota las incidencias y prepara la sesión siguiente.

Lo mismo funciona para postular: `/postulaciones` arma un texto con las ofertas que elegiste y tus respuestas aprobadas, y la extensión completa cada formulario y te pide el OK antes de enviar. Sin la extensión, los mismos documentos sirven para hacerlo a mano.

La [guía completa](docs/linkedin-con-claude-en-chrome.md) explica cada paso, los perfiles en otros idiomas, qué conviene hacer a mano y qué hacer si la sesión se corta.

## Configurar Gmail

El script entra a Gmail con una **contraseña de aplicación**: una clave de 16 letras que sirve solo para esto y se puede revocar cuando quieras, sin cambiar tu contraseña.

1. Activa la verificación en 2 pasos de tu cuenta de Google, si no la tienes: <https://myaccount.google.com/signinoptions/twosv>.
2. Crea la contraseña de aplicación en <https://myaccount.google.com/apppasswords>. Ponle de nombre "Postulaciones" y copia las 16 letras.
3. En `datos/postulaciones/config/`, copia `.env.ejemplo` como `.env` y completa `GMAIL_USUARIO` (tu dirección de Gmail) y `GMAIL_APP_PASSWORD` (la clave).
4. Prueba la conexión, sin enviar nada:

   ```bash
   python .claude/skills/postulaciones/scripts/postulaciones.py probar-conexion
   ```

No pegues la clave en el chat: el agente tiene prohibido leer `.env`. Si crees que se filtró, revócala en la página del paso 2 y crea otra.

Si Google dice que la opción no está disponible, suele ser porque la cuenta usa solo llaves de acceso, tiene Protección Avanzada o es de una organización. En ese caso el agente prepara los correos igual y tú los envías con el CV adjunto.

## Protecciones

- **Nada sale sin tu OK.** El script no envía si no recibe `--confirmo`, y el agente solo lo usa después de que apruebes el lote por sus IDs.
- **Modo borrador por defecto.** El correo queda en Borradores de Gmail con el CV adjunto y lo envías tú. Para que salga directo, cambia `modo_envio` a `envio`.
- **Sin repetidos.** No se puede escribir dos veces a la misma dirección, ni a otra dirección del mismo dominio en 60 días, salvo que lo apruebes. La hoja *No contactar* bloquea para siempre.
- **Límite diario** de envíos, con una pausa de 25 a 60 segundos entre envíos directos para que Gmail no los marque como spam.
- **Confidencialidad.** Si firmaste un NDA o hay temas que no quieres mencionar, los cargas en `terminos_prohibidos` y el script bloquea cualquier correo o CV que los contenga.
- **Sin marcadores olvidados.** Bloquea el envío si queda un `{Empresa}` o un `[Nombre]` en el texto, o si la configuración todavía tiene los datos de ejemplo.
- **CV correcto.** Comprueba que el PDF exista, que pese menos de 10 MB y que no salga de una carpeta de versiones viejas (`_anteriores`, `_backup`).
- **Contra fraudes.** Cada oferta pasa cinco chequeos de legitimidad. Si una pide dinero, documentos o datos bancarios antes de una entrevista, el agente te avisa y no la postula.
- **No inventa.** Cada dato de un correo, un formulario o una guía de entrevista sale del CV que aprobaste.
- **Respaldo.** Antes de cada cambio se copia el Excel en `seguimiento/respaldos/` (quedan los últimos 40).

## Privacidad

- Todo lo tuyo está en `datos/`, que **git ignora**. Puedes hacer `git pull` para actualizar las skills, o publicar tu propia copia del repositorio, sin subir tu CV, tus correos ni tu Excel.
- Tus credenciales de Gmail quedan en `datos/postulaciones/config/.env`, solo en tu computadora.
- Cuando el agente busca en la web, lo hace por empresa o por puesto, nunca con tu nombre, tu correo ni tu teléfono.
- **LinkedIn:** el agente lee la vista pública de LinkedIn Empleos y nunca postula ni edita tu perfil por su cuenta. Para aplicar cambios o postular con tu sesión, te prepara un texto para Claude en Chrome que pide tu OK en cada paso. Las condiciones de LinkedIn restringen las herramientas automatizadas: una edición supervisada reduce el riesgo, pero no lo elimina. Puedes hacer todo a mano con los mismos textos.

## Qué queda en tu carpeta

```text
datos/
├── fuentes/                      lo que tú aportas: CV actual, LinkedIn, certificados, foto
├── perfil/                       skill cv-linkedin
│   ├── datos-y-decisiones.md     hechos verificados, decisiones y pendientes
│   ├── cv/
│   │   ├── fuente/               CV en texto (.md) y HTML de cada versión
│   │   ├── pdf/                  todas las versiones en PDF
│   │   ├── correo/               la versión que se adjunta en los correos
│   │   ├── portales/             la versión ATS para portales y formularios
│   │   └── personal/             para imprimir o entregar en mano
│   └── linkedin/                 cambios propuestos y texto para Claude en Chrome
└── postulaciones/                skill postulaciones
    ├── config/                   config.json y .env (tus credenciales)
    ├── perfil-busqueda.md        qué buscas, criterio, alertas, confidencialidad
    ├── entrada/                  ofertas/, empresas/, busquedas/, lotes/
    ├── plantillas/               presentación, correos, evaluación, entrevista
    ├── correos/                  pendientes/ y enviados/
    ├── entrevistas/              banco de historias y una guía por entrevista
    ├── seguimiento/              postulaciones.xlsx y respaldos/
    └── dashboard/                dashboard.html
```

## Configuración

### `perfil-busqueda.md`

Es lo que hace que el agente trabaje para ti y no para un perfil genérico. Lo completa contigo en la configuración inicial:

- Qué puestos buscas, con qué nivel, y cuáles aceptas con condiciones.
- Dónde: ciudad, modalidades, países, si te mudarías.
- Cuándo una oferta encaja bien y qué alertas señalar siempre (idioma por encima de tu nivel, años de más, título obligatorio...).
- Términos de búsqueda y portales.
- Qué evidencia de tu CV mostrar según el rubro de la empresa.
- Lo que nunca se afirma (ej.: "no escribir Senior"), lo confidencial y cómo decirlo en su lugar.
- Respuestas acordadas para preguntas sensibles ("¿por qué buscas cambiar?").

Cuando cambies de criterio, díselo al agente: actualiza el archivo y deja registrada la decisión con fecha.

### `config.json`

Está en `datos/postulaciones/config/`. Las rutas son relativas a `datos/postulaciones/`.

| Campo | Qué es |
|---|---|
| `remitente_nombre`, `remitente_correo` | Cómo aparece el remitente. El correo debe ser el de Gmail configurado |
| `modo_envio` | `borrador` (queda en Gmail para que lo envíes tú) o `envio` (sale directo) |
| `limite_diario` | Máximo de correos por día, contando borradores y seguimientos |
| `pausa_entre_envios_seg` | Pausa al azar entre envíos directos, en segundos |
| `dias_habiles_para_seguimiento` | Días hábiles sin respuesta antes de proponer un seguimiento |
| `max_seguimientos` | Seguimientos por postulación |
| `dias_habiles_para_cerrar` | Días hábiles después del último seguimiento para proponer "Sin respuesta" |
| `dias_bloqueo_dominio` | Días en los que no se escribe a otra dirección de una empresa ya contactada |
| `idiomas` | Idiomas en los que postulas, ej. `["ES", "EN", "PT"]` |
| `cv` | Por idioma: `archivo` (ruta al PDF) y `nombre_adjunto` (el nombre que ve la empresa) |
| `firma` | Por idioma: el texto que el script agrega al final de cada correo |
| `pretension` | `moneda`, `periodo`, `neta` (la que se dice) y `minima_neta` (tu piso privado: nunca va en un correo) |
| `descuento_bruto_a_neto` | Fracción que se descuenta del bruto en tu país (ej. `0.11` para un 11 %). `0` si no aplica |
| `separador_miles` | `.` o `,`, para mostrar los montos |
| `terminos_prohibidos` | Palabras que nunca pueden salir en un correo ni en el CV adjunto |
| `rutas_prohibidas` | Fragmentos de ruta de los que nunca se adjunta un CV |
| `dominios_publicos` | Dominios de correo gratuitos: en ellos no se aplica el bloqueo por dominio |

### Plantillas

Los textos que usa el agente están en `datos/postulaciones/plantillas/` y son tuyos: puedes pedirle cambios o editarlos a mano. Las plantillas originales están en `.claude/skills/*/plantillas/` y solo se copian la primera vez.

## Comandos del script

El agente los usa por ti, pero también funcionan solos. Desde la carpeta del repositorio:

```bash
python .claude/skills/postulaciones/scripts/postulaciones.py estado
python .claude/skills/postulaciones/scripts/postulaciones.py sincronizar
python .claude/skills/postulaciones/scripts/postulaciones.py etapa P-0003 "Entrevista técnica" --nota "Jueves 10:00"
python .claude/skills/postulaciones/scripts/postulaciones.py salario "USD 3.500" --bruto
python .claude/skills/postulaciones/scripts/postulaciones.py dashboard --abrir
```

`python .claude/skills/postulaciones/scripts/postulaciones.py -h` muestra la lista completa. Si instalaste el plugin, el agente sabe dónde está el script; para usarlo a mano, la ruta aparece al cargar la skill.

El Excel lo puedes editar a mano (Etapa, Contacto, Encaje, Puntaje, Modalidad, Enlace y Notas), pero ciérralo antes de usar el agente. No toques *Estado del correo*, *Fecha de envío* ni *Message-ID*: el control de duplicados depende de ellos.

## Problemas comunes

| Problema | Qué hacer |
|---|---|
| "No encuentro config/config.json" | Abre Claude Code (o ejecuta el script) desde la carpeta de tu búsqueda, la que contiene `datos/`. Si es la primera vez, ejecuta `/postulaciones` o el comando `iniciar` |
| "El Excel está abierto" | Cierra `postulaciones.xlsx`. Si no está abierto, borra el archivo `~$postulaciones.xlsx` de `seguimiento/` |
| Gmail rechaza el inicio de sesión | Revisa `GMAIL_USUARIO` y la contraseña de aplicación en `.env`. Las 16 letras van sin espacios o con ellos, da igual |
| No se generan los PDF del CV | Instala Chrome o Edge, o indica la ruta del navegador en la variable `CHROME_PATH` |
| `sincronizar` tomó un boletín como respuesta | Pídele al agente que lo corrija (usa `etapa <ID> Enviado --anular-respuesta`) |

## Limitaciones

- El envío y la lectura de respuestas funcionan con Gmail. Con otro proveedor, el agente prepara los correos y los registras como enviados a mano.
- La vista pública de LinkedIn limita cuántas búsquedas se pueden hacer seguidas. Algunos portales no se dejan leer de forma automática: en esos casos, el agente te pide capturas.
- No existe un ATS universal: la skill verifica cómo se extrae el texto de tu CV, pero no puede garantizar que pase cada filtro.

## Licencia

[MIT](LICENSE).
