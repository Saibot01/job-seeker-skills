# Plantillas de correo

**Estado:** sin aprobar (punto de control P1, junto con `presentacion.md`)

En la configuración inicial, el agente completa la **frase fija de presentación** de las plantillas A y B (rol, años y especialidad de la persona) en cada idioma, y la persona la aprueba. Lo que queda entre llaves se completa en cada correo.

## Reglas de redacción

- Texto plano, de 120 a 200 palabras. Un solo CV adjunto.
- La firma la agrega el script desde `config/config.json`. El cuerpo termina en "Saludos," ("Best regards,", "Atenciosamente,").
- **Asunto:** empieza con "Postulación:" ("Application:", "Candidatura:") para que se entienda antes de abrirlo. Si la oferta pide un asunto o un código de referencia, se usa tal cual.
- **Saludo:** "Hola, {Nombre}:" si hay un contacto con nombre; si no, "Hola, equipo de {Empresa}:".
- **Trato en español:** "ustedes" para un equipo; "usted" para una persona, salvo que la oferta tutee.
- **Encaje:** un párrafo de 2 o 3 frases con uno o dos bloques de `presentacion.md`, que nombre 2 o 3 cosas concretas que pide la oferta y la persona tiene.
- **No le cuentes a la empresa lo que hace** ("X procesa pagos para..."): ya lo sabe, suena flojo y ocupa espacio. El rubro de la empresa solo sirve para elegir qué evidencia mostrar (`perfil-busqueda.md`, sección 5). Cada frase tiene que decirle al lector algo que no sabe.
- Si la oferta pide algo que la persona no tiene, el correo no lo menciona. El agente se lo dice a la persona antes de redactar.
- Sin clichés ("apasionado", "proactivo", "orientado a resultados", "me encantaría formar parte de su gran equipo") y sin repetir el CV entero.
- Respeta `perfil-busqueda.md`, secciones 6 (lo que nunca se afirma) y 7 (confidencialidad).
- La disponibilidad para mudarse solo va donde `perfil-busqueda.md` lo indique.
- Las llaves `{...}` y los corchetes `[...]` son marcadores: el script bloquea el envío si queda alguno.

## Formato del archivo

Cada correo es un archivo en `correos/pendientes/`, con un encabezado entre líneas `---`:

```text
---
id: P-0007
tipo: inicial
para: rrhh@empresa.com
asunto: Postulación: Desarrollador Backend · Nombre Apellido
idioma: ES
cv: ES
---
Hola, equipo de Empresa:
...
Saludos,
```

| Campo | Valores |
|---|---|
| `id` | El ID del Excel, por ejemplo `P-0007` |
| `tipo` | `inicial` o `seguimiento` |
| `para` | Dirección de destino. Si se omite, se usa la del Excel |
| `cc` | Opcional, separadas por coma |
| `asunto` | En un seguimiento se puede omitir: el script usa "Re: " y el asunto original |
| `idioma` | Uno de `config.json` → `idiomas`. Elige la firma |
| `cv` | Un idioma con CV en `config.json` → `cv`, o `no`. En un seguimiento, por defecto `no` |
| `firma` | Opcional. `no` para que el script no agregue la firma (cuando el cuerpo ya trae una distinta) |

Nombres: `P-0007.md` para el correo inicial y `P-0007-seguimiento-1.md` para el seguimiento.

## A. Postulación a una oferta

**Asunto:** `Postulación: {Puesto} · {Nombre}` · `Application: {Position} · {Name}` · `Candidatura: {Vaga} · {Nome}`

### Español

```text
Hola, equipo de {Empresa}:

Les escribo para postularme al puesto de {Puesto} que vi en {dónde: LinkedIn, su sitio web, etc.}.

{Frase fija de presentación: rol, años y especialidad. Ej. ficticio: "Soy Backend Developer y hace 5 años trabajo con Python y PostgreSQL en comercio electrónico."}

{Encaje: 2 o 3 frases que unan lo que pide la oferta con 1 o 2 bloques de presentacion.md.}

Les adjunto mi CV. Me gustaría conversar sobre cómo puedo aportar al equipo.

Saludos,
```

### English

```text
Hello {Company} team,

I am writing to apply for the {Position} role I saw on {where}.

{Fixed introduction: role, years and specialty.}

{Fit: 2 or 3 sentences linking what the job asks for with 1 or 2 blocks from presentacion.md.}

My CV is attached. I would be glad to talk about how I can contribute to the team.

Best regards,
```

### Português

```text
Olá, equipe {da/do} {Empresa},

Escrevo para me candidatar à vaga de {Vaga} que vi {onde}.

{Apresentação fixa: cargo, anos e especialidade.}

{Encaixe: 2 ou 3 frases que liguem o que a vaga pede com 1 ou 2 blocos de presentacion.md.}

Envio meu CV em anexo e fico à disposição para conversar.

Atenciosamente,
```

## B. Postulación espontánea

**Asunto:** `Postulación: {Rol} ({2 o 3 tecnologías o especialidades}) · {Nombre}` y sus equivalentes en cada idioma.

### Español

