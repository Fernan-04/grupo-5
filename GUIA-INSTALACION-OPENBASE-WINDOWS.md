# Guía de instalación de Openbase Coder en Windows (Docker)

Guía paso a paso para instalar y dejar corriendo **Openbase Coder** en Windows usando
Docker Desktop. Incluye los puntos donde es fácil trabarse y cómo evitarlos.

> **Tiempo estimado:** 15–25 min (la primera vez descarga imagen + modelos de voz).

---

## 0. Requisitos previos (tenerlos ANTES de empezar)

- [ ] **Docker Desktop** instalado y **abierto** (el icono de la ballena debe estar activo).
  Verifica en PowerShell:
  ```powershell
  docker info --format "{{.ServerVersion}}"
  ```
  Si da error → abre Docker Desktop y espera a que diga "Running".
- [ ] Una cuenta gratuita de **Tailscale** (https://tailscale.com) y la app de Tailscale
  instalada en tu teléfono o PC desde donde te vas a conectar.
- [ ] Una cuenta de **Openbase** (https://app.openbase.cloud).
- [ ] Navegador a mano para aprobar los dos logins.

---

## ⚠️ Bloqueos comunes (léelos, te ahorran dolores de cabeza)

1. **Al pegar comandos en PowerShell a veces se DUPLICAN.**
   Ej.: `tailscale up` + `docker...` pegados dan `unknown subcommand: updocker`.
   → Si una línea se ve rara, presiona `Esc` y **escríbela a mano** una sola vez.

2. **El contenedor aparecerá como `unhealthy` al principio. ES NORMAL.**
   Los servicios NO arrancan hasta completar los dos logins (Tailscale + Openbase).
   No lo borres ni lo reinicies antes de tiempo.

3. **El login de Openbase redirige a `http://127.0.0.1:<PUERTO>` que vive DENTRO del
   contenedor**, no en tu Windows. Por eso hay que "puentear" ese puerto con `netsh`
   desde una terminal **como Administrador**. Sin el puente, el navegador da error.

4. **La carpeta de proyectos y el arranque automático NO vienen por defecto.**
   Si los quieres, hay que crear el contenedor con esas opciones desde el inicio
   (ver Paso 8, opcional).

---

## Paso 1 — Descargar la imagen oficial

```powershell
docker pull openbaseai/openbase
```
Espera a que diga `Status: Downloaded newer image...`.

## Paso 2 — Crear y arrancar el contenedor

```powershell
docker run -d --name openbase-coder --hostname openbase-coder -p 7999:7999 -v openbase-data:/home/openbase/.openbase openbaseai/openbase
```
- `-v openbase-data:...` guarda logins, identidad de Tailscale y la base de datos
  (sobrevive reinicios y actualizaciones).

Verifica que arrancó:
```powershell
docker ps --filter "name=openbase-coder"
```
Verás `Up ... (health: starting)` o `(unhealthy)` → **es esperado** en esta etapa.

## Paso 3 — Conectar a Tailscale (red)

```powershell
docker exec -it openbase-coder tailscale up
```
Copia la URL que imprime (tipo `https://login.tailscale.com/a/xxxx`), ábrela en el
navegador y **aprueba el dispositivo**. Debe terminar diciendo `Success.`

## Paso 4 — Anotar la IP de tailnet del contenedor

```powershell
docker exec openbase-coder tailscale ip -4
```
Anota la IP (ej. `100.80.139.19`). La usarás en el Paso 6.

## Paso 5 — Iniciar el login de Openbase (NO cierres esta terminal)

```powershell
docker exec -it openbase-coder openbase-coder login
```
Imprimirá una URL larga. **Fíjate en el número de PUERTO** que aparece en
`redirect_uri=http%3A%2F%2F127.0.0.1%3A<PUERTO>%2F...` (ej. `52807`).
La terminal quedará "Waiting for you to finish logging in...". **Déjala abierta.**

## Paso 6 — Puentear el puerto (PowerShell COMO ADMINISTRADOR)

Abre **otra** PowerShell con clic derecho → "Ejecutar como administrador".
Reemplaza `<PUERTO>` (Paso 5) y `<IP>` (Paso 4):
```powershell
netsh interface portproxy add v4tov4 listenport=<PUERTO> listenaddress=127.0.0.1 connectport=<PUERTO> connectaddress=<IP>
```
Si no imprime nada, funcionó.

## Paso 7 — Completar el login en el navegador

Abre la URL larga del Paso 5 en tu navegador y termina de iniciar sesión.
La terminal del Paso 5 debería confirmar el login.

## Paso 8 — Reiniciar para que los servicios tomen las credenciales

```powershell
docker restart openbase-coder
```

## Paso 9 — Verificar que quedó SANO

```powershell
docker ps --filter "name=openbase-coder"
curl http://localhost:7999/api/health/
```
Objetivo: `Up ... (healthy)` y respuesta `{"status":"ok"}`.

## Paso 10 — Limpiar el puente de puerto (opcional, ya no se necesita)

PowerShell **como Administrador**:
```powershell
netsh interface portproxy delete v4tov4 listenport=<PUERTO> listenaddress=127.0.0.1
```

---

## Cómo usar Openbase Coder

Averigua el nombre completo de tu tailnet:
```powershell
docker exec openbase-coder tailscale status --json | ConvertFrom-Json | %{ $_.Self.DNSName }
```
Ejemplo de salida: `openbase-coder.tailXXXXXX.ts.net.`

- **Consola web:** `http://openbase-coder.tailXXXXXX.ts.net:18080`
- **App iOS / Android:** Ajustes → **Backend Host** → `openbase-coder.tailXXXXXX.ts.net`
- **Health local:** `http://localhost:7999/api/health/`

---

## Opcional — Recrear con arranque automático + carpeta de proyectos montada

Si quieres que arranque solo al prender Windows y que los agentes trabajen sobre tus
archivos, borra el contenedor (el volumen con tus logins se conserva) y recréalo:

```powershell
docker rm -f openbase-coder
docker run -d --name openbase-coder --hostname openbase-coder --restart unless-stopped -p 7999:7999 -v openbase-data:/home/openbase/.openbase -v "C:\Users\TU_USUARIO\Proyectos:/home/openbase/Projects" openbaseai/openbase
```
Como el volumen `openbase-data` ya tiene tus logins, **no** repites Tailscale ni Openbase.
Solo espera a que quede `healthy`.

---

## Comandos útiles de mantenimiento

```powershell
# Ver logs en vivo
docker logs -f openbase-coder

# Estado detallado de salud
docker inspect --format "{{.State.Health.Status}}" openbase-coder

# Reiniciar
docker restart openbase-coder

# Detener / arrancar
docker stop openbase-coder
docker start openbase-coder

# Actualizar a la última imagen (conserva tus datos)
docker pull openbaseai/openbase
docker rm -f openbase-coder
# (vuelve a ejecutar el docker run del Paso 2 u 8)
```

---

## Backend con Claude Code (opcional, sin puentear puertos)

```powershell
docker exec -it openbase-coder openbase-coder claude login   # abre URL, pega el código
docker exec -it openbase-coder openbase-coder backend use claude_code
docker restart openbase-coder
```
