# Para correr el programa: py -3.12 -m streamlit run app.py
# Interfaz de voz (VUI)
#   oír:   Whisper (faster-whisper, local) y si no está instalado, Google (necesita internet)
#   hablar: F5-TTS / E2-TTS (local, necesita voz de referencia) y si no, edge-tts (voz neural de
#           Microsoft, necesita internet) y si no, pyttsx3 (voz local, sin internet)
import asyncio
import io
import json
import os
import tempfile

CARPETA = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(CARPETA, 'voz_config.json')

# valores por defecto; se pueden cambiar en voz_config.json
AJUSTES = {
    'whisper_modelo': 'small',          # tiny, base, small, medium, large-v3
    'whisper_modelo_corto': 'base',     # para respuestas de menos de 4 s (sí / no / no sé): más rápido
    'whisper_dispositivo': 'auto',      # auto, cpu, cuda
    'voz_edge': 'es-MX-JorgeNeural@villano',
    'velocidad': '-10%',
    'efecto_villano': 'titan',
    'f5_usar': False,                   # True para usar F5-TTS / E2-TTS
    'f5_modelo': {},                    # parámetros para F5TTS(...), por ejemplo {"model": "E2TTS_Base"}
    'f5_audio_referencia': '',          # .wav de 5 a 15 segundos con la voz que se va a imitar
    'f5_texto_referencia': '',          # lo que se dice en ese .wav
}
if os.path.exists(CONFIG):
    try:
        with open(CONFIG, encoding='utf-8') as f:
            AJUSTES.update(json.load(f))
    except (OSError, ValueError):
        pass

# voces neuronales de edge-tts que suenan naturales en español
VOCES = {
    'Villano · grave y misterioso': 'es-MX-JorgeNeural@villano',
}
ESTILOS = {'villano': {'pitch': '+0Hz', 'velocidad': '-8%', 'efectos': 'titan'}}
EFECTOS = {
    'titan': [('PitchShift', (-5,)), ('LowShelfFilter', (180, 7)),
              ('HighShelfFilter', (4500, -6)), ('Distortion', (6,)), ('Compressor', (-20, 4)),
              ('Reverb', (0.35,), {'wet_level': 0.15, 'dry_level': 0.85})],
    'grabadora': [('PitchShift', (-7,)), ('HighpassFilter', (280,)),
                  ('LowpassFilter', (3200,)), ('Distortion', (14,)),
                  ('Bitcrush', (), {'bit_depth': 10}), ('Compressor', (-24, 5)),
                  ('Gain', (3,)), ('Reverb', (0.2,), {'wet_level': 0.1, 'dry_level': 0.9})],
}
if AJUSTES.get('efecto_villano') not in EFECTOS:
    AJUSTES['efecto_villano'] = 'titan'
if AJUSTES.get('voz_edge') not in VOCES.values():
    AJUSTES['voz_edge'] = VOCES['Villano · grave y misterioso']

_whisper = {}   # modelos de Whisper ya cargados, por nombre
_f5 = None
_frases_ultimo = []

PAUSAS = {'grabadora': {'normal': 0.75, 'larga': 1.5},
          'titan': {'normal': 0.3, 'larga': 0.6}}


def _insertar_pausas(muestras, sr, frases, preset):
    """Inserta silencios entre frases edge-tts, conservando el formato canales x muestras."""
    if not frases:
        return muestras
    import numpy as np

    duraciones = PAUSAS.get(preset)
    if not duraciones:
        return muestras
    resultado = muestras
    desplazamiento = 0
    largas = ('Hola', 'Escucha', 'Y por eso', 'Eso es imposible', 'Las reglas',
              'Eliminé', 'Comprobé')
    for i, (_, fin, texto) in enumerate(frases[:-1]):
        siguiente_inicio = frases[i + 1][0]
        # Los tiempos ya están en segundos; el corte queda en medio del
        # silencio original entre ambas frases.
        medio = (fin + siguiente_inicio) / 2
        corte = int(round(medio * sr)) + desplazamiento
        corte = max(0, min(corte, resultado.shape[-1]))
        larga = texto.rstrip().endswith(':') or texto.startswith(largas)
        cantidad = int(round(duraciones['larga' if larga else 'normal'] * sr))
        silencio = np.zeros((*resultado.shape[:-1], cantidad), dtype=resultado.dtype)
        resultado = np.concatenate((resultado[..., :corte], silencio,
                                    resultado[..., corte:]), axis=-1)
        desplazamiento += cantidad
    return resultado


