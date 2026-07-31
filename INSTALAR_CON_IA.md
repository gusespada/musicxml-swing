# Instrucciones para un asistente de IA

Este archivo está escrito para que lo siga un asistente de IA con acceso a
terminal (Claude Code, ChatGPT Codex, o similar) en la computadora de la
persona que lo va a usar — no para que lo lea una persona a mano. Si sos una
persona, mirá [`README.md`](README.md) en su lugar.

Objetivo: dejar instalada la herramienta "Convertir MusicXML a swing" en esta
computadora, sin pedirle a la persona que use Automator ni ningún otro
programa con interfaz gráfica.

## Paso 0 — Confirmar que el repo ya está clonado

Si todavía no clonaste este repositorio, hacelo primero:

```bash
git clone <URL-de-este-repo>
cd <carpeta-del-repo>
```

El resto de los pasos asume que tu directorio de trabajo actual es la raíz
del repositorio (donde está este archivo).

## Paso 1 — Confirmar que hay Python 3

```bash
python3 --version
```

Si falla, avisale a la persona que instale Python 3 (en macOS ya viene
instalado de fábrica; en Windows/Linux puede faltar) y esperá antes de
seguir. No intentes instalarlo vos sin que la persona lo confirme.

## Paso 2 — Detectar el sistema operativo

```bash
uname -s
```

- `Darwin` → seguí con el **Paso 3 (macOS)**.
- Cualquier otra cosa (Linux, o si estás en Windows y esto no corre) → andá
  directo al **Paso 4 (cualquier sistema operativo)**, no hay Acción rápida
  equivalente para Windows/Linux en este repo.

## Paso 3 — macOS: instalar la Acción rápida de Finder

Este repo ya incluye el paquete `.workflow` completo y probado, en
`mac/Convertir MusicXML a swing.workflow` — no hace falta crearlo con
Automator ni recrear nada, solo copiarlo al lugar correcto.

```bash
mkdir -p ~/Library/Services
cp -R "mac/Convertir MusicXML a swing.workflow" ~/Library/Services/
xattr -dr com.apple.quarantine ~/Library/Services/"Convertir MusicXML a swing.workflow" 2>/dev/null
/System/Library/CoreServices/pbs -flush 2>/dev/null
```

Notas sobre estos comandos:
- El `xattr -dr` saca la marca de "descargado de internet" si existiera (por
  ejemplo si la persona bajó un `.zip` desde GitHub en vez de clonar con
  `git`). Con `git clone` normalmente ni hace falta, pero correrlo de todas
  formas es inofensivo — no borra nada, solo quita un atributo extendido del
  archivo que acabás de copiar vos mismo.
- `pbs -flush` refresca el menú de Servicios de macOS para que la Acción
  rápida nueva aparezca sin tener que cerrar sesión o reiniciar Finder. Si el
  comando no existe en esa versión de macOS, no importa — igual va a aparecer
  al rato o al reiniciar Finder.

Verificá que quedó copiada:

```bash
ls ~/Library/Services/ | grep -i swing
```

Confirmale a la persona: "Ya está instalado. Probalo así: en Finder, clic
derecho sobre uno o más archivos `.musicxml` → Acciones rápidas → Convertir
MusicXML a swing." Si no le aparece en el menú de Acciones rápidas, decile
que abra Ajustes del Sistema → Extensiones (o Extensiones de Finder, según la
versión de macOS) y active "Convertir MusicXML a swing" a mano — algunas
versiones de macOS necesitan esa confirmación manual una sola vez para
Acciones rápidas nuevas, y no hay forma de saltear ese paso por terminal.

**Importante — no reconstruyas el `.workflow` desde cero.** Si en algún
momento necesitás modificar el script que corre la Acción rápida, no lo
hagas apuntando a un archivo `.py` externo separado: en una sesión anterior
de desarrollo de esta misma herramienta, apuntar el script de shell a un
archivo externo (por ejemplo con `python3 /ruta/a/otro/archivo.py`) falló en
producción con el error `zsh: can't open input file` — las Acciones rápidas
de Finder corren en un entorno más restringido (sandboxeado) que solo tiene
acceso garantizado a los archivos que la persona seleccionó en Finder, no a
cualquier otro archivo del disco. La solución que sí funciona, y la que ya
está aplicada dentro de este `.workflow`, es tener el script de Python
completo **embebido directamente** en la acción "Ejecutar el script Shell",
vía un heredoc (`python3 - "$@" <<'PYEOF' ... PYEOF`). Si tenés que tocar el
script, editá el `.wflow` (es un plist XML, se puede editar con
`plutil -convert xml1 -o - archivo.wflow` para leerlo) manteniendo ese mismo
patrón embebido — no lo cambies a una referencia externa.

## Paso 4 — Cualquier sistema operativo: uso por línea de comandos

Esto funciona siempre, sin importar el sistema operativo, incluso en Mac
como alternativa a la Acción rápida:

```bash
python3 convertir_swing_musicxml.py archivo.musicxml
```

Se puede pasar más de un archivo a la vez. Por cada uno se genera un
`<nombre>_swing.musicxml` al lado del original, sin tocarlo.

Si querés dejarle a la persona un acceso más cómodo que escribir el comando
cada vez, y no estás en macOS, lo más simple es ofrecerle un alias o un
acceso directo del sistema operativo que llame a ese mismo comando — pero no
es necesario para que la herramienta funcione, el comando de arriba ya
resuelve el pedido completo.

## Paso 5 — Verificación final

Antes de darle el trabajo por terminado, corré una conversión de prueba real
(no hace falta que sea una partitura de la persona, cualquier `.musicxml`
válido en 4/4 o 2/4 sirve) y confirmá que:

1. El comando (o la Acción rápida, en macOS) corre sin errores.
2. Se generó un archivo nuevo terminado en `_swing.musicxml`.
3. El archivo original no fue modificado.

Si algo falla, no le digas a la persona que "debería funcionar" — mostrale
el error real y, si podés, proponé el fix concreto antes de darlo por
resuelto.
