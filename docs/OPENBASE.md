# Openbase Coder — Estado y hallazgos (Windows / Docker)

Instalamos **Openbase Coder** en Windows usando su imagen Docker oficial
(`openbaseai/openbase`) con **Tailscale** como capa de red. Este documento resume qué
funciona, qué no, y por qué. La guía de instalación paso a paso está en
[`../GUIA-INSTALACION-OPENBASE-WINDOWS.md`](../GUIA-INSTALACION-OPENBASE-WINDOWS.md).

## ✅ Lo que funciona

- **Instalación en Docker**: contenedor `openbase-coder` corriendo y `healthy`, con la
  carpeta del proyecto montada (`/home/openbase/Projects` ⇄ carpeta de Windows).
- **Login y backend**: sesión de Openbase Cloud activa; backend `openbase_cloud`.
- **Chat / texto**: el agente *dispatcher* y los *Super Agents* **responden por chat**,
  ejecutan hilos (threads) y **crean archivos** en el proyecto. Este es el modo que
  usamos con éxito.
- **Modelo**: fijado en **Claude Sonnet** (el plan gratuito no permite Opus; con Opus el
  backend devuelve `403 "Model 'claude-opus-4-8' is not available on the free or trial
  plan"`).

## ⚠️ Problemas encontrados

### 1. Chat de voz — no funciona
La llamada de voz por el navegador falla:

- Desde `http://localhost:7999` la consola entrega la URL de LiveKit como
  `ws://<ip-tailnet>:7880`, que es **origen cruzado** respecto a `localhost` → el navegador
  lo bloquea: `could not establish signal connection: Failed to fetch`.
- Desde la URL de tailnet `:18080` el navegador bloquea el **micrófono** por no ser
  "contexto seguro" (HTTP no-localhost). Con el flag de Chrome
  `unsafely-treat-insecure-origin-as-secure` la señalización conecta, **pero no hay audio**:
  en modo Docker *userspace networking* el **UDP de medios (7882)** no fluye bien.
- El modo **Kernel TUN** (`--cap-add NET_ADMIN --device /dev/net/tun`), que la doc de la
  imagen recomienda para WebRTC, dio problemas de socket de `tailscaled` al correr como root.

**Conclusión**: el chat de **voz por navegador** no es viable en este montaje
(Docker + Tailscale userspace en Windows). La voz está diseñada para las **apps nativas**
(Mac/iOS/Android), no para el navegador de la consola.

### 2. App de Android (APK) — inestable
La app de Android es la vía prevista para la voz, pero el **APK está en beta y presenta
fallos** (llegó a no conectar/funcionar). Es el punto que bloquea probar la voz de forma
confiable, ya que en Windows no existe app de escritorio.

## Resumen

| Función | Estado |
|---|---|
| Instalación Docker + Tailscale | ✅ Funciona |
| Chat / texto con agentes | ✅ Funciona |
| Crear/editar archivos en el proyecto | ✅ Funciona (carpeta montada) |
| Modelo (Sonnet, plan gratis) | ✅ Funciona |
| **Chat de voz (navegador)** | ❌ No funciona (limitación WebRTC en Docker userspace) |
| **App Android (APK)** | ⚠️ Inestable (beta) |

## Cómo correr Openbase Coder (resumen)

```powershell
docker run -d --name openbase-coder --hostname openbase-coder --restart unless-stopped `
  -p 7999:7999 `
  -v openbase-data:/home/openbase/.openbase `
  -v "C:\Users\<USUARIO>\Documents\Proyecto-Agente:/home/openbase/Projects" `
  openbaseai/openbase

docker exec -it openbase-coder tailscale up            # unir a la tailnet
docker exec -it openbase-coder openbase-coder login    # login Openbase (ver guía: puente de puerto)
docker restart openbase-coder
```

- Consola (PC): `http://localhost:7999`
- Consola (tailnet): `http://openbase-coder.<tu-tailnet>.ts.net:18080`
- Fijar modelo al plan gratis:
  ```powershell
  docker exec openbase-coder openbase-coder defaults dispatcher-model sonnet
  docker exec openbase-coder openbase-coder defaults super-agents-model sonnet
  docker restart openbase-coder
  ```

Detalle completo en la guía de instalación enlazada arriba.
