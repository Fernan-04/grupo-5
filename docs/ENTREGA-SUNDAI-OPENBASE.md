# Entrega — SUNDAI LATAM · OpenBase · Voice Agents

> **Misión**: descubrir qué cambia cuando el agente sigue trabajando sin ti. Usar la voz
> (y, en nuestro entorno, el chat) como interfaz para **dirigir, aprobar y revisar** trabajo
> autónomo.

**Equipo**: Grupo 5 · **Entorno**: Windows 11 (sin Mac) → ruta **Docker** (reto opcional).
**Repos**: código del caso en `Fernan-04/grupo-5`; OpenBase en `openbase-community/openbase`.

---

## TL;DR

- ✅ Pusimos **OpenBase Coder a funcionar en Windows con Docker** (reto opcional cumplido).
- ✅ Lo usamos **a nivel coder por chat**: dirigimos al agente, creó archivos y ejecutó hilos.
- ✅ Construimos un **caso real** — *Suite Visual Profesional* — pensado para dirigirse por voz.
- ⚠️ La **voz por navegador no funcionó** en Docker/Windows (limitación técnica documentada);
  el **APK de Android** es inestable. Nos concentramos en el **chat como interfaz**, que ya
  entrega el valor central de la misión.

---

## RETO 1 — OpenBase como coder: nuestra experiencia real

### Qué construimos
En el workspace montado en OpenBase levantamos **Suite Visual Profesional**, un esqueleto
full-stack (FastAPI + Next.js) donde subes una imagen de referencia, un agente **analiza su
estilo** y **genera** nuevas imágenes aplicando ese estilo y un preset de dirección de arte.
El código vive en `backend/` y `frontend/` de este repo, con **33 tests de backend + 9 de
frontend en verde** y build de Next.js OK. La generación arranca **simulada** (sin costo) y
se cambia a IA real (**Google Gemini**) poniendo una sola clave — ver `README.md`.

> Elegimos este caso porque la dirección de arte es **iterativa y con las manos ocupadas**
> (mirando referencias): el escenario ideal para "dirigir por voz mientras el agente trabaja".

### Cómo usamos OpenBase
1. **Instalación en Docker (Windows)** con la imagen oficial `openbaseai/openbase` y
   **Tailscale** como red.
2. **Unión a la tailnet** (`tailscale up`) y **login** de OpenBase Cloud (OAuth).
3. **Carpeta del proyecto montada** en el contenedor (`/home/openbase/Projects` ⇄ carpeta de
   Windows), para que lo que el agente crea aparezca directo en el disco.
4. **Dirigimos al agente por chat** (dispatcher / Super Agents): pedir tareas, ver hilos,
   aprobar, revisar salidas y archivos generados.

### Qué funcionó ✅
- **Instalar y correr en Windows/Docker**: contenedor `healthy`, consola en `localhost:7999`
  y en la tailnet `:18080`.
- **El chat como interfaz de coder**: el agente responde, mantiene hilos (running/completed) y
  **crea/edita archivos** en el proyecto. Se siente el núcleo de la misión: *el agente sigue
  trabajando y tú revisas/apruebas*.
- **Selección de modelo**: en plan gratuito, fijar **Claude Sonnet** con
  `openbase-coder defaults dispatcher-model sonnet` (y `super-agents-model`).
- **Carpeta montada**: trabajo del agente visible al instante en Windows, sin `docker cp`.

### Qué NO funcionó ⚠️
- **Voz por navegador**: `could not establish signal connection: Failed to fetch` desde
  `localhost` (LiveKit en IP de tailnet = origen cruzado); en la URL de tailnet el navegador
  bloquea el micrófono por contexto inseguro; con el flag de Chrome la señalización conecta
  **pero no hay audio** (el UDP de medios no fluye en *userspace networking*). El modo
  **Kernel TUN** dio problemas de socket como root. → Detalle en
  [`OPENBASE.md`](OPENBASE.md).
- **APK de Android**: en beta, inestable (fue el bloqueo para probar voz de forma confiable).
- **Fricción del login**: el OAuth redirige a un `127.0.0.1:<puerto>` **dentro del
  contenedor**; hubo que **puentear el puerto** por la tailnet con `netsh` — nada obvio.
- **Modelo por defecto = Opus**: en plan gratis devuelve
  `403 "Model 'claude-opus-4-8' is not available on the free or trial plan"`.

### Qué aprendimos 💡
- **La red es el corazón** de OpenBase (Tailscale). En Docker *userspace*, TCP (señalización,
  API) va bien, pero el **UDP de medios (voz)** es el punto débil → la voz por navegador no es
  viable ahí; está pensada para las **apps nativas**.
- **El chat ya cumple la misión**: aun sin voz, dirigir un agente autónomo y revisar/aprobar
  su trabajo **cambia el flujo** — dejas de "escribir código" y pasas a **dirigir y revisar**.
