# Textos de presentación

**Estado:** sin aprobar (punto de control P1)
**Fuente de los hechos:** `datos/perfil/datos-y-decisiones.md` y el CV en texto de `datos/perfil/cv/fuente/`. Ningún dato puede faltar en el CV aprobado.
**Confidencialidad y límites:** `perfil-busqueda.md`, secciones 6 y 7.

El agente reemplaza cada `{...}` con textos de la persona, en cada idioma de `config.json` → `idiomas`, y se los muestra para el punto de control P1. Los ejemplos son ficticios: muestran el nivel de detalle esperado y se borran al completar el archivo.

## 1. Presentación corta

Para formularios ("Cuéntanos sobre ti", "¿Por qué te interesa?"), mensajes a reclutadores o el primer párrafo de un correo. De 3 a 5 frases: rol y años, especialidad y herramientas, un logro concreto (con cifra si la hay) y qué busca.

> Ejemplo ficticio: *Soy Backend Developer. Hace 5 años trabajo con Python y PostgreSQL en comercio electrónico y, desde 2025, también con Go y Kubernetes. En mi empleo actual rediseñé la API de pagos con el equipo y bajamos un 35 % su tiempo de respuesta. Busco sumarme a un equipo de producto donde pueda trabajar en sistemas con mucho tráfico.*

### Español

```text
{Presentación corta en español}
```

### English

```text
{Short introduction in English}
```

### Português

```text
{Apresentação curta em português}
```

## 2. Bloques de evidencia

Sirven para armar el párrafo de encaje de cada correo: se eligen uno o dos según lo que pida la oferta, se adaptan las palabras a la oferta y no se agregan hechos. Conviene tener entre 4 y 8 bloques, uno por cada tema fuerte del CV.

| Bloque | Úsalo cuando la oferta pide |
|---|---|
| B1 · {tema} | {palabras clave que lo activan} |
| B2 · {tema} | {...} |
| B3 · {tema} | {...} |
| B4 · {tema} | {...} |

> Ejemplo ficticio, B1 · Rendimiento de APIs (cuando la oferta pide rendimiento, escalabilidad, PostgreSQL o caché):
> *ES: En mi empleo actual rediseñé con el equipo la API de pagos: agregamos caché con Redis, reescribí las consultas más lentas en PostgreSQL y bajamos un 35 % el tiempo de respuesta en hora pico.*

### B1 · {tema}

```text
ES: {1 o 2 frases: dónde, qué hizo, con qué y qué resultado}
EN: {...}
PT: {...}
```

### B2 · {tema}

```text
ES: {...}
EN: {...}
PT: {...}
```

### B3 · {tema}

```text
ES: {...}
EN: {...}
PT: {...}
```

### B4 · {tema}

```text
ES: {...}
EN: {...}
PT: {...}
```
