# Motor de Inferencia (Python) · Sistemas Expertos 7E262

Del lenguaje natural al árbol semántico: escribe reglas en español; el programa construye árboles semánticos y lista modelos.

Repositorio del 2do parcial extendido para el 3er parcial: encadenamiento hacia adelante, hacia atrás e interfaz de voz.

## Archivos
- `motor.py` – lógica completa: parser de español, átomos, fórmulas, árbol semántico (α/β), cierre de ramas y modelos.
- `almacen.py` – persistencia: guarda cada base de conocimiento como .txt en la carpeta `bases/`.
- `voz.py` – interfaz de voz (VUI): faster-whisper para oír (respaldo: Google con SpeechRecognition); edge-tts, pyttsx3 o F5/E2-TTS para hablar.
- `voz_config.json` – ajustes de voz (modelo de Whisper, voz, F5/E2-TTS).
- `app.py` – interfaz gráfica con Streamlit (tablas, árbol dibujado, explicación, voz, resultados).
- `requirements.txt` – dependencias (streamlit y librerías de voz).
- `.streamlit/config.toml` – tema oscuro.
- `bases/prueba_auto.txt` – base de ejemplo para la demo.

## Instalación
### Linux
Desde la carpeta raíz del repositorio:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r 3er-parcial/requirements.txt
cd 3er-parcial
streamlit run app.py
```
Se abre en `http://localhost:8501`. Para la voz en Linux: `pyttsx3` necesita `espeak-ng` (`sudo apt install espeak-ng`), y el micrófono lo proporciona el navegador. `pedalboard` (incluido en `requirements.txt`) aplica los efectos de la «voz de villano» (tono grave y reverberación); si no se instala, la app habla con voz normal.

### Windows
Desde la carpeta raíz del repositorio:
```bash
cd 3er-parcial
py -3.12 -m pip install -r requirements.txt
py -3.12 -m streamlit run app.py
```
Alternativamente, presionar **F5** en VS Code y elegir «Motor de inferencia (Streamlit)».

## Pestañas de la aplicación
| Pestaña | Descripción |
|---|---|
| Base de conocimiento | Editar, guardar y elegir bases; árbol semántico, DPLL, modelos y consultas. |
| Hacia adelante | Ejecuta encadenamiento hacia adelante con los hechos seleccionados y muestra la traza de reglas. |
| Hacia atrás | Ejecuta encadenamiento hacia atrás para demostrar o descartar una meta elegida. |
| Voz | Interfaz de entrada y salida de voz usando Whisper y motor de TTS. |
| Akinator | Encadenamiento con preguntas de opciones: adivina la falla (adelante) o comprueba una meta (atrás). |

## Encadenamiento hacia adelante
En la pestaña 'Hacia adelante' elige en 'Hechos de partida' los hechos que se cumplen (vienen marcados los de la base) y pulsa 'Ejecutar encadenamiento hacia adelante'. Muestra la traza en el orden en que se disparan las reglas, ej.: `Paso 1 · R9 se dispara porque q = V («tiene carga la batería») y … → w = V («gira el motor al dar contacto»)` y `Paso 2 · R12 se dispara porque w = V → z = V («funciona el motor de arranque»)`. Luego tablas de hechos iniciales y deducidos; botón 'Leer resultado' lo dice en voz. Si eliges un hecho y su negación, avisa.

## Encadenamiento hacia atrás
En 'Hacia atrás' elige la Meta en el menú (primero hipótesis h1…h4, luego conclusiones de reglas), marca los hechos de partida y pulsa 'Demostrar meta'. Dice 'Se demuestra' / 'No se demuestra', dibuja el árbol de submetas (¿meta? → por Rn: SI … ENTONCES … → ¿submeta? → es un hecho) y la cadena de reglas. También se puede escribir la meta en 'O escribe la meta'. Ejemplo: meta 'gira el motor al dar contacto' → Se demuestra; 'arranca el auto' → No se demuestra.

## Modo Akinator
- **Hacia adelante:** el programa pregunta síntomas de la base (¿Gira el motor al dar contacto?) con opciones (la frase, su negación, no sé) y descarta hipótesis hasta dar 'Respuesta: …'.
- **Hacia atrás:** eliges la hipótesis meta; si eliges una opción compatible dice 'Correcto, sigue a la siguiente pregunta'; si la contradice, 'Con esa respuesta no se puede llegar a la meta' y explica por qué; al final 'Meta demostrada'. Se puede contestar con la voz.
- Ejemplo con prueba_auto: 'no gira el motor' → 'no tiene carga la batería' → Respuesta: está descargada la batería.