- **Detalles que ahorran horas**: montar la carpeta de proyectos desde el inicio, fijar el
  modelo al plan, y saber que el agente trabaja en el *filesystem del contenedor*.

---

## OPCIONAL — Voice AI en Windows con Docker (lo que exploramos)

Sin Mac/Linux, seguimos la invitación del reto y usamos **Docker Desktop en Windows**. Guía
reproducible completa en [`../GUIA-INSTALACION-OPENBASE-WINDOWS.md`](../GUIA-INSTALACION-OPENBASE-WINDOWS.md).

Resumen de arranque:
```powershell
docker run -d --name openbase-coder --hostname openbase-coder --restart unless-stopped `
  -p 7999:7999 `
  -v openbase-data:/home/openbase/.openbase `
  -v "C:\Users\<USUARIO>\Documents\Proyecto-Agente:/home/openbase/Projects" `
  openbaseai/openbase
docker exec -it openbase-coder tailscale up            # unir a la tailnet
docker exec -it openbase-coder openbase-coder login    # login (puente de puerto por tailnet)
docker restart openbase-coder
docker exec openbase-coder openbase-coder defaults dispatcher-model sonnet
docker exec openbase-coder openbase-coder defaults super-agents-model sonnet
docker restart openbase-coder
```

**Hallazgo clave sobre la voz**: en `LIVEKIT_NETWORK_MODE=tailscale` con red *userspace*, la
señalización (WS/TCP, puerto 7880) se enruta por `tailscale serve`, pero los **medios WebRTC
(UDP 7882)** no atraviesan bien la NAT del contenedor. El propio repo sugiere **Kernel TUN**
(`--cap-add NET_ADMIN --device /dev/net/tun`) para WebRTC, pero en nuestra prueba
`tailscaled` falló al correr como root. **Conclusión honesta**: la voz por navegador en
Windows/Docker no quedó operativa; el camino soportado es la **app nativa**, hoy inestable en
Android. Por eso el prototipo se **dirige por chat**, que sí funciona de punta a punta.

---

## RETO 2 — Casos de uso con la voz como interfaz

### Caso destacado: **Suite Visual dirigida por voz** 🎨🎙️
Un estudio de contenido visual donde un **director habla** y un **agente genera de forma
autónoma** mientras tú revisas y apruebas — sin teclado, con las manos y la vista en las
referencias.

**Flujo por voz:**
1. *"Sube esta referencia y dime su estilo."* → el agente analiza (paleta, mood, composición).
2. *"Genera 3 variantes de este producto en estilo minimalista con esa paleta."* → el agente
   lanza la generación en segundo plano (trabajo autónomo).
3. *"Enséñame las variantes."* → revisas la galería.
4. *"Aprueba la número 2, descarta el resto y genera 2 más parecidas a esa."* → apruebas y
   rediriges, todo por voz.

**Por qué la voz encaja aquí (y conecta con la misión):**
- La dirección de arte es **iterativa** y **hands-busy**; hablar es más rápido que teclear
  prompts largos.
- El agente **sigue trabajando sin ti** (genera mientras miras otra cosa); tú **diriges,
  apruebas y revisas** → exactamente *"qué cambia cuando el agente trabaja sin ti"*.
- Ya tenemos el backend/endpoints (`/analyze`, `/generate`, `/generations`): la voz sería la
  capa de intención sobre esta API.

### Otras ideas (abanico)
- **Guía de caminata / turismo (hands-free)**: un agente que conoce tu ubicación GPS y te
  narra la historia del lugar mientras avanzas; le preguntas por voz ("¿qué es ese edificio?")
  y sigue investigando en segundo plano.
- **Tutor de código por voz**: dictas un objetivo, el agente implementa y corre tests de forma
  autónoma; tú revisas diffs y **apruebas por voz** ("acepta el cambio, pero renombra esa
  función").
- **Asistente de campo / operaciones**: técnico con las manos ocupadas dicta reportes y pide
  al agente que abra tickets, busque manuales y prepare el resumen.

---

## Cierre

Lo que más nos marcó no fue "usar voz", sino comprobar que **dirigir a un agente autónomo y
limitarte a revisar/aprobar cambia el rol**: de escribir, a **dirigir**. En Windows/Docker la
voz aún no fluye (medios UDP), pero el **chat ya entrega ese cambio de flujo**, y el caso
*Suite Visual* muestra dónde la voz lo llevaría al siguiente nivel.

Referencias en este repo: [`README.md`](../README.md) ·
[`OPENBASE.md`](OPENBASE.md) ·
[`GUIA-INSTALACION-OPENBASE-WINDOWS.md`](../GUIA-INSTALACION-OPENBASE-WINDOWS.md) ·
[`ideas/suite-visual-profesional-plan.md`](ideas/suite-visual-profesional-plan.md).
