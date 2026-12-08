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
- `bases/caso_dc_1_gotham.txt`, `caso_dc_2_metropolis.txt`, `caso_dc_3_linterna.txt` – casos de detective de DC (modo caso).
- `bases/personajes_dc.txt` – 145 personajes de DC para el modo Akinator.
- `bases/informes/` – informes policiales de cada caso en 4 dificultades (fácil, medio, difícil, extremo).
- `generar_casos.py` / `generar_dc.py` – generan las bases anteriores (`python generar_casos.py`, `python generar_dc.py`).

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
| Akinator | Encadenamiento con preguntas de opciones sobre `personajes_dc`: adivina el personaje (adelante) o comprueba una meta (atrás). |

## Encadenamiento hacia adelante
En la pestaña 'Hacia adelante' elige en 'Hechos de partida' los hechos que se cumplen (vienen marcados los de la base) y pulsa 'Ejecutar encadenamiento hacia adelante'. Muestra la traza en el orden en que se disparan las reglas, ej. con `caso_dc_1_gotham` y los hechos «las víctimas quedaron riendo» y «los testigos vieron una cara pintada de blanco»: `Paso 1 · R3 se dispara porque r = V («las víctimas quedaron riendo») → s = V («el culpable usa gas de la risa»)`, `Paso 2 · R5 se dispara porque t = V («los testigos vieron una cara pintada de blanco») → u = V («el culpable tiene aspecto de payaso»)` y `Paso 3 · R34 se dispara porque s = V → t₂ = F («el culpable no es el Pingüino»)`, y así hasta descartar a los demás sospechosos. Luego tablas de hechos iniciales y deducidos; botón 'Leer resultado' lo dice en voz. Si eliges un hecho y su negación, avisa.

## Encadenamiento hacia atrás
En 'Hacia atrás' elige la Meta en el menú (primero las hipótesis h1…h5, luego conclusiones de reglas), marca los hechos de partida y pulsa 'Demostrar meta'. Dice 'Se demuestra' / 'No se demuestra', dibuja el árbol de submetas (¿meta? → por Rn: SI … ENTONCES … → ¿submeta? → es un hecho) y la cadena de reglas. También se puede escribir la meta en 'O escribe la meta'. Ejemplo con `caso_dc_1_gotham` y el hecho «las víctimas quedaron riendo»: meta 'h2: el culpable no es el Pingüino' → Se demuestra, cadena `por R34: SI s ENTONCES ¬t₂ → por R3: SI r ENTONCES s`; meta 'h1: el culpable es el Guasón' → No se demuestra (con un solo hecho faltan pistas).

## Modo Akinator
- **Hacia adelante:** el programa pregunta síntomas de la base (¿Gira el motor al dar contacto?) con opciones (la frase, su negación, no sé) y descarta hipótesis hasta dar 'Respuesta: …'.
- **Hacia atrás:** eliges la hipótesis meta; si eliges una opción compatible dice 'Correcto, sigue a la siguiente pregunta'; si la contradice, 'Con esa respuesta no se puede llegar a la meta' y explica por qué; al final 'Meta demostrada'. Se puede contestar con la voz.
- Usa siempre `bases/personajes_dc.txt` (145 personajes). Piensa en uno, pulsa «empezar» y contesta; una barra muestra cuántos quedan y, cuando quedan 24 o menos, aparecen sus tarjetas (las descartadas se apagan, la confirmada se ilumina).

## Modo caso (detective)
Al elegir una base `caso_dc_*` en «Base de conocimiento», el recuadro de descubrimientos se convierte en un juego: eres el comisionado Jim Gordon, lees el **informe policial** (eliges la dificultad: fácil, medio, difícil o extremo) y contestas Sí / No / No sé a cada pregunta. Cada respuesta se agrega como hecho y el motor descarta sospechosos (tarjetas que se apagan). El veredicto sale tras al menos 10 preguntas: «¡CASO RESUELTO!» si tus deducciones llevan al culpable, con una tabla de tus respuestas contra lo que dice el informe. Hay un modo «contrarreloj» opcional (30 s por pregunta).
- Casos: la Galería de Arte de Gotham, el vuelo 107 sobre Metrópolis y el Linterna Verde en la base militar.
- Los informes están en `bases/informes/<caso>.txt` (secciones `[fácil]`, `[medio]`, …); tras editarlos, ejecuta `python generar_casos.py`.

## Interfaz de voz
En la pestaña 'Voz' graba con el micrófono una REGLA, un HECHO o una PREGUNTA. faster-whisper transcribe la grabación; el programa la clasifica automáticamente (se puede corregir con los botones Automático/Regla/Hecho/Pregunta), traduce la frase a los formatos de la base y responde en voz.
**Formas de regla aceptadas:** 'si … entonces …', 'si …, …', 'si … …' (sin coma ni «entonces»), 'cuando …', '… por lo tanto …', '… porque …', '… si …', '… solo si …'.
- Ejemplo de regla (base `caso_dc_1_gotham`): 'cuando hay enredaderas en la escena el culpable controla las plantas' → REGLA · Si hay enredaderas en la escena entonces el culpable controla las plantas.
- Ejemplo de hecho: 'las víctimas quedaron riendo' → HECHO · Las víctimas quedaron riendo.
- Ejemplo de pregunta: '¿el culpable no es el Pingüino?' → PREGUNTA, responde con encadenamiento hacia atrás.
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
3. **Hacia adelante:** con `caso_dc_1_gotham`, marcar «las víctimas quedaron riendo» y «los testigos vieron una cara pintada de blanco» → 10 reglas se disparan y descartan al Pingüino, al Espantapájaros, a Hiedra Venenosa y al Acertijo.
4. **Hacia atrás:** con el hecho «las víctimas quedaron riendo», meta 'h2: el culpable no es el Pingüino' → 'Se demuestra' con su árbol de submetas; meta 'h1: el culpable es el Guasón' → 'No se demuestra'.
5. **Voz:** dictar «cuando hay enredaderas en la escena el culpable controla las plantas» (regla) y «¿el culpable no es el Pingüino?» (pregunta); el programa dice en voz lo que entendió y la respuesta.
6. **Modo caso:** leer el informe en dificultad «medio» y contestar las preguntas → ¡CASO RESUELTO! (el Guasón).
7. **Akinator:** pensar en un personaje de DC, pulsar «empezar» y contestar hasta que diga «Respuesta: …».

## Video demostrativo
**Video (3:38, con subtítulos):** [ver en Google Drive](https://drive.google.com/file/d/1qHnBLXwC2a2pJfhGugY4UqYqNTnK4_AJ/view) — instalación, encadenamiento hacia adelante, hacia atrás y voz.

## Insignia de Anthropic Academy
Curso **«Introduction to Model Context Protocol»** (Claude Academy, Anthropic), completado el 8 de diciembre de 2026.

[![Insignia: Introduction to Model Context Protocol](insignia/insignia-mcp-anthropic.png)](insignia/insignia-mcp-anthropic.pdf)

- **Insignia (PDF):** [insignia/insignia-mcp-anthropic.pdf](insignia/insignia-mcp-anthropic.pdf)
- **Verificación:** https://academy.claude.com/verify/8853513f35107f8f4315047977722fe6
- **Publicación en LinkedIn:** https://www.linkedin.com/posts/francisco-gomez-mecatronica_recientemente-complet%C3%A9-el-curso-introduction-share-7536184444089552896-Yd7a/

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
