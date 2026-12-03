# Evaluación de una oferta

Formato que el agente usa en el flujo A, paso 3. Se le muestra a la persona antes del alta. Lo esencial se guarda en el Excel: `Puntaje` y una línea en `Notas`.

## Formato

```markdown
### {Empresa} · {Puesto} · {Puntaje}/5 ({Encaje})

{Una línea con el motivo del puntaje y la recomendación: postular o no, idioma y CV.}

| Requisito | Importancia | Cita de la oferta | Cumple | Respaldo en el CV o lo que falta |
|---|---|---|---|---|
| ... | Excluyente / Central / Deseable | "texto textual" | Sí / En parte / No | línea del CV aprobado |

**Salario:** {resultado del comando `salario`, o "no publicado"}. {Pregunta para RR. HH. si no dice bruto o neto.}
**Legitimidad:** {Confiable / Con dudas / Sospechosa}: {motivo en una línea}.
**Brecha principal:** {la que más puede pesar en la entrevista, y cómo responderla}.
```

## Tabla de evidencia: dos pasadas

1. **Solo con la oferta**: requisito, importancia y cita textual. Importancia:
   - **Excluyente**: la oferta lo exige ("mínimo", "excluyente", "requisito") o es el núcleo del título.
   - **Central**: responsabilidad principal o algo que se repite.
   - **Deseable**: "se valora", "no excluyente", "deseable".
2. **Con el CV aprobado**: si cumple y con qué línea. La importancia no se cambia después de leer el CV: así la evaluación no se acomoda a lo que la persona tiene.

Se incluyen los requisitos que la persona cumple, no solo los que le faltan. Máximo 10 filas: si sobran, se recortan las deseables.

## Puntaje de 1 a 5

Juicio único con un decimal, no una suma. Se miran cinco cosas:

| Dimensión | Pregunta |
|---|---|
| Encaje con el CV | ¿Cuántos requisitos excluyentes y centrales cumple, y con qué evidencia? |
| Objetivo | ¿Es de los puestos que busca? Ver `perfil-busqueda.md`, secciones 1 y 3 |
| Salario | Si se publica, ¿llega a la pretensión en neto? Si no se publica, no mueve el puntaje |
| Empresa | Estabilidad, rubro, modalidad, lo que se sepa |
| Alertas | Las de `perfil-busqueda.md`, sección 3, más oferta cerrada y señales de fraude |

| Puntaje | Encaje | Qué se recomienda |
|---|---|---|
| 4.0 a 5.0 | Alto | Postular |
| 3.0 a 3.9 | Medio | Postular salvo que la persona diga que no, y nombrar la brecha principal |
| 1.0 a 2.9 | Bajo | Recomendar no postular y explicar por qué; decide la persona |

## Legitimidad: cinco chequeos

| Chequeo | Bien | Para dudar |
|---|---|---|
| Correo de contacto | Dominio propio de la empresa | Correo gratuito (gmail, hotmail) a nombre de una empresa grande |
| Rastro público | Sitio, redes con historia o noticias (una búsqueda como máximo) | Nada en la web con ese nombre |
| Oferta concreta | Tecnologías, responsabilidades y requisitos claros | Texto genérico, salario irreal, "sin experiencia, gana mucho" |
| Fecha | Publicación reciente o fecha visible | Sin fecha o vieja (anotarlo, no es motivo para descartar) |
| Pedidos raros | Ninguno | Pagar algo, mandar documentos de identidad o datos bancarios antes de una entrevista, pasar todo a un chat privado, instalar o ejecutar algo |

- **Confiable**: todo bien, o solo falta la fecha.
- **Con dudas**: falta rastro público o hay una señal débil. Se postula igual.
- **Sospechosa**: un pedido raro, o un correo gratuito sumado a otra señal. No se postula hasta que la persona decida.