def guardar_ajustes(**cambios):
    # guarda en voz_config.json para que se quede aunque se cierre el programa
    AJUSTES.update(cambios)
    try:
        with open(CONFIG, 'w', encoding='utf-8') as f:
            json.dump(AJUSTES, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def _archivo_temporal(datos, ext):
    f = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
    f.write(datos)
    f.close()
    return f.name


def _aplicar_efectos(mp3_bytes, preset, frases=None):
    from pedalboard import (Pedalboard, PitchShift, LowShelfFilter, HighShelfFilter,
                            HighpassFilter, LowpassFilter, Bitcrush, Compressor, Gain,
                            Distortion, Reverb, Chorus)
    from pedalboard.io import AudioFile

    clases = {'PitchShift': PitchShift, 'LowShelfFilter': LowShelfFilter,
              'HighShelfFilter': HighShelfFilter, 'HighpassFilter': HighpassFilter,
              'LowpassFilter': LowpassFilter, 'Bitcrush': Bitcrush, 'Compressor': Compressor,
              'Gain': Gain, 'Distortion': Distortion, 'Reverb': Reverb, 'Chorus': Chorus}
    entrada = salida = None
    try:
        entrada = _archivo_temporal(mp3_bytes, '.mp3')
        salida = tempfile.NamedTemporaryFile(delete=False, suffix='.wav').name
        with AudioFile(entrada) as audio:
            muestras = audio.read(audio.frames)
            sr, canales = audio.samplerate, audio.num_channels
        if frases:
            muestras = _insertar_pausas(muestras, sr, frases, preset)
        cadena = Pedalboard([clases[nombre](*args, **kwargs)
                             for nombre, args, *extra in EFECTOS[preset]
                             for kwargs in [extra[0] if extra else {}]])
        procesado = cadena(muestras, sr)
        with AudioFile(salida, 'w', sr, canales) as audio:
            audio.write(procesado)
        with open(salida, 'rb') as audio:
            return audio.read()
    finally:
        for ruta in (entrada, salida):
            if ruta and os.path.exists(ruta):
                os.remove(ruta)


def _wav_16k(datos):
    # WAV (bytes) -> muestras float32 mono a 16 kHz, sin PyAV (algunas versiones de PyAV
    # rompen faster-whisper: «open() got an unexpected keyword argument 'metadata_errors'»)
    import wave
    import numpy as np
    with wave.open(io.BytesIO(datos)) as w:
        canales, ancho, sr = w.getnchannels(), w.getsampwidth(), w.getframerate()
        crudo = w.readframes(w.getnframes())
    if ancho == 2:
        x = np.frombuffer(crudo, '<i2').astype(np.float32) / 32768
    elif ancho == 4:
        x = np.frombuffer(crudo, '<i4').astype(np.float32) / 2147483648
    elif ancho == 1:
        x = (np.frombuffer(crudo, np.uint8).astype(np.float32) - 128) / 128
    else:
        raise ValueError(f'WAV de {ancho * 8} bits no soportado')
    x = x.reshape(-1, canales).mean(axis=1)
    if sr != 16000 and len(x):
        n = int(round(len(x) * 16000 / sr))
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x


def transcribir(audio, contexto=None):
    # regresa (texto, con qué se transcribió, error)
    # contexto: palabras que se esperan oír (ayuda a Whisper con respuestas cortas como «sí» o «no sé»)
    errores = []
    try:
        from faster_whisper import WhisperModel, decode_audio
        ruta = _archivo_temporal(audio, '.wav')
        try:
            try:
                muestras = _wav_16k(audio)       # el micrófono del navegador entrega WAV
            except Exception:
                muestras = decode_audio(ruta, sampling_rate=16000)   # otros formatos (usa PyAV)
            corto = len(muestras) < 16000 * 4
            # respuestas cortas (sí / no / no sé) con un modelo ligero: en CPU tarda ~1 s en vez de ~5 s
            modelo = AJUSTES['whisper_modelo_corto'] if corto else AJUSTES['whisper_modelo']
            if modelo not in _whisper:
                dispositivo = AJUSTES['whisper_dispositivo']
                _whisper[modelo] = WhisperModel(modelo, device=dispositivo,
                                                compute_type='int8' if dispositivo != 'cuda' else 'float16',
                                                cpu_threads=os.cpu_count() or 4)
            segmentos, _ = _whisper[modelo].transcribe(
                muestras, language='es',
                # en audios cortos el filtro de silencios recorta palabras como «sí»: solo se usa en dictados largos
                vad_filter=not corto,
                vad_parameters=dict(min_silence_duration_ms=500, speech_pad_ms=300),
                beam_size=1 if corto else 5,                # una respuesta corta no necesita búsqueda amplia: más rápido
                condition_on_previous_text=False,
                without_timestamps=True,
                initial_prompt=contexto or 'Sí. No. No sé. Si es de día, entonces voy a trabajar.')
            texto = ' '.join(s.text.strip() for s in segmentos).strip()
        finally:
            os.remove(ruta)
        return texto, f'Whisper ({modelo})', None
    except ImportError:
        errores.append('Whisper no está instalado')
    except Exception as e:
        errores.append(f'Whisper falló: {e}')
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.AudioFile(io.BytesIO(audio)) as fuente:
            datos = r.record(fuente)
        return r.recognize_google(datos, language='es-MX'), 'Google', None
    except ImportError:
        errores.append('SpeechRecognition no está instalado')
    except Exception as e:
        errores.append(f'Google falló: {e}')
    return '', None, ' · '.join(errores)


def _hablar_f5(texto):
    global _f5
    if not AJUSTES['f5_usar'] or not AJUSTES['f5_audio_referencia']:
        return None
    from f5_tts.api import F5TTS
    if _f5 is None:
        _f5 = F5TTS(**AJUSTES['f5_modelo'])
    salida = tempfile.NamedTemporaryFile(delete=False, suffix='.wav').name
    try:
        _f5.infer(ref_file=AJUSTES['f5_audio_referencia'], ref_text=AJUSTES['f5_texto_referencia'],
                  gen_text=texto, file_wave=salida)
        with open(salida, 'rb') as f:
            return f.read()
    finally:
        os.remove(salida)


def _hablar_edge(texto):
    global _frases_ultimo
    import edge_tts
    voz, _, estilo = AJUSTES['voz_edge'].partition('@')
    config = ESTILOS.get(estilo, {})
    pitch = config.get('pitch', '+0Hz')
    rate = AJUSTES.get('velocidad') or config.get('velocidad', '+0%')
    com = edge_tts.Communicate(texto, voz, rate=rate, pitch=pitch,
                               boundary='SentenceBoundary')

    async def recolectar():
        partes, frases = [], []
        async for ch in com.stream():
            if ch['type'] == 'audio':
                partes.append(ch['data'])
            elif ch['type'] == 'SentenceBoundary':
                inicio = ch['offset'] / 10_000_000
                fin = (ch['offset'] + ch['duration']) / 10_000_000
                frases.append((inicio, fin, ch.get('text', '')))
        return b''.join(partes), frases

    audio, _frases_ultimo = asyncio.run(recolectar())
    return audio


def _hablar_pyttsx3(texto):
    import pyttsx3
    salida = tempfile.NamedTemporaryFile(delete=False, suffix='.wav').name
    try:
        motor = pyttsx3.init()
        motor.setProperty('rate', 165)
        for v in motor.getProperty('voices'):
            if 'spanish' in (v.name or '').lower() or 'es' in str(getattr(v, 'languages', '')).lower():
                motor.setProperty('voice', v.id)
                break
        motor.save_to_file(texto, salida)
        motor.runAndWait()
        with open(salida, 'rb') as f:
            return f.read()
    finally:
        os.remove(salida)


_hechos = {}


def texto_con_estilo(texto):
    _, _, estilo = AJUSTES['voz_edge'].partition('@')
    if estilo == 'villano':
        if AJUSTES.get('efecto_villano') == 'grabadora':
            reemplazos = (
                ('Así llegué al resultado.', 'Escucha con atención. Así es como llegué a la verdad.'),
                ('Descarté ', 'Eliminé '), ('Confirmé ', 'Comprobé '),
                ('Supongamos que ', 'Imagina, por un momento, que '),
                ('Supongamos ', 'Imagina '),
                ('Eso ya no se puede cumplir, es una contradicción.',
                 'Eso es imposible. Una contradicción.'),
                ('Por eso se descarta.', 'Y por eso, esa posibilidad ya no tiene salida.'),
                ('Por eso tiene que ser cierta.', 'Y por eso, es la única verdad que queda en pie.'),
            )
            for original, dramatico in reemplazos:
                texto = texto.replace(original, dramatico)
            return ('Hola. Me has traído un problema. Y yo lo he resuelto, regla por regla. '
                    + texto + ' Las reglas nunca mienten. La decisión de escucharlas, es tuya.')
        return 'Veamos. ' + texto + ' Nada escapa a la lógica.'
    return texto


def hablar(texto):
    # regresa (audio, tipo, con qué se generó, errores); audio None si nada funcionó
    # errores también trae por qué fallaron las voces anteriores (para saber por qué suena robótica)
    texto = texto_con_estilo(texto)
    _, _, estilo = AJUSTES['voz_edge'].partition('@')
    preset = AJUSTES.get('efecto_villano', 'titan') if estilo == 'villano' else None
    clave = (texto, AJUSTES['voz_edge'], AJUSTES.get('velocidad'), AJUSTES['f5_usar'], preset)
    if clave in _hechos:
        return _hechos[clave]
    errores = []
    for nombre, funcion, tipo in (('F5-TTS', _hablar_f5, 'audio/wav'),
                                  ('edge-tts', _hablar_edge, 'audio/mp3'),
                                  ('voz local (pyttsx3)', _hablar_pyttsx3, 'audio/wav')):
        try:
            audio = funcion(texto)
            if audio:
                if nombre == 'edge-tts' and preset:
                    try:
                        audio = _aplicar_efectos(audio, preset, _frases_ultimo)
                        tipo = 'audio/wav'
                    except ImportError:
                        errores.append('pedalboard no está instalado; se usa audio sin efectos')
                    except Exception as e:
                        errores.append(f'efectos de voz fallaron: {e}')
                _hechos[clave] = (audio, tipo, nombre, ' · '.join(errores) or None)
                return _hechos[clave]
        except ImportError:
            if nombre != 'F5-TTS':
                errores.append(f'{nombre} no está instalado')
        except Exception as e:
            errores.append(f'{nombre} falló: {e}')
    return None, None, None, ' · '.join(errores)