## Interfaz de voz
En la pestaña 'Voz' graba con el micrófono una REGLA, un HECHO o una PREGUNTA. faster-whisper transcribe la grabación; el programa la clasifica automáticamente (se puede corregir con los botones Automático/Regla/Hecho/Pregunta), traduce la frase a los formatos de la base y responde en voz.
**Formas de regla aceptadas:** 'si … entonces …', 'si …, …', 'si … …' (sin coma ni «entonces»), 'cuando …', '… por lo tanto …', '… porque …', '… si …', '… solo si …'.
- Ejemplo de regla: 'cuando el tanque no tiene gasolina el auto no arranca' → REGLA · Si no tiene gasolina el tanque entonces no arranca el auto.
- Ejemplo de hecho: 'el auto tiene batería y tiene gasolina' → HECHOS · Tiene carga la batería, Tiene gasolina el tanque.
- Ejemplo de pregunta: '¿arranca el auto?' → PREGUNTA, responde con encadenamiento hacia atrás.
Si la frase no está en la base, pide confirmar («¿Lo agrego?») antes de guardarla.
Botón 'Deshacer lo último'. También hay caja de texto si no hay micrófono.

### Configuración de voz
La voz se elige en el recuadro de voz (se guarda en `voz_config.json`). - `whisper_modelo`: `small` (por defecto; la primera vez descarga unos 460 MB), `base` o `tiny` si va lento.
- Si faster-whisper no está instalado, se usa el reconocimiento de Google (necesita internet).
- edge-tts necesita internet; sin internet usa la voz local `pyttsx3` (llamada 'voz local (pyttsx3)' en el menú).
- F5-TTS / E2-TTS opcional: instalar con `py -3.12 -m pip install f5-tts`, activar `"f5_usar": true` en `voz_config.json`, y proporcionar un archivo de referencia .wav (5–15 s) y su texto en `f5_audio_referencia` y `f5_texto_referencia`. Requiere tarjeta NVIDIA para buen rendimiento.

## Demo rápida
1. Abrir la app en `http://localhost:8501`.
2. **Base de conocimiento:** mostrar reglas e hipótesis cargadas.
3. **Hacia adelante:** con los hechos por defecto, 2 reglas se disparan; al quitar 'Tiene carga la batería', ninguna se dispara.
4. **Hacia atrás:** elegir la meta 'gira el motor al dar contacto' y pulsar 'Demostrar meta' → 'Se demuestra' con su árbol de submetas; luego 'arranca el auto' → 'No se demuestra'.
5. **Voz:** dictar «cuando el tanque no tiene gasolina el auto no arranca» (regla) y «¿gira el motor al dar contacto?» (pregunta); el programa dice en voz lo que entendió y la respuesta.
6. **Akinator hacia adelante:** contestar «no gira el motor al dar contacto» y «no tiene carga la batería» → Respuesta: está descargada la batería.
7. **Akinator hacia atrás:** meta h1; elegir «tiene carga la batería» → «no se puede llegar a la meta»; deshacer y elegir «no tiene carga la batería» → Meta demostrada.

## Video demostrativo
**Video (2–3 min):** [ver en YouTube](PENDIENTE_ENLACE) — instalación, encadenamiento hacia adelante, hacia atrás y voz.

## Componentes del sistema experto
- **Dominio de conocimiento**: primera línea de comentario del .txt; se muestra en su recuadro.
- **Base de conocimiento**: las reglas y hechos (carpeta `bases/`), más los descubrimientos.
- **Motor de inferencia**: árbol semántico, DPLL, encadenamiento hacia adelante y hacia atrás (con preguntas tipo Akinator).
- **VUI**: grabas la pista con el micrófono, Whisper la transcribe, y al final el programa dice la respuesta en voz alta.
- **Motor de explicación**: «¿por qué se descarta / confirma hN?» muestra la cadena de reglas que lleva a la contradicción.
- **Modelo de lenguaje**: Whisper (voz → texto), F5/E2-TTS o edge-tts (texto → voz) y el intérprete que acomoda la pista a las frases de la base.

## URL pública (Streamlit Community Cloud, gratis)
1. El repositorio debe ser público en GitHub.
2. Entra a https://share.streamlit.io con tu cuenta de GitHub → **Create app**.
3. Elige el repositorio, rama `main` y archivo `3er-parcial/app.py` → **Deploy**.
4. Te da una URL tipo `https://tu-app.streamlit.app` — esa es la que se entrega.
