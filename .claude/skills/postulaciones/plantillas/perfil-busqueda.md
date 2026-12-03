# Perfil de búsqueda

Lo completa el agente de postulaciones con la persona en la configuración inicial y lo actualiza cuando la persona cambia de criterio. Lo usan la evaluación de ofertas (flujo A), la búsqueda en la web (flujo G), la redacción de correos (flujo C) y las guías de entrevista (flujo F).

Todo lo que se escriba aquí sobre la persona tiene que estar respaldado por el CV aprobado o por una decisión explícita suya.

**Estado:** sin completar
<!-- Cuando la persona lo apruebe: "aprobado el DD/MM/AAAA". -->

## 1. Qué busco

- **Puestos objetivo y nivel:** {ej.: "Backend Developer semi senior y senior", "Analista de datos junior"}
- **Puestos que acepto con condiciones:** {ej.: "full stack solo si el backend pesa más que el frontend"}
- **Lo que no busco:** {ej.: "soporte técnico", "puestos solo de QA manual"}
- **Rubros prioritarios para postulaciones espontáneas,** en orden: {1. ... 2. ... 3. ...}

## 2. Dónde

- **Ciudad o región base:** {...}
- **Modalidades que acepto:** {remoto, híbrido en ..., presencial en ...}
- **Países o mercados:** {local, remoto regional, internacional}
- **¿Acepto mudarme?:** {No | Sí, a ... | Solo si ...}. {En qué correos se menciona: por ejemplo, solo en los que van al país de destino.}
- **Ubicación para LinkedIn Empleos:** {el texto que va en `location=`, ej.: "Chile", "Remote", "Madrid, Spain"}

## 3. Criterio de encaje

Sirve para el puntaje de 1 a 5 de `plantillas/evaluacion.md`.

- **Encaje alto:** {ej.: "puestos backend con Python o Go, semi senior o senior"}
- **Encaje medio:** {ej.: "full stack con backend en Python, o backend en otro lenguaje si piden bases de datos fuertes"}
- **Alertas que siempre se señalan,** aunque no frenen la postulación:
  - {Idioma por encima del nivel real, ej.: "inglés avanzado o fluido (mi nivel: intermedio)"}
  - {Años de experiencia por encima de los míos (los míos: N)}
  - {Título obligatorio, si el mío está en curso o en trámite}
  - {Tecnologías que nunca usé y suelen aparecer como excluyentes}
  - Oferta cerrada o con más de un mes.
  - Señales de fraude (ver `plantillas/evaluacion.md`).
- **Descartes automáticos en la búsqueda web** (no se le muestran a la persona, solo se cuentan): {stacks que no tengo, ciudades donde no puedo ir si no es remoto, idiomas que no hablo}

## 4. Términos de búsqueda

En orden de prioridad. El flujo G usa hasta 4 por sesión.

1. {término}
2. {término}
3. {término}
4. {término}

**Portales que conviene revisar:** {portales de empleo del país o del rubro, sitios de empleo de empresas objetivo}

## 5. Evidencia por rubro

Para el párrafo de evidencia de los correos espontáneos: según a qué se dedica la empresa, qué bloque de `plantillas/presentacion.md` se usa. El rubro solo sirve para elegir qué evidencia mostrar: el correo nunca le cuenta a la empresa lo que hace.

| Si la empresa es de... | Usar el bloque |
|---|---|
| {rubro} | {B1} |
| {rubro} | {B2} |
| Cualquier otro | {bloque o "sin párrafo de evidencia"} |

## 6. Lo que nunca se afirma

Vale para correos, formularios, mensajes y guías de entrevista.

- {Cargos o niveles que no corresponden, ej.: "no escribir 'Senior' si el cargo no lo dice"}
- {Verbos que inflan, ej.: "no escribir 'lideré' si no lideró: los resultados de equipo se escriben 'contribuí a que el equipo...'"}
- {Tecnologías que no se presentan como experiencia práctica}
- {Nivel real de cada idioma}
- {Estado real del título}

## 7. Confidencialidad

- **Términos prohibidos:** {palabras que no pueden salir nunca, por un NDA o por pedido de la persona}. Copiarlos también a `config/config.json` → `terminos_prohibidos`, para que el script bloquee cualquier correo o CV que los contenga.
- **Cómo decirlo en su lugar:** {ej.: "técnicas nativas de la base de datos", "un banco de la región"}
- **Empresas, clientes o situaciones que no se mencionan:** {...}

## 8. Respuestas acordadas

Para formularios y guías de entrevista. Las escribe o aprueba la persona.

- **¿Por qué buscas cambiar?** → {...}
- **¿Cuándo podrías empezar?** → {...}
- **¿Tienes autorización para trabajar en ...?** → {...}
- **Pretensión:** la de `config/config.json` → `pretension.neta`. El piso (`minima_neta`) nunca se dice de entrada.
- {Otra pregunta sensible} → {...}

## 9. Registro de decisiones

Cada cambio de criterio, con fecha, para no volver a discutirlo.

| Fecha | Decisión |
|---|---|