```text
Hola, equipo de {Empresa}:

Soy {Nombre}, {rol}, y les escribo por si tienen o van a abrir búsquedas de {área} en las que pueda sumar.

{Frase fija de presentación ampliada: años, especialidad y el logro más fuerte del CV, con cifra si la hay.}

{Evidencia según el rubro: una frase del bloque que indique perfil-busqueda.md, sección 5. No le cuentes a la empresa lo que hace. Si ningún bloque suma, borra este párrafo.}

Les adjunto mi CV. Si mi perfil les interesa, con gusto converso.

Saludos,
```

### English

```text
Hello {Company} team,

I am {Name}, a {role}, and I am writing in case you have or plan to open {area} positions where I could contribute.

{Fixed extended introduction.}

{Evidence for their field: one sentence from the block chosen in perfil-busqueda.md, section 5. If no block adds anything, delete this paragraph.}

My CV is attached. If my profile is of interest, I would be glad to talk.

Best regards,
```

### Português

```text
Olá, equipe {da/do} {Empresa},

Sou {Nome}, {cargo}, e escrevo caso vocês tenham ou pretendam abrir vagas de {área} em que eu possa contribuir.

{Apresentação fixa ampliada.}

{Evidência para a área: uma frase do bloco indicado em perfil-busqueda.md, seção 5. Se nenhum bloco somar, apague este parágrafo.}

Envio meu CV em anexo e, se o meu perfil interessar, fico à disposição para conversar.

Atenciosamente,
```

### Variantes de la primera frase

Reemplazan la primera frase después del saludo. El resto de la plantilla B queda igual.

**Consultora de selección** (headhunters y agencias). En las consultoras, el párrafo de evidencia se borra.

```text
ES: Soy {Nombre}, {rol}, y les escribo por si tienen búsquedas, propias o de sus clientes, en {rubros} en las que pueda encajar.
EN: I am {Name}, a {role}, and I am writing in case you have searches, your own or for your clients, in {fields} where my profile could fit.
PT: Sou {Nome}, {cargo}, e escrevo caso vocês tenham processos seletivos, próprios ou de seus clientes, em {áreas} em que eu possa me encaixar.
```

**Convocatoria a un banco de talentos** que la persona vio publicada:

```text
ES: Soy {Nombre}, {rol}, y les escribo por la convocatoria a su banco de talentos que vi en {dónde}.
EN: I am {Name}, a {role}, and I am writing in response to the talent pool call I saw on {where}.
PT: Sou {Nome}, {cargo}, e escrevo em resposta à chamada para o banco de talentos de vocês que vi {onde}.
```

### Variante para empresas de otro rubro

Opcional. Cuando la empresa no es del rubro principal de la persona, los logros del rubro pesan menos que lo transferible: capacidad de aprender, herramientas, forma de trabajar. Si la persona la quiere, el agente la redacta en la configuración inicial con hechos del CV y la deja aquí, con su asunto. Si la firma tiene que cambiar (por ejemplo, un cargo menos específico), el encabezado lleva `firma: no` y el cuerpo termina con la firma escrita.

```text
{Variante para otro rubro, si la persona la pide}
```

## C. Seguimiento

Se envía en el mismo hilo, sin adjunto, después de `dias_habiles_para_seguimiento` días hábiles sin respuesta. Uno solo por postulación (`max_seguimientos` en `config.json`).

### Español

```text
Hola, {Nombre o "equipo de Empresa"}:

Les escribo para dar seguimiento a mi correo del {fecha de envío} sobre {el puesto de Puesto | posibles búsquedas de área}. Sigo con interés y con disponibilidad para conversar cuando les quede bien.

Saludos,
```

### English

```text
Hello {Name or "Company team"},

I am following up on my email from {date} about {the Position role | possible openings in area}. I am still interested and available to talk whenever it suits you.

Best regards,
```

### Português

```text
Olá, {Nome ou "equipe da Empresa"},

Escrevo para dar seguimento ao meu e-mail de {data} sobre {a vaga de Vaga | possíveis oportunidades em área}. Continuo com interesse e disponível para conversar quando for conveniente.

Atenciosamente,
```

## D. Respuestas a reclutadores

No salen por el script. El agente las deja como borrador de respuesta en el hilo de Gmail y la persona las envía. Días, horarios, salario y disponibilidad los da siempre la persona.

### D1 · Coordinar una entrevista

```text
ES: Hola, {Nombre}:

Muchas gracias por la respuesta. Con gusto coordino la entrevista. Tengo disponibilidad {días y horarios que indique la persona, con zona horaria}.

Saludos,

EN: Hello {Name},

Thank you for your reply. I would be happy to schedule the interview. I am available {days and times, with time zone}.

Best regards,

PT: Olá, {Nome},

Agradeço o retorno. Será um prazer agendar a entrevista. Tenho disponibilidade {dias e horários, com fuso horário}.

Atenciosamente,
```

### D2 · Responder a un rechazo

```text
ES: Hola, {Nombre}:

Gracias por avisarme y por el tiempo dedicado. Si más adelante se abre una búsqueda en la que encaje, me gustaría que me tengan en cuenta.

Saludos,

EN: Hello {Name},

Thank you for letting me know and for your time. If a position that fits my profile opens in the future, I would be glad to be considered.

Best regards,

PT: Olá, {Nome},

Agradeço o aviso e o tempo dedicado. Se no futuro surgir uma vaga que combine com o meu perfil, gostaria que me considerassem.

Atenciosamente,
```
