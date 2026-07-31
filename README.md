# Convertir MusicXML a swing

Convierte una partitura en subdivisión binaria (2/4 o 4/4) a su equivalente
escrito "con swing" (12/8 o 6/8): las parejas de corcheas pasan a negra +
corchea, se ajustan las ligaduras y se elimina cualquier indicación de texto
"swing" que haya quedado suelta. El archivo original nunca se modifica —
siempre se genera una copia nueva terminada en `_swing.musicxml`.

Pensado para partituras escritas en subdivisión binaria que deben tocarse
"con swing", sin cambios rítmicos complejos. Conserva otros compases (por
ejemplo 3/2) sin tocarlos. Antes de usarla en una partitura importante, abrí
el archivo generado en MuseScore o Sibelius y revisalo visualmente. Si no
funciona como esperás, cargá el `.musicxml` directamente en un asistente de
IA (Claude Code, ChatGPT, etc.) y pedile el ajuste puntual que necesites.

No tiene dependencias fuera de la librería estándar de Python — corre en
macOS, Windows y Linux con Python 3 instalado, nada más.

## Instalación con un asistente de IA (recomendado)

Si tenés Claude Code, ChatGPT Codex, o un asistente similar con acceso a la
terminal, cloná este repositorio y pedile que siga las instrucciones de
[`INSTALAR_CON_IA.md`](INSTALAR_CON_IA.md). En Mac te deja una Acción rápida
lista para usar desde el clic derecho de Finder, sin que tengas que tocar
Automator vos mismo.

## Instalación manual

### Uso rápido en cualquier sistema operativo (línea de comandos)

```bash
python3 convertir_swing_musicxml.py partitura.musicxml
```

Podés pasarle varios archivos a la vez. Por cada uno se genera un
`<nombre>_swing.musicxml` al lado del original.

### macOS: Acción rápida de Finder (clic derecho)

1. Copiá la carpeta `mac/Convertir MusicXML a swing.workflow` de este
   repositorio a `~/Library/Services/` (podés arrastrarla con Finder, o por
   terminal: `cp -R "mac/Convertir MusicXML a swing.workflow" ~/Library/Services/`).
2. La primera vez, si macOS marca el archivo como descargado de internet,
   quitale esa marca por terminal: `xattr -dr com.apple.quarantine
   ~/Library/Services/"Convertir MusicXML a swing.workflow"`.
3. Ya aparece en Finder: clic derecho sobre uno o más `.musicxml` → **Acciones
   rápidas** → **Convertir MusicXML a swing**.

## Límites conocidos

- Pensado para partituras binarias sin cambios rítmicos complejos dentro del
  mismo compás.
- No reescribe compases que ya están en subdivisión ternaria (por ejemplo
  3/2): esos quedan intactos.
- Es un script determinístico, no usa IA — la conversión siempre da el mismo
  resultado para la misma entrada.

## Licencia

MIT — ver [`LICENSE`](LICENSE). Hecho por [Gus Espada](https://gusespada.com),
director de coro. También en [eacoreutas.com](https://eacoreutas.com).
