# Para correr el programa: py -3.12 -m streamlit run app.py
import base64
import html
import re
from types import SimpleNamespace

import streamlit as st
import streamlit.components.v1 as components

import almacen
import voz
from motor import (analyze, run_tableau, model_of, frase_modelo, negar, resolver_rapido,
                   arbol_completo, arbol_en_texto, encadenar_adelante,
                   evaluar_hipotesis, consultar, consecuencias, parecidas, leer_hipotesis,
                   explicar, interpretar_pista, formula_de, dominio, y_lista, norm,
                   hipotesis_juego, es_de_produccion, preguntables, estado_juego, pregunta_adelante,
                   pregunta_atras, pregunta_texto, respuesta_si_no, encadenar_atras,
                   atras_en_texto, interpretar_dictado, base_de_reglas, reglas_juego)

st.set_page_config(page_title='Motor de Inferencia', layout='wide')

# colores de la consola
BG = '#111111'
FG = '#dddddd'
DIM = '#777777'
LINE = '#555555'
OK = '#55dd55'
BAD = '#ff5555'
MONO = "Consolas, 'Courier New', monospace"

st.markdown(f"""
<style>
html, body, [class*="css"], .stApp, .stMarkdown, p, li, div, span, label, textarea, button {{
    font-family: {MONO} !important;
}}
[data-testid="stIconMaterial"], .material-symbols-rounded {{ font-family: 'Material Symbols Rounded' !important; }}
.stApp {{ background: {BG}; }}
.block-container {{ max-width: 1100px; }}
header[data-testid="stHeader"] {{ background: {BG}; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border: 1px solid {LINE} !important; border-radius: 0 !important; }}
.titulo {{ color: #ffffff; font-size: 20px; letter-spacing: .08em; margin-bottom: 6px; }}
.caja {{ color: {DIM}; font-size: 14px; margin-bottom: 2px; }}
.linea {{ color: {FG}; font-size: 15px; line-height: 1.7; }}
.dim {{ color: {DIM}; }}
.V {{ color: {OK}; }}
.F {{ color: {BAD}; }}
.err {{ color: {BAD}; }}
textarea {{ background: {BG} !important; color: {FG} !important; border: 1px solid {LINE} !important; border-radius: 0 !important; }}
.stButton button {{ background: {BG}; color: {FG}; border: 1px solid {LINE}; border-radius: 0; }}
.stButton button:hover {{ border-color: {FG}; color: #ffffff; }}
.caso-tarjetas {{ display:flex; flex-wrap:wrap; gap:8px; margin:10px 0; }}
.caso-tarjeta {{ position:relative; padding:8px 12px; border:1px solid {LINE}; color:{FG}; background:#1b1b1b; transition:opacity .35s, filter .35s, background .35s; }}
.caso-tarjeta.descartada {{ opacity:.38; filter:grayscale(1); text-decoration:line-through; }}
.caso-tarjeta.resuelta {{ color:#111; background:{OK}; border-color:{OK}; animation:caso-luz .75s ease-out; }}
.caso-veredicto {{ display:inline-block; transform-origin:center; animation:caso-aparece .55s cubic-bezier(.2,.8,.2,1) both; }}
@keyframes caso-luz {{ 0% {{ box-shadow:0 0 0 0 #55dd5580; }} 100% {{ box-shadow:0 0 22px 8px #55dd5500; }} }}
@keyframes caso-aparece {{ from {{ opacity:0; transform:scale(.72); }} to {{ opacity:1; transform:scale(1); }} }}
[class*="st-key-caso_actions_"] button {{ min-height:3rem; font-size:18px; }}
div[data-baseweb="select"] > div {{ background: {BG}; border-radius: 0; border-color: {LINE}; }}
[data-testid="stFileUploaderDropzone"] {{ background: {BG}; border: 1px dashed {LINE}; border-radius: 0; }}
.stTextInput input {{ background: {BG}; color: {FG}; border-radius: 0; }}
/* menús desplegables y opciones elegidas (Streamlit 1.67: data-tag, stMultiSelectDropdown, role=option) */
[data-testid="stMultiSelect"] [data-tag] {{ background: #222222 !important; color: {FG} !important;
    border: 1px solid {LINE} !important; border-radius: 0 !important; }}
[data-testid="stMultiSelect"] [data-tag] *, [data-testid="stMultiSelect"] [data-tag] svg {{ color: {FG} !important; fill: {FG} !important; background: transparent !important; }}
[data-testid="stMultiSelectTagsContainer"], [data-testid="stMultiSelect"] input,
[data-testid="stSelectbox"] input {{ background: {BG} !important; color: {FG} !important; caret-color: {FG}; }}
[data-testid="stMultiSelectDropdown"], [data-testid="stSelectboxVirtualDropdown"], [role="listbox"] {{
    background: {BG} !important; color: {FG} !important; border: 1px solid {LINE} !important; border-radius: 0 !important; box-shadow: none !important; }}
[role="option"] {{ background: {BG} !important; color: {FG} !important; border: none !important; }}
[role="option"]:hover, [role="option"][data-focused], [role="option"][data-hovered],
[role="option"][aria-selected="true"] {{ background: #222222 !important; color: #ffffff !important; }}
[role="option"] * {{ color: inherit !important; }}
</style>
""", unsafe_allow_html=True)

esc = html.escape


def linea(texto, clase='linea'):
    st.markdown(f'<div class="{clase}">{texto}</div>', unsafe_allow_html=True)


def titulo_caja(texto):
    st.markdown(f'<div class="caja">{texto}</div>', unsafe_allow_html=True)


st.markdown('<div class="titulo">MOTOR DE INFERENCIA</div>', unsafe_allow_html=True)
tab_base, tab_delante, tab_detras, tab_voz, tab_juego = st.tabs(
    ['Base de conocimiento', 'Hacia adelante', 'Hacia atrás', 'Voz', 'Akinator'])

# persistencia: bases de conocimiento guardadas en la carpeta "bases"
BORR = '(borrador)'

if 'sel' not in st.session_state:
    # al abrir el programa se recupera la última base que se tenía abierta
    ultima = almacen.leer_actual()
    st.session_state.sel = ultima if ultima in almacen.listar() else BORR
    st.session_state.kb = almacen.leer_borrador() if st.session_state.sel == BORR else almacen.leer(ultima)
if 'subida' not in st.session_state:
    st.session_state.subida = 0


def al_elegir():
    # al elegir una base se carga su texto en el cuadro de reglas
    sel = st.session_state.sel
    st.session_state.kb = almacen.leer_borrador() if sel == BORR else almacen.leer(sel)
    st.session_state.pop('aviso_guardado', None)
    st.session_state.pop('forward_result', None)
    st.session_state.pop('back_result', None)


def al_guardar():
    sel = st.session_state.sel
    kb = st.session_state.kb
    guardado = almacen.leer_borrador() if sel == BORR else almacen.leer(sel)
    nombre = 'borrador' if sel == BORR else sel
    if kb.strip() == '' and guardado.strip() != '':
        st.session_state.aviso_guardado = f'el cuadro está vacío: no se guardó para no borrar «{nombre}»'
        return
    if sel == BORR:
        almacen.guardar_borrador(kb)
    else:
        almacen.guardar(sel, kb)
    st.session_state.pop('aviso_guardado', None)
    st.toast(f'guardado en «{nombre}»')


def al_guardar_como():
    nombre = st.session_state.get('nuevo_nombre', '').strip()
    if nombre:
        st.session_state.sel = almacen.guardar(nombre, st.session_state.kb)
        st.session_state.nuevo_nombre = ''


def al_borrar():
    if st.session_state.sel != BORR:
        almacen.borrar(st.session_state.sel)
        st.session_state.sel = BORR
        st.session_state.kb = almacen.leer_borrador()


# límites para dibujar el árbol; arriba de esto se usa el método rápido sin dibujo
MAX_REGLAS_ARBOL = 40
MAX_NODOS = 800
MAX_MODELOS = 10


@st.cache_data(show_spinner=False)
def analizar(texto):
    return analyze(texto)


@st.cache_data(show_spinner=False)
def resolver(texto):
    a, r, letras = analyze(texto)
    v = [x for x in r if x.f]
    return resolver_rapido(v, len(a), max_modelos=MAX_MODELOS) if v else None


@st.cache_data(show_spinner=False)
def pasos_arbol(texto):
    # número de pasos del árbol completo, o None si es demasiado grande para dibujarlo
    a, r, letras = analyze(texto)
    v = [x for x in r if x.f]
    if not v or len(v) > MAX_REGLAS_ARBOL:
        return None
    t = run_tableau(v, letras, max_nodos=MAX_NODOS)
    return None if t['excedido'] else t['step']


@st.cache_data(show_spinner=False)
def construir_completo(texto, cap):
    a, r, letras = analyze(texto)
    v = [x for x in r if x.f]
    arbol = arbol_completo(v, letras, max_nodos=cap)
    return arbol, arbol_en_texto(arbol['nodos'])


def resumen(texto):
    # lo necesario para la tabla de resumen de una base
    a, r, letras = analizar(texto)
    v = [x for x in r if x.f]
    if not v:
        return len(r), len(a), 'sin reglas válidas', 0, True
    res = resolver(texto)
    if res['modelos']:
        return len(v), len(a), 'SATISFACIBLE', len(res['modelos']), res['completo']
    return len(v), len(a), 'INSATISFACIBLE', 0, True


with tab_base:
    nombres = almacen.listar()
    if st.session_state.sel not in nombres:
        st.session_state.sel = BORR
    st.selectbox('base actual', [BORR] + nombres, key='sel', on_change=al_elegir)
    almacen.guardar_actual(st.session_state.sel)
    texto = st.session_state.kb

    with st.sidebar:
        st.subheader('bases de conocimiento')
        archivos = st.file_uploader('cargar archivos .txt con reglas', type=['txt'], accept_multiple_files=True,
                                    key=f'subida{st.session_state.subida}')
        if archivos:
            ultimo = None
            for arch in archivos:
                ultimo = almacen.guardar(arch.name, almacen.decodificar(arch.getvalue()))
            st.session_state.sel = ultimo
            st.session_state.kb = almacen.leer(ultimo)
            st.session_state.subida += 1
            st.rerun()
        if nombres:
            def celda(t, n):
                return esc(t[:n - 2]) + '&nbsp;' * (n - len(t[:n - 2]))
            filas = [celda('nombre', 24) + celda('reglas', 8) + celda('átomos', 8) + 'resultado', '─' * 62]
            for n in nombres:
                nr, na, res, nm, completo = resumen(almacen.leer(n))
                color = 'V' if res == 'SATISFACIBLE' else ('F' if res == 'INSATISFACIBLE' else 'dim')
                extra = f' ({nm}{"" if completo else "+"} modelo{"s" if nm != 1 else ""})' if nm else ''
                filas.append(celda(n, 24) + celda(str(nr), 8) + celda(str(na), 8) + f'<span class="{color}">{res}</span>{extra}')
            linea('<br>'.join(filas))
            linea(f'{len(nombres)} base(s) guardada(s) en la carpeta «bases»', 'linea dim')
        else:
            linea('todavía no hay bases guardadas', 'linea dim')

    # personajes o conceptos: cada uno se guarda como una regla con sus características
    @st.cache_data(show_spinner=False)
    def caracteristicas(texto):
        if not texto.strip():
            return []
        a, r, letras = analyze(texto)
        hips, origen = hipotesis_juego(texto, a, r)
        return [a[i].meaning for i in preguntables(r, len(a), hips, True)]


    def _insertar_regla(kb, regla):
        # las reglas nuevas van antes de los descubrimientos
        if ENCABEZADO_D in kb:
            antes, despues = kb.split(ENCABEZADO_D, 1)
            return antes.rstrip('\n') + '\n' + regla + '\n\n' + ENCABEZADO_D + despues
        return kb.rstrip('\n') + ('\n' if kb.strip() else '') + regla + '\n'


    def al_guardar_personaje():
        s = st.session_state
        nombre = s.get('per_nombre', '').strip().rstrip('.')
        si = list(s.get('per_si', [])) + [x.strip() for x in s.get('per_si_nuevas', '').split(',') if x.strip()]
        no = list(s.get('per_no', [])) + [x.strip() for x in s.get('per_no_nuevas', '').split(',') if x.strip()]
        if not nombre or not (si or no):
            s.per_aviso = 'falta el nombre o al menos una característica'
            return
        a = analyze(s.kb)[0] if s.kb.strip() else []
        por_texto = {x.meaning: x for x in a}
        negadas = [negar(por_texto[x]) if x in por_texto else 'no ' + x for x in no]
        conclusion = nombre if re.match(r'^(es|son|era|fue)\b', norm(nombre)) else 'es ' + nombre
        regla = 'Si ' + ' y '.join(si + negadas) + ' entonces ' + conclusion
        s.kb = _insertar_regla(s.kb, regla)
        s.per_aviso = f'guardado: {regla}'
        s.per_nombre, s.per_si, s.per_no, s.per_si_nuevas, s.per_no_nuevas = '', [], [], '', ''


    ENCABEZADO_D = '# Descubrimientos'

    atoms, rules, L = analizar(texto)
    valid = [r for r in rules if r.f]

    if not rules:
        st.stop()

    CAJA_SCROLL = 'max-height:420px;overflow:auto;padding-bottom:10px;box-sizing:border-box'

    if not valid:
        st.stop()


    # descubrimientos e hipótesis: se agregan hechos nuevos y se reevalúan las hipótesis


    def descubrimientos(texto):
        # renglones escritos debajo de «# Descubrimientos»
        if ENCABEZADO_D not in texto:
            return []
        resto = texto.split(ENCABEZADO_D, 1)[1].splitlines()[1:]
        return [x.strip() for x in resto if x.strip() and not x.strip().startswith('#')]


    def al_agregar_descubrimiento():
        frase = st.session_state.get('nuevo_desc', '').strip()
        if not frase:
            return
        kb = st.session_state.kb.rstrip('\n')
        if ENCABEZADO_D not in kb:
            kb += '\n\n' + ENCABEZADO_D
        st.session_state.kb = kb + '\n' + frase + '\n'
        st.session_state.nuevo_desc = ''


    def al_agregar_pista():
        frase = st.session_state.get('sel_pista_descubrimiento', '').strip()
        if not frase:
            return
        frase = frase[0].upper() + frase[1:]
        kb = st.session_state.kb.rstrip('\n')
        if ENCABEZADO_D not in kb:
            kb += '\n\n' + ENCABEZADO_D
        st.session_state.kb = kb + '\n' + frase + '\n'
        st.session_state.sel_pista_descubrimiento = ''


    def opciones_pistas(texto):
        atoms, rules, letras = analyze(texto)
        hip_textos = leer_hipotesis(texto)
        hip_claves = {norm(frase).casefold() for _, frase in hip_textos}
        hips = [{'f': formula_de(atoms, frase)[0]} for _, frase in hip_textos]
        observables = set(preguntables(rules, len(atoms), hips, True, solo_observables=True))
        agregados = descubrimientos(texto)
        tomadas = {norm(x).casefold() for x in agregados}
        candidatos = []
        for i, atom in enumerate(atoms):
            if norm(atom.meaning).casefold() in hip_claves:
                continue
            for frase in (atom.meaning, negar(atom)):
                clave = norm(frase).casefold()
                opuesta = norm(negar(atom) if frase == atom.meaning else atom.meaning).casefold()
                if clave not in tomadas and opuesta not in tomadas:
                    candidatos.append((i not in observables, frase))
        candidatos.sort(key=lambda x: x[0])
        return [frase for _, frase in candidatos]


    def al_quitar_descubrimiento():
        lineas = st.session_state.kb.rstrip('\n').split('\n')
        if ENCABEZADO_D not in st.session_state.kb:
            return
        pos = max(i for i, x in enumerate(lineas) if x.strip() == ENCABEZADO_D)
        for i in range(len(lineas) - 1, pos, -1):
            if lineas[i].strip() and not lineas[i].strip().startswith('#'):
                del lineas[i]
                break
        if not any(x.strip() for x in lineas[pos + 1:]):
            del lineas[pos:]
        st.session_state.kb = '\n'.join(lineas).rstrip('\n') + '\n'


    def datos_caso(texto):
        solucion = re.search(r'^\s*#\s*Soluci[oó]n:\s*(h\d+)\s*$', texto, re.I | re.M)
        escena = re.findall(r'^\s*#\s*Escena:\s*(.*?)\s*$', texto, re.I | re.M)
        informes = {}  # dificultad ('' si no tiene) -> párrafos
        for dif, parrafo in re.findall(r'^\s*#\s*Informe\s*([^:\n]*?)\s*:\s*(.*?)\s*$', texto, re.I | re.M):
            informes.setdefault(dif.lower(), []).append(parrafo)
        return (solucion.group(1).lower(), escena, informes) if solucion and escena else (None, [], {})


    def agregar_hecho_caso(frase):
        frase = frase[0].upper() + frase[1:]
        kb = st.session_state.kb.rstrip('\n')
        if ENCABEZADO_D not in kb:
            kb += '\n\n' + ENCABEZADO_D
        st.session_state.kb = kb + '\n' + frase + '\n'


    def responder_caso(indice, respuesta, afirmativa, negativa):
        clave = f'caso_respuestas_{st.session_state.sel}'
        respuestas = list(st.session_state.get(clave, []))
        respuestas.append({'indice': indice, 'respuesta': respuesta})
        st.session_state[clave] = respuestas
        if respuesta != 'No sé':
            agregar_hecho_caso(afirmativa if respuesta == 'Sí' else negativa)


    def deshacer_caso():
        clave = f'caso_respuestas_{st.session_state.sel}'
        respuestas = list(st.session_state.get(clave, []))
        if respuestas:
            respuestas.pop()
            st.session_state[clave] = respuestas
            al_quitar_descubrimiento()


    def jugar_de_nuevo():
        s = st.session_state
        kb = s.kb
        if ENCABEZADO_D in kb:
            s.kb = kb.split(ENCABEZADO_D, 1)[0].rstrip() + '\n\n' + ENCABEZADO_D + '\n'
        s.pop(f'caso_respuestas_{s.sel}', None)
        s.pop(f'caso_balloons_{s.sel}', None)


    @st.cache_data(show_spinner=False)
    def hipotesis(texto):
        a, r, letras = analyze(texto)
        return evaluar_hipotesis(texto, a, r, letras)


    @st.cache_data(show_spinner=False)
    def revisar_descubrimientos(texto):
        # avisa si un descubrimiento usa una frase que no aparece en ninguna regla
        base = texto.split(ENCABEZADO_D, 1)[0]
        a, r, letras = analyze(base)
        avisos = []
        for d in descubrimientos(texto):
            c = consultar(a, r, letras, d)
            for nueva in c.get('nuevas', []):
                sug = parecidas(nueva, a)
                avisos.append(f'⚠ «{esc(nueva)}» no aparece en ninguna regla' +
                              (f' · ¿quisiste decir «{esc(sug[0])}»?' if sug else ' · revisa que esté escrita igual que en las reglas'))
        return avisos


    @st.cache_data(show_spinner=False)
    def consulta(texto, frase):
        a, r, letras = analyze(texto)
        c = consultar(a, r, letras, frase)
        c.pop('f', None)
        if c.get('nuevas'):
            c['sugerencias'] = {n: parecidas(n, a) for n in c['nuevas']}
        return c


    @st.cache_data(show_spinner=False)
    def certezas(texto):
        a, r, letras = analyze(texto)
        return consecuencias(r, len(a))


    def al_agregar_hipotesis():
        frase = st.session_state.get('nueva_hip', '').strip()
        if not frase:
            return
        n = len(leer_hipotesis(st.session_state.kb)) + 1
        st.session_state.kb = st.session_state.kb.rstrip('\n') + f'\n# h{n}: {frase}\n'
        st.session_state.nueva_hip = ''


    HIPS = hipotesis(texto)
    ESTADO_COLOR = {'CONFIRMADA': OK, 'POSIBLE': FG, 'DESCARTADA': BAD, 'BASE INCONSISTENTE': DIM}


    def chip(estado):
        c = ESTADO_COLOR.get(estado, DIM)
        return f'<span style="border:1px solid {c};color:{c};padding:0 6px;white-space:nowrap">{estado}</span>'


    def tabla(filas, encabezado):
        # tabla sencilla con líneas, en el estilo de la consola
        th = ''.join(f'<th style="text-align:left;color:{DIM};font-weight:400;padding:4px 10px;'
                     f'border-bottom:1px solid {LINE}">{h}</th>' for h in encabezado)
        tr = ''.join('<tr>' + ''.join(f'<td style="padding:5px 10px;border-bottom:1px solid #222;vertical-align:top">{c}</td>'
                                      for c in f) + '</tr>' for f in filas)
        return f'<table style="width:100%;border-collapse:collapse;font-size:15px"><tr>{th}</tr>{tr}</table>'


    # voz (VUI): se dicen las pistas y el programa contesta hablando
    def _procesar_pista(texto_pista):
        # interpreta la pista y, si se pidió, la agrega a la base
        a, r, letras = analyze(st.session_state.kb)
        res = interpretar_pista(texto_pista, a)
        st.session_state.voz_oido = texto_pista
        st.session_state.voz_frases = res
        if st.session_state.get('voz_auto') and res and all(x['frase'] for x in res):
            _agregar_frases([x['frase'] for x in res])


    def _agregar_frases(frases):
        kb = st.session_state.kb.rstrip('\n')
        if ENCABEZADO_D not in kb:
            kb += '\n\n' + ENCABEZADO_D
        st.session_state.kb = kb + '\n' + '\n'.join(frases) + '\n'
        st.session_state.voz_frases = []
        st.session_state.decir = True
        st.session_state.confirmar = 'Entendí: ' + y_lista(frases) + '.'


    def al_grabar_voz():
        audio = st.session_state.get('voice_mic')
        if audio is None:
            return
        texto_oido, motor_oido, error = voz.transcribir(audio.getvalue())
        st.session_state.voice_asr = motor_oido
        st.session_state.voice_error = error
        if texto_oido:
            st.session_state.voice_text = texto_oido
            _guardar_voz()  # lo dictado se procesa y se contesta en voz sin pulsar otro botón


    def al_cambiar_meta():
        st.session_state.pop('back_result', None)


    def al_grabar():
        audio = st.session_state.get('mic')
        if audio is None:
            return
        texto_oido, motor_oido, error = voz.transcribir(audio.getvalue())
        st.session_state.voz_motor = motor_oido
        st.session_state.voz_error = error
        if texto_oido:
            _procesar_pista(texto_oido)


    def al_interpretar_texto():
        t = st.session_state.get('pista_txt', '').strip()
        if t:
            st.session_state.voz_error = None
            st.session_state.voz_motor = 'texto'
            _procesar_pista(t)
            st.session_state.pista_txt = ''


    def al_agregar_entendido():
        frases = [x['frase'] for x in st.session_state.get('voz_frases', []) if x['frase']]
        if frases:
            _agregar_frases(frases)


    def al_cambiar_voz():
        velocidad = f'{st.session_state.voz_vel:+d}%'
        voz.guardar_ajustes(velocidad=velocidad)


    EFECTOS_VILLANO = {'titán · profundo con eco': 'titan',
                       'grabadora · terror distorsionado': 'grabadora'}


    def al_cambiar_efecto_villano():
        voz.guardar_ajustes(efecto_villano=EFECTOS_VILLANO[
            st.session_state.voz_efecto_villano_label])


    with st.sidebar:
        st.subheader('Configuración de voz')
        vel_actual = int(re.sub(r'[^\d-]', '', voz.AJUSTES.get('velocidad', '0')) or 0)
        st.slider('velocidad (%)', -30, 30, vel_actual, 5, key='voz_vel', on_change=al_cambiar_voz)
        actual_preset = voz.AJUSTES.get('efecto_villano', 'titan')
        etiquetas = list(EFECTOS_VILLANO)
        st.selectbox('efecto de voz', etiquetas, index=list(EFECTOS_VILLANO.values()).index(actual_preset) if actual_preset in EFECTOS_VILLANO.values() else 0, key='voz_efecto_villano_label', on_change=al_cambiar_efecto_villano)


    def presentador_animado(audio_bytes, tipo):
        """Muestra al Juez y sincroniza su mandíbula con el audio generado."""
        audio_uri = f'data:{tipo};base64,{base64.b64encode(audio_bytes).decode("ascii")}'
        html_presentador = f'''<!doctype html><html><head><meta charset="utf-8"><style>
    *{{box-sizing:border-box}}body{{margin:0;background:transparent;color:#88ff99;font:12px Consolas,'Courier New',monospace}}
    .wrap{{width:480px;max-width:100%;margin:auto;text-align:center}}.tv{{position:relative;width:100%;height:360px;padding:15px;border-radius:23px;background:linear-gradient(135deg,#444 0%,#252729 23%,#17191a 75%,#3c3e3f);box-shadow:inset 0 0 0 2px #555,0 8px 22px #0009}}
    .screen{{height:100%;position:relative;overflow:hidden;border-radius:26px;background:radial-gradient(ellipse,#1b351f,#080606 75%);box-shadow:inset 0 0 38px 12px #000,inset 0 0 10px 2px #2ae25a55;animation:flicker 5s infinite;isolation:isolate}}
    .screen:before{{content:'';position:absolute;inset:0;z-index:2;pointer-events:none;background:repeating-linear-gradient(0deg,#0000 0px,#0000 3px,#0005 4px),radial-gradient(ellipse,transparent 48%,#000b 100%);opacity:.65}}
    .screen:after{{content:'';position:absolute;inset:0;z-index:3;pointer-events:none;background:radial-gradient(ellipse,transparent 42%,#000d 100%);box-shadow:inset 0 0 25px 8px #000;}}
    .greenwash{{position:absolute;inset:0;z-index:1;pointer-events:none;background:rgba(0,150,50,.18);mix-blend-mode:multiply}}.picture{{position:absolute;inset:0;width:100%;height:100%;z-index:0;filter:saturate(.75) sepia(.42) hue-rotate(60deg) contrast(1.15);transform-origin:center}}
    #portrait{{filter:saturate(.75) sepia(.42) hue-rotate(60deg) contrast(1.15) }}
    #noise{{position:absolute;inset:0;width:100%;height:100%;z-index:2;opacity:.08;mix-blend-mode:screen;pointer-events:none}}
    .track{{position:absolute;left:0;width:100%;height:34px;top:100%;z-index:1;pointer-events:none;background:linear-gradient(180deg,#33ff5533,#bbffcc99 45%,#44ff6622 55%,transparent);box-shadow:0 0 15px #f22;overflow:hidden}}
    .track svg,.tear svg{{position:absolute;inset:0;width:100%;height:100%;filter:saturate(.75) sepia(.42) hue-rotate(60deg) contrast(1.15) drop-shadow(2px 0 #f22) drop-shadow(-2px 0 #0ff)}}
    .tear{{position:absolute;inset:0;z-index:1;pointer-events:none;overflow:hidden}}.osd{{position:absolute;z-index:4;color:#efffee;text-shadow:0 0 5px #bff,0 0 9px #fff;font: bold 12px Consolas,'Courier New',monospace;pointer-events:none;letter-spacing:.08em}}
    #playOsd{{top:9px;left:12px}}#channel{{top:9px;right:12px}}#counter{{right:12px;bottom:9px}}#speed{{left:12px;bottom:9px}}
    .screen.starting .picture,.screen.starting #noise{{animation:powerOn .6s ease-out both}}.screen.ending .picture{{animation:powerOff .62s ease-in forwards}}.screen.ending #noise{{opacity:.08!important}}
    .screen.cut-static #noise{{opacity:1!important}}.screen.cut-black{{background:#000}}.screen.cut-black .picture,.screen.cut-black .track,.screen.cut-black .tear,.screen.cut-black .osd{{visibility:hidden}}
    .screen.roll .picture,.screen.roll .track,.screen.roll .tear{{animation:roll .25s ease-in-out}}
    .overlay{{position:absolute;z-index:4;inset:0;display:none;align-items:center;justify-content:center;background:#0008}}.overlay button,.controls button{{font:inherit;color:#88ff99;background:#0b160d;border:1px solid #308f45;padding:8px 12px;cursor:pointer;letter-spacing:.04em}}.bodycloth{{transform-origin:240px 300px;animation:breathe 5s ease-in-out infinite}}#head{{transform-origin:240px 190px}}#jaw{{transform-origin:240px 240px}}.lid{{fill:#10100f;opacity:0;transform:translateY(-28px);transform-box:fill-box;transition:transform 75ms steps(4,end),opacity 75ms}}.blinking .lid{{opacity:1;transform:translateY(0)}}@keyframes breathe{{0%,100%{{transform:scaleY(1)}}50%{{transform:scaleY(1.015)}}}}.controls{{height:36px;display:flex;align-items:center;justify-content:center;gap:8px;color:#777}}
    @keyframes flicker{{0%,96%,100%{{opacity:1}}97%{{opacity:.94}}98%{{opacity:1}}}}@keyframes static{{0%{{transform:translate(0,0)}}25%{{transform:translate(3%,-2%)}}50%{{transform:translate(-2%,2%)}}75%{{transform:translate(2%,1%)}}100%{{transform:translate(-1%,-2%)}}}}
    @keyframes powerOn{{0%{{transform:scaleY(.006)}}55%{{transform:scaleY(.012);filter:brightness(4)}}100%{{transform:scaleY(1)}}}}@keyframes powerOff{{0%{{transform:scaleY(1)}}65%{{transform:scaleY(.008);filter:brightness(4)}}100%{{transform:scale(.01,.008);filter:brightness(0)}}}}@keyframes roll{{0%{{transform:translateY(0)}}35%{{transform:translateY(-28%)}}100%{{transform:translateY(0)}}}}
    </style></head><body><div class="wrap"><div class="tv"><div class="screen" id="screen"><svg viewBox="0 0 480 330" role="img" aria-label="El Juez, una máscara de porcelana agrietada">
    <defs><radialGradient id="hood"><stop stop-color="#353a37"/><stop offset=".72" stop-color="#111513"/><stop offset="1" stop-color="#020403"/></radialGradient><linearGradient id="mask" x2=".8" y2="1"><stop stop-color="#fff"/><stop offset=".55" stop-color="#d9ddda"/><stop offset="1" stop-color="#929894"/></linearGradient><filter id="glow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
    <g id="head"><g class="bodycloth"><path fill="#080707" d="M75 330Q88 293 135 278L163 266Q192 288 240 290Q288 288 317 266L345 278Q392 293 405 330Z"/><path fill="none" stroke="#1f2920" stroke-width="3" d="M143 286l-20 44m69-33-5 33m106-33 5 33m-1-47 20 47"/></g><path fill="url(#hood)" d="M94 330Q80 244 113 142Q132 65 240 39Q347 62 367 145Q401 244 383 330Z"/><path fill="#090c0b" d="M121 179Q137 78 240 62Q342 80 359 179L329 196Q311 109 240 101Q169 110 151 197Z"/>
    <path fill="url(#mask)" stroke="#777e79" stroke-width="2" d="M151 133Q164 99 240 94Q317 99 329 133L318 229Q308 263 240 277Q172 263 162 229Z"/>
    <!-- fine porcelain fractures --> <g fill="none" stroke="#737a75" stroke-width="1.4" opacity=".8"><path d="M190 113l-5 21 9 9-14 18 7 13-12 14"/><path d="M285 106l-8 19 10 12-12 16 6 13-13 12"/><path d="M240 105l-4 19 10 9-8 17 9 12-12 18"/><path d="M173 224l18 7 4 17 16 5M302 223l-16 9-4 17-17 6"/></g>
    <g id="eyes"><path fill="#050807" d="M173 166Q198 137 224 166Q203 191 177 180Z"/><path fill="#050807" d="M256 166Q282 137 307 166L303 180Q277 191 256 166Z"/><circle cx="199" cy="168" r="4" fill="#3dff6a" filter="url(#glow)"/><circle cx="281" cy="168" r="4" fill="#3dff6a" filter="url(#glow)"/><path class="lid" d="M170 145Q199 127 227 148L224 166Q199 144 173 166Z"/><path class="lid" d="M253 148Q281 127 310 145L307 166Q281 144 256 166Z"/></g>
    <path fill="#5b625d" d="M235 177l-8 28 14 4-4-31Z"/><path fill="none" stroke="#606762" stroke-width="2" d="M218 224q22 8 44 0"/>
    <!-- side hinges --> <g fill="#68716b" stroke="#c0c7c1" stroke-width="2"><circle cx="163" cy="241" r="8"/><circle cx="317" cy="241" r="8"/></g><g fill="#262c28"><circle cx="163" cy="241" r="3"/><circle cx="317" cy="241" r="3"/></g>
    <g id="jaw"><path fill="url(#mask)" stroke="#737a75" stroke-width="2" d="M165 239Q201 252 240 252Q280 252 315 239L308 267Q286 299 240 304Q194 299 172 267Z"/><path fill="none" stroke="#9aa19c" stroke-width="1.3" d="M190 267q50 18 100 0M213 281l-3 10m18-9v12m19-12v12m18-13 3 10"/><path fill="none" stroke="#737a75" d="M184 251l11 9-3 10m105-19-11 9 3 10"/></g></g></svg>
    <div class="greenwash"></div><div class="overlay" id="overlay"><button id="listen">▶ escuchar al Juez</button></div><canvas id="noise" width="160" height="120"></canvas><div class="track" id="track"></div><div class="tear" id="tear"></div><div class="osd" id="playOsd">PLAY ▶</div><div class="osd" id="channel">CH 03</div><div class="osd" id="counter">00:00:00</div><div class="osd" id="speed">SP</div></div></div><div class="controls"><button id="toggle">▶ reproducir</button><span>SEÑAL DE AUDIO · CRT</span></div><audio id="audio" src="{audio_uri}" preload="auto"></audio></div>
    <script>(()=>{{const a=document.getElementById('audio'),jaw=document.getElementById('jaw'),eyes=document.getElementById('eyes'),head=document.getElementById('head'),overlay=document.getElementById('overlay'),toggle=document.getElementById('toggle'),screen=document.getElementById('screen'),canvas=document.getElementById('noise'),g=canvas.getContext('2d'),track=document.getElementById('track'),tear=document.getElementById('tear'),portrait=document.querySelector('#screen svg'),reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;let ctx,analyser,source,data,smooth=0,playing=false,lastCut=0,silenceAt=0,started=performance.now(),headStarted=0;
    portrait.id='portrait';portrait.classList.add('picture');const clone=()=>{{const s=portrait.cloneNode(true);s.removeAttribute('id');s.classList.remove('picture');return s}};track.appendChild(clone());tear.appendChild(clone());
    function setup(){{if(!ctx){{ctx=new(window.AudioContext||window.webkitAudioContext)();analyser=ctx.createAnalyser();analyser.fftSize=256;source=ctx.createMediaElementSource(a);source.connect(analyser);analyser.connect(ctx.destination);data=new Uint8Array(analyser.fftSize)}}}}
    function hiss(){{try{{if(!ctx)return;const n=Math.floor(ctx.sampleRate*.12),b=ctx.createBuffer(1,n,ctx.sampleRate),d=b.getChannelData(0);for(let i=0;i<n;i++)d[i]=Math.random()*2-1;const src=ctx.createBufferSource(),hp=ctx.createBiquadFilter(),gain=ctx.createGain();src.buffer=b;hp.type='highpass';hp.frequency.value=1800;gain.gain.value=.04;src.connect(hp);hp.connect(gain);gain.connect(ctx.destination);src.start()}}catch(e){{}}}}
    function cut(){{const now=performance.now();if(now-lastCut<1000)return;lastCut=now;screen.classList.add(Math.random()<.22?'cut-black':'cut-static');hiss();setTimeout(()=>screen.classList.remove('cut-black','cut-static'),80+Math.random()*220)}}
    async function play(){{try{{setup();await ctx.resume();await a.play();overlay.style.display='none';toggle.textContent='Ⅱ pausa';if(!screen.classList.contains('started')){{screen.classList.add('starting','started');setTimeout(()=>screen.classList.remove('starting'),620)}}}}catch(e){{overlay.style.display='flex'}}}}
    function setup(){{if(!ctx){{ctx=new(window.AudioContext||window.webkitAudioContext)();analyser=ctx.createAnalyser();analyser.fftSize=256;source=ctx.createMediaElementSource(a);source.connect(analyser);analyser.connect(ctx.destination);data=new Uint8Array(analyser.fftSize)}}}}
    async function play(){{try{{setup();await ctx.resume();await a.play();overlay.style.display='none';toggle.textContent='Ⅱ pausa'}}catch(e){{overlay.style.display='flex'}}}}
    toggle.onclick=()=>a.paused?play():a.pause();document.getElementById('listen').onclick=play;a.onplay=()=>{{playing=true;headStarted=performance.now();toggle.textContent='Ⅱ pausa'}};a.onpause=()=>{{playing=false;toggle.textContent='▶ reproducir'}};
    function frame(t){{let rms=0;if(analyser&&playing){{analyser.getByteTimeDomainData(data);let sum=0;for(const v of data){{const x=(v-128)/128;sum+=x*x}}rms=Math.sqrt(sum/data.length)}}smooth+=(Math.min(1,rms*7)-smooth)*(rms>smooth?.42:.12);jaw.style.transform=`translateY(${{smooth*24}}px) rotate(${{Math.sin(t/90)*smooth*2}}deg)`;eyes.style.filter=`drop-shadow(0 0 ${{2+smooth*22}}px #3dff6a)`;const elapsed=headStarted?t-headStarted:99999,lean=elapsed<1500?-8+(elapsed/1500)*5:-3;head.style.transform=`translateX(${{window.jerkX||0}}px) rotate(${{lean+Math.sin(t/900)*1.5+(window.jerkA||0)}}deg)`;document.querySelector(".bodycloth").style.transform=`scaleY(${{1+smooth*.015}})`;
    const im=g.createImageData(160,120);for(let i=0;i<im.data.length;i+=4){{const v=Math.random()*255;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=255}}g.putImageData(im,0,0);const band=((t-started)%7000)/7000;track.style.top=`calc(${{(1-band)*100}}% - 34px)`;track.firstChild.style.clipPath=`inset(${{(1-band)*100}}% 0 ${{band*100}}% 0)`;track.firstChild.style.transform=`translateX(${{6+Math.random()*9}}px)`;
    portrait.style.filter=`saturate(.75) sepia(.42) hue-rotate(60deg) contrast(1.15)`;if(t>started+3000)document.getElementById('playOsd').style.opacity=1;else document.getElementById('playOsd').style.opacity=Math.floor(t/250)%2?1:.35;
    document.getElementById('counter').textContent=new Date(a.currentTime*1000).toISOString().slice(11,19);if(playing&&rms<.012){{if(!silenceAt)silenceAt=t;if(t-silenceAt>600){{cut();silenceAt=t}}}}else silenceAt=0;
    if(!reduced&&t>(window.nextBlink||t+3000+Math.random()*4000)){{window.nextBlink=t+3000+Math.random()*4000;eyes.classList.add("blinking");setTimeout(()=>eyes.classList.remove("blinking"),150);if(Math.random()<.25)setTimeout(()=>{{eyes.classList.add("blinking");setTimeout(()=>eyes.classList.remove("blinking"),150)}},220)}}if(!reduced&&t>(window.nextJerk||t+2000+Math.random()*3000)){{window.nextJerk=t+2000+Math.random()*3000;const d=(Math.random()<.5?-1:1)*(2+Math.random()*3),x=(Math.random()<.5?-1:1)*(2+Math.random()*2);head.style.transition="transform 90ms steps(2,end)";head.style.transform=`translateX(${{x}}px) rotate(${{d}}deg)`;setTimeout(()=>{{head.style.transform="rotate(-3deg)"}},110)}}if(!reduced&&t>(window.nextTear||t+2000+Math.random()*4000)){{window.nextTear=t+2000+Math.random()*4000;tear.innerHTML='';for(let i=0,n=3+Math.floor(Math.random()*4);i<n;i++){{const s=clone(),top=Math.random()*90,height=2+Math.random()*9;s.style.clipPath=`inset(${{top}}% 0 ${{100-top-height}}% 0)`;s.style.transform=`translateX(${{(Math.random()<.5?-1:1)*(5+Math.random()*20)}}px)`;tear.appendChild(s)}}setTimeout(()=>tear.innerHTML='',150+Math.random()*250)}}
    if(!reduced&&t>(window.nextRoll||t+10000+Math.random()*5000)){{window.nextRoll=t+10000+Math.random()*5000;screen.classList.add('roll');setTimeout(()=>screen.classList.remove('roll'),260)}}if(t>(window.nextCut||t+4000+Math.random()*5000)){{window.nextCut=t+4000+Math.random()*5000;cut()}}requestAnimationFrame(frame)}}
    a.onended=()=>{{playing=false;screen.classList.add('ending');setTimeout(()=>{{screen.classList.remove('ending');screen.classList.add('cut-static');g.clearRect(0,0,160,120);toggle.textContent='▶ reproducir'}},650)}};requestAnimationFrame(frame);play()}})();</script></body></html>'''
        components.html(html_presentador, height=470, scrolling=False)


    def decir(frase, animado=False):
        # genera el audio y lo reproduce solo; dice con qué voz salió
        audio, tipo, motor_voz, error = voz.hablar(frase)
        if not audio:
            linea(f'no se pudo generar la voz: {esc(error)}', 'linea F')
            return
        if animado:
            presentador_animado(audio, tipo)
        else:
            st.audio(audio, format=tipo, autoplay=True)
        if motor_voz == 'voz local (pyttsx3)':
            linea(f'voz local (pyttsx3), voz sencilla porque la voz neural no funcionó: {esc(error or "")} · '
                  f'revisa el internet o actualiza con  py -3.12 -m pip install -U edge-tts', 'linea F')
        else:
            linea(f'voz: {esc(motor_voz)}', 'linea dim')


    # 1) descubrimientos: hechos nuevos que se van agregando
    with st.container(border=True):
        titulo_caja('descubrimientos (hechos nuevos)')
        solucion_caso, escenas_caso, informes_caso = datos_caso(texto)
        modo_caso = bool(solucion_caso and escenas_caso)
        if modo_caso:
            titulo_caja('informe policial')
            if len(informes_caso) > 1:
                dificultad = st.radio('dificultad', list(informes_caso), horizontal=True,
                                      key=f'caso_dif_{st.session_state.sel}')
            else:
                dificultad = next(iter(informes_caso), None)
            for informe in informes_caso.get(dificultad, []):
                linea(esc(informe))
            if not informes_caso:
                linea('sin informe policial en esta base', 'linea dim')
            respuestas_key = f'caso_respuestas_{st.session_state.sel}'
            respuestas = st.session_state.get(respuestas_key, [])
            evaluadas = HIPS
            por_nombre = {h['nombre'].lower(): h for h in evaluadas}
            confirmadas = [h for h in evaluadas if h.get('estado') == 'CONFIRMADA']
            inconsistentes = bool(evaluadas) and all(h.get('estado') == 'BASE INCONSISTENTE' for h in evaluadas)
            todas_descartadas = bool(evaluadas) and all(h.get('estado') == 'DESCARTADA' for h in evaluadas)
            mapa_atomos = {norm(atom.meaning).casefold(): atom for atom in atoms}
            mapa_atomos.update({norm(negar(atom)).casefold(): atom for atom in atoms})
            preguntas_caso = []
            for frase_escena in escenas_caso:
                atom = mapa_atomos.get(norm(frase_escena).casefold())
                if atom:
                    es_afirmativa = norm(frase_escena).casefold() == norm(atom.meaning).casefold()
                    preguntas_caso.append((atom, es_afirmativa))
            contestadas = {x['indice'] for x in respuestas}
            pendientes = [i for i in range(len(preguntas_caso)) if i not in contestadas]
            # el caso no se cierra hasta contestar al menos 10 preguntas (o todas si hay menos),
            # salvo que las respuestas ya se contradigan
            minimo_preguntas = min(10, len(preguntas_caso))
            terminado_motor = inconsistentes or todas_descartadas or (
                len(confirmadas) == 1 and len(respuestas) >= minimo_preguntas)
            veredicto_visible = terminado_motor or not pendientes
            tarjetas = []
            for h in evaluadas:
                if 'error' in h:
                    continue
                estado = h.get('estado', '')
                culpable = veredicto_visible and h.get('nombre', '').lower() == solucion_caso
                clase = 'descartada' if estado == 'DESCARTADA' else (
                    'resuelta' if culpable and len(confirmadas) == 1 and confirmadas[0].get('nombre', '').lower() == solucion_caso else '')
                etiqueta = 'DESCARTADA' if estado == 'DESCARTADA' else ('CONFIRMADA' if estado == 'CONFIRMADA' and veredicto_visible else 'POSIBLE')
                tarjetas.append(f'<div class="caso-tarjeta {clase}"><b>{esc(h["nombre"])}</b><br>{etiqueta}</div>')
            st.markdown('<div class="caso-tarjetas">' + ''.join(tarjetas) + '</div>', unsafe_allow_html=True)
            if not terminado_motor and pendientes:
                i = pendientes[0]
                atom, _ = preguntas_caso[i]
                st.progress(min(1.0, (len(respuestas) + 1) / max(1, len(preguntas_caso))),
                            text=f'pregunta {len(respuestas) + 1} de {len(preguntas_caso)}')
                if st.toggle('contrarreloj', key=f'caso_reloj_{st.session_state.sel}'):
                    components.html(f'''<div style="font:16px monospace;color:#ddd">⏱ <span id="t">30</span> s
                    <div style="height:5px;background:#333"><div id="b" style="height:5px;background:#55dd55;width:100%;transition:width 1s linear"></div></div></div>
                    <script>(()=>{{let n=30,t=document.getElementById('t'),b=document.getElementById('b');
                    const id={i};setInterval(()=>{{n=Math.max(0,n-1);t.textContent=n;b.style.width=(n/30*100)+'%'}},1000)}})()</script>''', height=42)
                linea(f'<span class="dim">el veredicto sale tras contestar al menos {minimo_preguntas} preguntas</span>')
                linea(f'<span style="font-size:24px">{esc(pregunta_texto(atom))}</span>')
                with st.container(key=f'caso_actions_{st.session_state.sel}_{i}'):
                    cols = st.columns(3)
                    for col, resp in zip(cols, ('Sí', 'No', 'No sé')):
                        col.button(resp, key=f'caso_resp_{st.session_state.sel}_{i}_{resp}', width='stretch',
                                   on_click=responder_caso, args=(i, resp, atom.meaning, negar(atom)))
                st.button('deshacer', key=f'caso_undo_{st.session_state.sel}', on_click=deshacer_caso,
                          disabled=not respuestas)
            elif terminado_motor or not pendientes:
                solucion_h = por_nombre.get(solucion_caso)
                correcta = confirmadas[0] if len(confirmadas) == 1 else None
                if inconsistentes or todas_descartadas:
                    linea('<span class="caso-veredicto F" style="font-size:24px">CASO NO RESUELTO: tus respuestas se contradicen</span>')
                elif correcta and correcta.get('nombre', '').lower() == solucion_caso:
                    linea('<span class="caso-veredicto V" style="font-size:24px">¡CASO RESUELTO!</span>')
                    clave_balloons = f'caso_balloons_{st.session_state.sel}'
                    if not st.session_state.get(clave_balloons):
                        st.balloons()
                        st.session_state[clave_balloons] = True
                    linea(f'<span class="dim">tus deducciones demuestran que {esc(correcta["frase"])}</span>')
                elif correcta:
                    sol = esc(solucion_h['frase']) if solucion_h else esc(solucion_caso)
                    linea('<span class="caso-veredicto F" style="font-size:24px">CASO NO RESUELTO</span>')
                    linea(f'<span class="dim">tus respuestas apuntan a {esc(correcta["frase"])}, pero según el informe la respuesta correcta era {sol}</span>')
                else:
                    posibles = [h['frase'] for h in evaluadas if h.get('estado') == 'POSIBLE']
                    linea('<span class="caso-veredicto F" style="font-size:24px">CASO NO RESUELTO</span>')
                    linea('<span class="dim">con tus respuestas no se puede deducir al responsable; siguen posibles: ' +
                          esc(y_lista(posibles) if posibles else 'ninguno') + '</span>')
                por_indice = {r['indice']: r['respuesta'] for r in respuestas}
                filas_respuestas = []
                for i, (atom, escena_afirmativa) in enumerate(preguntas_caso):
                    elegida = por_indice.get(i, '—')
                    correcta_resp = 'Sí' if escena_afirmativa else 'No'
                    marca = '✔' if elegida == correcta_resp else ('—' if elegida in ('—', 'No sé') else '✘')
                    filas_respuestas.append([esc(pregunta_texto(atom)), esc(elegida), f'{correcta_resp} {marca}'])
                linea(tabla(filas_respuestas, ['pregunta', 'tu respuesta', 'según el informe']))
                st.button('jugar de nuevo', key=f'caso_reset_{st.session_state.sel}', width='stretch', on_click=jugar_de_nuevo)
            else:
                st.button('deshacer', key=f'caso_undo_{st.session_state.sel}', on_click=deshacer_caso,
                          disabled=not respuestas)
        else:
            pistas = opciones_pistas(texto)
            st.selectbox('escoge una pista', [''] + pistas, key='sel_pista_descubrimiento',
                         format_func=lambda x: x if x else '(elige una pista)')
            st.button('agregar pista', width='stretch', on_click=al_agregar_pista,
                      disabled=not st.session_state.get('sel_pista_descubrimiento'))
        d1, d2, d3 = st.columns([3, 1.2, 1.2])
        d1.text_input('descubrimiento', key='nuevo_desc', label_visibility='collapsed',
                      placeholder='escribe el hecho nuevo con las mismas palabras que en las reglas')
        d2.button('agregar', width='stretch', on_click=al_agregar_descubrimiento)
        desc = descubrimientos(texto)
        d3.button('quitar último', width='stretch', on_click=al_quitar_descubrimiento, disabled=not desc)
        if desc:
            linea(tabla([[f'D{i + 1}', esc(x)] for i, x in enumerate(desc)], ['', 'hecho agregado']))
            for aviso in revisar_descubrimientos(texto):
                linea(aviso, 'linea F')
        else:
            linea('sin descubrimientos · cada uno se agrega como hecho al final de la base y todo se recalcula', 'linea dim')

    @st.cache_data(show_spinner=False)
    def explicaciones(texto):
        a, r, letras = analyze(texto)
        out = {}
        for h in evaluar_hipotesis(texto, a, r, letras):
            if 'error' in h or h['estado'] not in ('DESCARTADA', 'CONFIRMADA'):
                continue
            f, nuevas = formula_de(a, h['frase'])
            if nuevas:
                continue
            if h['estado'] == 'CONFIRMADA':
                f = ('not', f)
            e = explicar(a, r, letras, f, h['nombre'] if h['estado'] == 'DESCARTADA' else f'lo contrario de {h["nombre"]}')
            if e:
                out[h['nombre']] = e
        return out


    def respuesta_en_voz(validas):
        # lo que el programa dice en voz alta
        siguen = [h for h in validas if h['estado'] in ('CONFIRMADA', 'POSIBLE')]
        fuera = [h for h in validas if h['estado'] == 'DESCARTADA']
        if validas and all(h['estado'] == 'BASE INCONSISTENTE' for h in validas):
            return 'La base de conocimiento se volvió contradictoria. No queda ninguna hipótesis posible.'
        if len(siguen) == 1 and siguen[0]['estado'] == 'CONFIRMADA':
            return f'La respuesta es: {siguen[0]["frase"]}. Es la única hipótesis que queda.'
        partes = []
        if siguen:
            partes.append(f'Siguen siendo posibles {len(siguen)}: ' + y_lista([h['frase'] for h in siguen]) + '.')
        else:
            partes.append('No queda ninguna hipótesis posible.')
        if fuera:
            partes.append('Se descartan: ' + y_lista([h['frase'] for h in fuera]) + '.')
        return ' '.join(partes)


    def paso_hablado(paso):
        # convierte los pasos del motor a frases naturales para decirlas en voz alta
        m = re.fullmatch(r'R(\d+) es un hecho: (.+)', paso, re.IGNORECASE)
        if m:
            return f'Sé que {m.group(2)}, porque es un hecho de la base, la regla {m.group(1)}.'
        m = re.fullmatch(r'se supone h(\d+): (.+)', paso, re.IGNORECASE)
        if m:
            return f'Supongamos que {m.group(2)}.'
        m = re.fullmatch(r'se supone lo contrario de h\d+: (.+)', paso, re.IGNORECASE)
        if m:
            return f'Supongamos que {m.group(1)}.'
        m = re.fullmatch(r'como (.+), por R(\d+) → (.+)', paso, re.IGNORECASE)
        if m:
            return f'Como {m.group(1)}, por la regla {m.group(2)}, entonces {m.group(3)}.'
        m = re.fullmatch(r'✕ pero R(\d+) dice «(.+)», y con lo anterior ya no se puede cumplir: contradicción', paso, re.IGNORECASE)
        if m:
            return f'Pero la regla {m.group(1)} dice: {m.group(2)}. Eso ya no se puede cumplir, es una contradicción.'
        m = re.fullmatch(r'✕ pero eso contradice h(\d+): contradicción', paso, re.IGNORECASE)
        if m:
            return f'Pero eso contradice la hipótesis {m.group(1)}.'
        m = re.fullmatch(r'R(\d+): (.+)', paso, re.IGNORECASE)
        if m:
            return f'La regla {m.group(1)}: {m.group(2)}.'
        texto = paso.replace('→', '').replace('✕', '').replace('«', '').replace('»', '')
        texto = texto.replace('¬', 'no ')
        texto = re.sub(r'R(\d+)', r'la regla \1', texto)
        texto = texto.strip()
        return texto if texto.endswith('.') else texto + '.'


    def explicacion_en_voz(validas, EXPL):
        partes = ['Así llegué al resultado.', respuesta_en_voz(validas)]
        for h in validas:
            estado = h['estado']
            if estado not in ('DESCARTADA', 'CONFIRMADA'):
                continue
            num = re.fullmatch(r'h(\d+)', h['nombre'], re.IGNORECASE)
            nombre = f'la hipótesis {num.group(1)}' if num else h['nombre']
            if estado == 'DESCARTADA':
                partes.append(f'Descarté {nombre}, que {h["frase"]}.')
                cierre = 'Por eso se descarta.'
            else:
                partes.append(f'Confirmé {nombre}, que {h["frase"]}. Para comprobarlo supuse lo contrario.')
                cierre = 'Por eso tiene que ser cierta.'
            e = EXPL.get(h['nombre'])
            if e:
                partes.extend(paso_hablado(p) for p in e['pasos'])
                partes.append(cierre)
        posibles = [h for h in validas if h['estado'] == 'POSIBLE']
        if posibles:
            ns = y_lista([f'h{re.fullmatch(r"h(\d+)", h["nombre"], re.IGNORECASE).group(1)}' if re.fullmatch(r'h(\d+)', h['nombre'], re.IGNORECASE) else h['nombre'] for h in posibles])
            nums = re.sub(r'\bh(\d+)\b', r'hipótesis \1', ns, flags=re.IGNORECASE)
            partes.append(f'Las {nums} siguen siendo posibles: ninguna regla las descarta ni las obliga.' if len(posibles) > 1 else f'La {nums} sigue siendo posible: ninguna regla la descarta ni la obliga.')
        return ' '.join(partes)


    # 2) hipótesis: cuáles siguen siendo posibles
    with st.container(border=True):
        titulo_caja('hipótesis')
        if HIPS:
            validas = [h for h in HIPS if 'error' not in h]
            siguen = [h for h in validas if h['estado'] in ('CONFIRMADA', 'POSIBLE')]
            confirmadas = [h for h in validas if h['estado'] == 'CONFIRMADA']
            if validas and all(h['estado'] == 'BASE INCONSISTENTE' for h in validas):
                res_c = resolver(texto)
                choque = ''
                if res_c and res_c['choques']:
                    k = res_c['choques'][0]
                    choque = f'<br>choca «{esc(atoms[k].meaning)}» con «{esc(negar(atoms[k]))}»'
                linea(f'<span class="F" style="font-size:20px">SIGUEN SIENDO POSIBLES: 0</span><br>'
                      f'<span class="F">la base se volvió contradictoria: todas las ramas se cierran</span>{choque}')
            else:
                color_n = OK if siguen else BAD
                linea(f'<span style="font-size:20px">SIGUEN SIENDO POSIBLES: <b style="color:{color_n}">{len(siguen)}</b></span>')
                if confirmadas and len(siguen) == 1:
                    linea(f'<span class="V">RESPUESTA: {confirmadas[0]["nombre"]} · {esc(confirmadas[0]["frase"])} '
                          f'(es la única y la base la confirma)</span>')
                elif siguen:
                    linea('<br>'.join(f'<span class="V">✓</span> {h["nombre"]} · {esc(h["frase"])}' for h in siguen))
            filas = []
            for h in HIPS:
                if 'error' in h:
                    filas.append([h['nombre'], esc(h['frase']), f'<span class="F">no se pudo traducir</span>'])
                    continue
                nota = ' <span class="F">⚠ no aparece en las reglas</span>' if h['nueva'] else ''
                filas.append([h['nombre'], esc(h['frase']) + nota, chip(h['estado'])])
            linea('<br>' + tabla(filas, ['', 'hipótesis', 'estado']))
            linea('CONFIRMADA = verdadera en todos los modelos · POSIBLE = en algunos sí y en otros no · '
                  'DESCARTADA = en ningún modelo', 'linea dim')

            # motor de explicación: por qué se descarta o se confirma cada una
            EXPL = explicaciones(texto)
            for h in validas:
                e = EXPL.get(h['nombre'])
                if not e:
                    continue
                que = 'se descarta' if h['estado'] == 'DESCARTADA' else 'se confirma'
                with st.expander(f'¿por qué {que} {h["nombre"]}? · {h["frase"]}'):
                    if h['estado'] == 'CONFIRMADA':
                        linea('si fuera falsa, pasaría esto:', 'linea dim')
                    linea('<br>'.join(f'{i + 1}. {esc(p)}' for i, p in enumerate(e['pasos'])))
                    linea('reglas usadas: ' + ', '.join(e['reglas']), 'linea dim')

            # respuesta hablada
            frase_resp = respuesta_en_voz(validas)
            r1, r2, r3 = st.columns([1.4, 1.6, 3.2])
            boton = r1.button('escuchar respuesta', width='stretch')
            explicar_boton = r2.button('explicar con voz', width='stretch')
            por_pista = st.session_state.pop('decir', False)
            confirmacion = st.session_state.pop('confirmar', '')
            r3.markdown(f'<div class="linea dim" style="padding-top:6px">«{esc(frase_resp)}»</div>', unsafe_allow_html=True)
            if boton or por_pista:
                # un solo audio: primero lo que entendió de la pista y después las opciones que quedan
                decir((confirmacion + ' ' if por_pista and confirmacion else '') + frase_resp)
            if explicar_boton:
                texto_explicacion = explicacion_en_voz(validas, EXPL)
                decir(texto_explicacion, animado=True)
                with st.expander('texto de la explicación'):
                    linea(esc(texto_explicacion))
        else:
            linea('no hay hipótesis · agrégalas aquí abajo, o en el archivo con renglones que empiecen con  # h1:', 'linea dim')
        h1c, h2c = st.columns([4.2, 1.2])
        h1c.text_input('hipótesis', key='nueva_hip', label_visibility='collapsed',
                       placeholder='escribe una hipótesis a evaluar, con las mismas palabras que en las reglas')
        h2c.button('agregar hipótesis', width='stretch', on_click=al_agregar_hipotesis)

    with st.expander('reglas (texto de la base)', expanded=False):
        with st.container(border=True):
            titulo_caja('reglas' + ('' if st.session_state.sel == BORR else f' · {esc(st.session_state.sel)}'))
            texto = st.text_area('reglas', height=150, key='kb', label_visibility='collapsed',
                                 placeholder='Escribe las reglas y hechos en español...')
            guardado = almacen.leer_borrador() if st.session_state.sel == BORR else almacen.leer(st.session_state.sel)
            b1, bg, b2, b3, b4 = st.columns([1, 1, 2, 1.2, 1.2])
            b1.button('analizar', width='stretch')
            bg.button('guardar', width='stretch', on_click=al_guardar)
            b2.text_input('nombre', key='nuevo_nombre', label_visibility='collapsed', placeholder='nombre de la base')
            b3.button('guardar como', width='stretch', on_click=al_guardar_como)
            b4.button('borrar base', width='stretch', on_click=al_borrar, disabled=st.session_state.sel == BORR)
            if st.session_state.get('aviso_guardado'):
                linea(esc(st.session_state.aviso_guardado), 'linea F')
            estado = '● cambios sin guardar' if texto != guardado else 'todo guardado'
            clase_estado = 'linea F' if texto != guardado else 'linea dim'
            linea(f'{estado}', clase_estado)
            with st.expander('agregar personaje o concepto (para las preguntas tipo Akinator)'):
                opciones_c = caracteristicas(texto)
                st.text_input('nombre del personaje o concepto', key='per_nombre', placeholder='se guarda como «es …»')
                p1, p2 = st.columns(2)
                p1.multiselect('características que SÍ tiene', opciones_c, key='per_si')
                p1.text_input('nuevas que sí tiene (separadas por coma)', key='per_si_nuevas')
                p2.multiselect('características que NO tiene', opciones_c, key='per_no')
                p2.text_input('nuevas que no tiene (separadas por coma)', key='per_no_nuevas')
                st.button('guardar en la base', on_click=al_guardar_personaje)
                if st.session_state.get('per_aviso'):
                    linea(esc(st.session_state.per_aviso), 'linea dim')
                linea('se guarda como una regla «Si … y … entonces es …» · escribe cada característica igual en todos los '
                      'personajes y sin «y», «o», «si» o «entonces» adentro', 'linea dim')


    with st.expander('dominio de conocimiento', expanded=False):
        with st.container(border=True):
            tema = dominio(texto)
            linea(f'<span style="font-size:18px">{esc(tema) if tema else "(la base no tiene título: escribe un comentario # en el primer renglón)"}</span>')
            linea(f'{len(valid)} reglas y hechos · {len(atoms)} átomos · {len(leer_hipotesis(texto))} hipótesis', 'linea dim')

        # átomos y fórmulas lado a lado
        col_a, col_f = st.columns([1, 1.6])
        with col_a:
            with st.container(border=True):
                titulo_caja(f'átomos ({len(atoms)})')
                linea(f'<div style="{CAJA_SCROLL}">' + '<br>'.join(f'{a.letter} = {esc(a.meaning)}' for a in atoms) + '</div>')
        with col_f:
            with st.container(border=True):
                errores = sum(1 for r in rules if r.error)
                titulo_caja(f'fórmulas ({len(valid)})' + (f' · <span class="F">{errores} sin traducir</span>' if errores else ''))
                filas = []
                for r in rules:
                    if r.error:
                        filas.append(f'<span class="err">!&nbsp;&nbsp;&nbsp;{esc(r.raw)} → {esc(r.error)}</span>')
                    else:
                        extra = ' <span class="dim">(entonces inferido)</span>' if r.inferred else ''
                        f = esc(r.str).ljust(12).replace(' ', '&nbsp;')
                        filas.append(f'{r.label}&nbsp;&nbsp;{f}&nbsp;<span class="dim">{esc(r.raw)}</span>{extra}')
                linea(f'<div style="{CAJA_SCROLL}">' + '<br>'.join(filas) + '</div>')

    # encadenamiento con preguntas (tipo Akinator)
    #   hacia adelante: el programa pregunta y con las respuestas llega a la hipótesis
    #   hacia atrás: se escoge la hipótesis y el programa pregunta solo lo que necesita para demostrarla
    @st.cache_data(show_spinner=False)
    def juego_base(texto):
        a, r, letras = analyze(texto)
        r = reglas_juego(r)
        hips, origen = hipotesis_juego(texto, a, r)
        return [{'nombre': h['nombre'], 'frase': h['frase']} for h in hips], origen, es_de_produccion(r) and origen == 'reglas'


    def _frase_l(a, l):
        return a[l[0]].meaning if l[1] else negar(a[l[0]])


    @st.cache_data(show_spinner=False)
    def juego_paso(texto, modo, meta_i, cerrado, resp):
        a, r, letras = analyze(texto)
        r = reglas_juego(r)
        hips, origen = hipotesis_juego(texto, a, r)
        idx = {x.meaning: i for i, x in enumerate(a)}
        respuestas = [(idx[m], v) for m, v in resp if m in idx]
        J = estado_juego(a, r, hips, respuestas, cerrado, exclusivas=(origen == 'archivo'))
        cand = preguntables(r, len(a), hips, cerrado, solo_observables=True)
        ya = {x for x, _ in respuestas}
        q = None
        if modo == 'adelante':
            q = pregunta_adelante(a, J, hips, cand, ya)
        elif J['estados'][meta_i] == 'POSIBLE':
            q = pregunta_atras(a, r, letras, J, hips[meta_i], cand, respuestas)
        if q:
            q['texto'] = pregunta_texto(a[q['letra']])
            q['frase'] = a[q['letra']].meaning
            q['opciones'] = (a[q['letra']].meaning, negar(a[q['letra']]))
        # lo que se deduce de las respuestas: encadenamiento hacia adelante con las respuestas como hechos
        A = encadenar_adelante([x for x in r if x.f] + J['resp'], letras)
        deducciones = []
        for p in A['pasos']:
            if p['nuevas']:
                un = ' y ' if p['tipo'] == 'y' else ' o '
                deducciones.append(f'{p["regla"]}: como {un.join(_frase_l(a, x) for x in p["premisas"])} → '
                                   + ', '.join(_frase_l(a, x) for x in p['nuevas']))
        # explicaciones cuando ya no hay pregunta
        expl = {}
        if q is None:
            kb = [x for x in r if x.f] + J['extra'] + J['resp']
            quienes = range(len(hips)) if modo == 'adelante' else [meta_i]
            if modo == 'adelante' and len(hips) > 12:
                # base grande (personajes): explicar las descartadas una por una tardaría demasiado
                quienes = [i for i in quienes if J['estados'][i] != 'DESCARTADA']
            for i in quienes:
                e, h = J['estados'][i], hips[i]
                if e == 'DESCARTADA':
                    expl[i] = explicar(a, kb, letras, h['f'], f'«{h["frase"]}»')
                elif e == 'CONFIRMADA':
                    expl[i] = explicar(a, kb, letras, ('not', h['f']), f'que no fuera «{h["frase"]}»')
        return {'estados': J['estados'], 'pregunta': q, 'deducciones': deducciones, 'expl': expl,
                'quedan_preguntas': len([c for c in cand if c not in ya])}


    def _jg_hablar():
        # el juego solo habla en la vuelta que provocó el propio juego (así no se encima con otras voces)
        st.session_state.jg_hablar_ahora = True


    def _jg_empezar():
        st.session_state.jg_activo = True
        st.session_state.jg_resp = []
        _jg_hablar()


    def _jg_terminar():
        st.session_state.jg_activo = False


    def _jg_responder(valor):
        q = st.session_state.get('jg_preg')
        if q:
            st.session_state.jg_resp = st.session_state.jg_resp + [(q, valor)]
            st.session_state.jg_aviso = ''
            _jg_hablar()


    def _jg_deshacer():
        st.session_state.jg_resp = st.session_state.jg_resp[:-1]
        _jg_hablar()


    def _jg_reiniciar():
        st.session_state.jg_resp = []
        _jg_hablar()


    def _jg_voz(clave):
        audio = st.session_state.get(clave)
        if audio is None:
            return
        q = st.session_state.get('jg_opciones', ())
        oido, _, error = voz.transcribir(audio.getvalue(),
                                         contexto='Sí. No. No sé. Claro. ' + ' '.join(f'{o}.' for o in q))
        if not oido:
            st.session_state.jg_aviso = f'no se pudo transcribir: {error}'
            return
        q = st.session_state.get('jg_opciones', ())
        dicho = norm(oido)
        r = respuesta_si_no(oido)
        if q and norm(q[1]) in dicho:
            r = 'no'
        elif q and norm(q[0]) in dicho:
            r = 'si'
        if r is None:
            st.session_state.jg_aviso = f'escuché «{oido}» pero no entendí si es sí, no o no sé'
            return
        _jg_responder({'si': True, 'no': False, 'nose': None}[r])
        dicho = {'si': 'sí', 'no': 'no', 'nose': 'no sé'}[r]
        st.session_state.jg_aviso = f'escuché «{oido}» → {dicho}'
        st.session_state.jg_confirmar = f'Dijiste: {dicho}.'


    def _jg_comprobar(i):
        # pasa a hacia atrás con esa hipótesis como meta, conservando lo ya contestado
        st.session_state.jg_modo = ATRAS_J
        st.session_state.jg_meta = i
        st.session_state.jg_mantener = True
        _jg_hablar()


    ADELANTE_J, ATRAS_J = 'hacia adelante · el programa adivina', 'hacia atrás · comprueba una hipótesis'
    NOMBRE_RESP = {True: '<span class="V">sí</span>', False: '<span class="F">no</span>', None: '<span class="dim">no sé</span>'}

with tab_juego:
    with st.container(border=True):
        titulo_caja('encadenamiento con preguntas (tipo Akinator)')
        titulo_caja('base: personajes_dc (fija)')
        texto_juego = almacen.leer('personajes_dc')
        hips_j, origen_j, cerrado_def = juego_base(texto_juego)
        if not hips_j:
            linea('no hay hipótesis disponibles en personajes_dc; revisa ese archivo de personajes.',
                  'linea dim')
        else:
            g1, g2 = st.columns([2.4, 1])
            modo_j = g1.radio('modo', [ADELANTE_J, ATRAS_J], horizontal=True, key='jg_modo', label_visibility='collapsed',
                              on_change=_jg_hablar)
            cerrado = g2.checkbox('mundo cerrado', value=True, key=f'jg_cerrado|personajes_dc|{origen_j}',
                                  help='lo que concluyen las reglas solo es cierto si se cumple alguna de esas reglas; '
                                       'sirve para bases de personajes «Si … entonces es …»')
            meta_i = 0
            if modo_j == ATRAS_J:
                meta_i = st.selectbox('hipótesis a comprobar (la meta)', range(len(hips_j)), key='jg_meta', on_change=_jg_hablar,
                                      format_func=lambda i: f'{hips_j[i]["nombre"]} · {hips_j[i]["frase"]}')
                meta_i = min(meta_i or 0, len(hips_j) - 1)
            modo = 'adelante' if modo_j == ADELANTE_J else 'atras'
            clave = ('personajes_dc', modo, meta_i, cerrado, origen_j)
            if st.session_state.get('jg_clave') != clave:
                st.session_state.jg_clave = clave
                if not st.session_state.pop('jg_mantener', False):
                    st.session_state.jg_resp = []
            resp = st.session_state.jg_resp
            P = juego_paso(texto_juego, modo, meta_i, cerrado, tuple(resp))
            est = P['estados']
            vivas = [i for i, e in enumerate(est) if e in ('POSIBLE', 'CONFIRMADA')]
            q = P['pregunta']
            st.session_state.jg_preg = q['frase'] if q else None

            # resultado o pregunta (solo después de presionar «empezar»)
            decir_j = None
            activo = st.session_state.get('jg_activo', False)
            if not activo:
                linea('piensa en una de las hipótesis de abajo y presiona «empezar»' if modo == 'adelante' else
                      'escoge la hipótesis que quieres comprobar y presiona «empezar»', 'linea dim')
                st.button('empezar', on_click=_jg_empezar)
            elif modo == 'adelante':
                if all(e == 'BASE INCONSISTENTE' for e in est) and not resp:
                    linea('<span class="F" style="font-size:20px">LA BASE ES CONTRADICTORIA</span>')
                    decir_j = 'La base de conocimiento es contradictoria.'
                elif not vivas or all(x == 'BASE INCONSISTENTE' for x in est):
                    linea('<span class="F" style="font-size:20px">NINGUNA HIPÓTESIS CONCUERDA CON TUS RESPUESTAS</span>')
                    decir_j = 'Ninguna hipótesis concuerda con tus respuestas.'
                elif len(vivas) == 1:
                    h = hips_j[vivas[0]]
                    if est[vivas[0]] == 'CONFIRMADA':
                        linea(f'<span class="V" style="font-size:24px">Respuesta: {esc(h["frase"])}</span><br>'
                              f'<span class="dim">tus respuestas lo demuestran ({len(resp)} preguntas)</span>')
                        decir_j = f'Respuesta: {h["frase"]}.'
                    else:
                        linea(f'<span style="font-size:24px">CREO QUE {esc(h["frase"].upper())}</span><br>'
                              f'<span class="dim">es la única que queda, pero falta confirmarla</span>')
                        st.button('comprobarla hacia atrás', on_click=_jg_comprobar, args=(vivas[0],))
                        decir_j = f'Creo que {h["frase"]}.'
                elif not q:
                    linea(f'<span style="font-size:20px">QUEDAN {len(vivas)} Y YA NO HAY PREGUNTAS QUE LAS DISTINGAN</span>')
                    decir_j = f'Quedan {len(vivas)}: ' + y_lista([hips_j[i]['frase'] for i in vivas]) + '.'
            else:
                h = hips_j[meta_i]
                if est[meta_i] == 'CONFIRMADA':
                    linea(f'<span class="V" style="font-size:24px">Meta demostrada: {esc(h["frase"])}</span><br>'
                          f'<span class="dim">queda demostrado con tus respuestas ({len(resp)} preguntas)</span>')
                    decir_j = f'Meta demostrada: {h["frase"]}.'
                elif est[meta_i] == 'DESCARTADA' or (est[meta_i] == 'BASE INCONSISTENTE' and resp):
                    # si la contradicción la causó una respuesta, la meta tampoco se alcanza
                    otras = [hips_j[i]['frase'] for i in vivas]
                    linea(f'<span class="F" style="font-size:24px">Con esa respuesta no se puede llegar a la meta «{esc(h["frase"])}»</span>'
                          + (f'<br><span class="dim">siguen posibles: {esc(y_lista(otras))}</span>' if otras else ''))
                    if resp:
                        m_ultima, v_ultima = resp[-1]
                        a_ultima = next((a for a in analyze(texto_juego)[0] if a.meaning == m_ultima), None)
                        if a_ultima:
                            contestacion = m_ultima if v_ultima is True else negar(a_ultima) if v_ultima is False else 'no sé'
                            linea(f'Por qué: respondiste «{esc(contestacion)}», incompatible con la meta.', 'linea dim')
                    decir_j = f'Con esa respuesta no se puede llegar a la meta {h["frase"]}.'
                elif est[meta_i] == 'BASE INCONSISTENTE':
                    linea('<span class="F" style="font-size:20px">LA BASE ES CONTRADICTORIA</span>')
                elif not q:
                    linea('<span style="font-size:20px">NO SE PUEDE DEMOSTRAR NI DESCARTAR CON PREGUNTAS</span>')
                    decir_j = 'Con lo que puedo preguntar no se puede demostrar ni descartar.'

            if activo:
                # tarjetas de hipótesis (las mismas del modo caso); en bases grandes solo las que quedan
                mostrar = range(len(hips_j)) if len(hips_j) <= 24 else (vivas if len(vivas) <= 24 else [])
                tarjetas = []
                for i in mostrar:
                    clase = {'DESCARTADA': 'descartada', 'CONFIRMADA': 'resuelta'}.get(est[i], '')
                    nombre = re.sub(r'^.*?\bes\s+', '', hips_j[i]['frase']) or hips_j[i]['frase']
                    tarjetas.append(f'<div class="caso-tarjeta {clase}"><b>{esc(nombre)}</b><br>{est[i]}</div>')
                if len(hips_j) > 24:
                    st.progress(1 - len(vivas) / len(hips_j), text=f'quedan {len(vivas)} de {len(hips_j)}')
                if tarjetas:
                    st.markdown('<div class="caso-tarjetas">' + ''.join(tarjetas) + '</div>', unsafe_allow_html=True)

            if activo and q:
                if modo == 'atras' and resp and est[meta_i] == 'POSIBLE':
                    linea('Correcto, sigue a la siguiente pregunta', 'linea V')
                elif modo == 'adelante' and resp:
                    linea(f'Quedan {len(vivas)} hipótesis posibles', 'linea dim')
                linea(f'<span class="dim">PREGUNTA {len(resp) + 1}</span><br><span style="font-size:24px;color:#fff">{esc(q["texto"])}</span>')
                if modo == 'atras':
                    linea('<br>'.join(esc(p) for p in q['porque']), 'linea dim')
                st.session_state.jg_opciones = q['opciones']
                with st.container(key='caso_actions_jg'):
                    k1, k2, k3 = st.columns(3)
                k4, k5, k6 = st.columns(3)
                k1.button(q['opciones'][0], width='stretch', on_click=_jg_responder, args=(True,))
                k2.button(q['opciones'][1], width='stretch', on_click=_jg_responder, args=(False,))
                k3.button('no sé', width='stretch', on_click=_jg_responder, args=(None,))
                k4.button('deshacer', width='stretch', on_click=_jg_deshacer, disabled=not resp)
                k5.button('empezar de nuevo', width='stretch', on_click=_jg_reiniciar, disabled=not resp)
                k6.button('terminar', width='stretch', on_click=_jg_terminar)
                clave_mic = f'mic_jg{len(resp)}'
                st.audio_input('contesta con la voz: sí, no o no sé', key=clave_mic, on_change=_jg_voz, args=(clave_mic,))
                decir_j = q['texto']
            elif activo:
                k4, k5, k6, _ = st.columns([1, 1, 1, 2])
                k4.button('deshacer', width='stretch', on_click=_jg_deshacer, disabled=not resp, key='jg_d2')
                k5.button('empezar de nuevo', width='stretch', on_click=_jg_reiniciar, key='jg_r2')
                k6.button('terminar', width='stretch', on_click=_jg_terminar, key='jg_t2')
            if st.session_state.get('jg_aviso'):
                linea(esc(st.session_state.jg_aviso), 'linea dim')

            hablar_j = st.session_state.pop('jg_hablar_ahora', False)
            confirmar_j = st.session_state.pop('jg_confirmar', '')
            if st.checkbox('leer en voz alta', key='jg_leer', value=True) and activo and hablar_j and decir_j:
                decir((confirmar_j + ' ' if confirmar_j else '') + decir_j)

            # cómo van las hipótesis
            linea(tabla([[hips_j[i]['nombre'], esc(hips_j[i]['frase']), chip(e)] for i, e in enumerate(est)],
                        ['', 'hipótesis', 'estado']))
            if resp:
                linea('<br>' + tabla([[f'P{k + 1}', esc('¿' + m[:1].upper() + m[1:] + '?'), NOMBRE_RESP[v]]
                                      for k, (m, v) in enumerate(resp)], ['', 'pregunta', 'respuesta']))
            if P['deducciones']:
                with st.expander('lo que el motor deduce de tus respuestas (encadenamiento hacia adelante)',
                                 expanded=bool(resp) or not q):
                    linea('<br>'.join(esc(d) for d in P['deducciones']))
            for i, e in P['expl'].items():
                if e:
                    que = 'por qué sí' if est[i] == 'CONFIRMADA' else 'por qué no'
                    with st.expander(f'{que}: {hips_j[i]["frase"]}'):
                        linea('<br>'.join(f'{k + 1}. {esc(p)}' for k, p in enumerate(e['pasos'])))
                        linea('reglas usadas: ' + ', '.join(e['reglas']), 'linea dim')
            linea('P1, P2… = tus respuestas, que se agregan como hechos · con «no sé» la pregunta se salta', 'linea dim')



with tab_base:
    # 3) consulta libre: cualquier frase, simple o compuesta
    with st.expander('consulta libre', expanded=False):
        with st.container(border=True):
            titulo_caja('consulta libre')
            pregunta = st.text_input('consulta', key='consulta_libre', label_visibility='collapsed',
                                     placeholder='escribe cualquier frase (puede llevar y, o, no, si… entonces) y presiona Enter')
            if pregunta.strip():
                c = consulta(texto, pregunta.strip())
                if 'error' in c:
                    linea(f'no se pudo traducir: {esc(c["error"])}', 'linea F')
                else:
                    significado = {'CONFIRMADA': 'es verdadera en todos los casos: se deduce de la base',
                                   'POSIBLE': 'puede ser verdadera o falsa: la base no lo decide',
                                   'DESCARTADA': 'es falsa en todos los casos: contradice la base',
                                   'BASE INCONSISTENTE': 'la base no tiene modelos'}
                    linea(tabla([[esc(c['formula']), chip(c['estado']), significado[c['estado']]]],
                                ['fórmula', 'estado', 'significa']))
                    for n_, sug in c.get('sugerencias', {}).items():
                        linea(f'⚠ «{esc(n_)}» no aparece en ninguna regla' +
                              (f' · ¿quisiste decir «{esc(sug[0])}»?' if sug else ''), 'linea F')
            else:
                linea('dice si la frase es verdadera siempre, a veces o nunca', 'linea dim')

    # 4) lo que vale lo mismo en todos los modelos
    with st.expander('lo que se sabe con certeza', expanded=False):
        with st.container(border=True):
            titulo_caja('lo que se sabe con certeza')
            seguras = certezas(texto)
            if seguras is None:
                linea('la base es contradictoria: no hay nada que se cumpla con certeza', 'linea F')
            elif seguras == 'grande':
                linea('la base es muy grande para revisarlo frase por frase · usa la consulta libre', 'linea dim')
            else:
                verdaderas = [atoms[i].meaning for i, v in seguras if v == 'V']
                falsas = [negar(atoms[i]) for i, v in seguras if v == 'F']
                cv, cf = st.columns(2)
                with cv:
                    linea('<span class="V">✓ siempre verdadero</span><br>' +
                          ('<br>'.join(esc(x) for x in verdaderas) or '<span class="dim">-</span>'))
                with cf:
                    linea('<span class="F">✕ siempre falso, o sea:</span><br>' +
                          ('<br>'.join(esc(x) for x in falsas) or '<span class="dim">-</span>'))


    def mostrar_modelo(i, v, igual=''):
        # una asignación: letras, oración, lo que se cumple y lo que no
        asig = ' '.join(f'<span class="{x or "dim"}">{L[j]}={x or "V/F"}</span>' for j, x in enumerate(v))
        si = ', '.join(esc(atoms[j].meaning) for j, x in enumerate(v) if x == 'V') or '-'
        no = ', '.join(esc(atoms[j].meaning) for j, x in enumerate(v) if x == 'F') or '-'
        libres = ', '.join(esc(atoms[j].meaning) for j, x in enumerate(v) if x is None)
        sangria = '&nbsp;&nbsp;&nbsp;'
        texto_m = (f'M{i + 1}: {asig}{igual}'
                   f'<br>{sangria}{esc(frase_modelo(v, atoms))}'
                   f'<br>{sangria}<span class="V">✓ se cumple:</span> {si}'
                   f'<br>{sangria}<span class="F">✕ no se cumple:</span> {no}')
        if libres:
            texto_m += f'<br>{sangria}<span class="dim">○ da igual:</span> {libres}'
        linea(texto_m)


    def mostrar_svg(svg, W):
        # muestra el dibujo con botones de zoom (0 = ajustar al ancho de la pantalla)
        b64 = base64.b64encode(svg.encode('utf-8')).decode('ascii')
        zoom = st.session_state.get('zoom', 0)
        z1, z2, z3, z4, z5 = st.columns([1, 1, 1.4, 1, 1])
        if z1.button('− zoom', width='stretch'):
            zoom = max(10, (zoom or 100) - 25)
        if z2.button('+ zoom', width='stretch'):
            zoom = min(500, (zoom or 100) + 25)
        if z4.button('ajustar', width='stretch'):
            zoom = 0
        if z5.button('100%', width='stretch'):
            zoom = 100
        st.session_state.zoom = zoom
        z3.markdown(f'<div class="linea" style="text-align:center;padding-top:6px">'
                    f'zoom: {"ajustado" if zoom == 0 else str(zoom) + "%"}</div>', unsafe_allow_html=True)
        # display:block + margin auto: centrado si cabe, y si es más grande se puede desplazar hasta la orilla
        if zoom == 0:
            ancho = max(W * 0.6, min(W, 1070))
            estilo = f'display:block;margin:0 auto;width:{ancho:.0f}px;max-width:none'
        else:
            estilo = f'display:block;margin:0 auto;width:{W * zoom / 100:.0f}px;max-width:none'
        st.markdown(f'<div style="overflow:auto;max-height:900px;border:1px solid #222">'
                    f'<img src="data:image/svg+xml;base64,{b64}" style="{estilo}"></div>', unsafe_allow_html=True)


    def letra_de(l):
        # número de letra del método rápido (1 = primer átomo, negativo = negado) -> texto
        return ('¬' if l < 0 else '') + L[abs(l) - 1]


    def resumen_letras(lits, cuantas=5):
        txt = ', '.join(letra_de(x) for x in lits[:cuantas])
        if len(lits) > cuantas:
            txt += f', … (+{len(lits) - cuantas})'
        return txt


    def agrupar_cierres_texto(texto):
        """Compacta cierres repetidos en la descripción que genera el motor."""
        patron = re.compile(r'(se cierra: )(.*?)(?=(?: · fin)|$)')

        def compactar(coincidencia):
            cierres = coincidencia.group(2).split('; ')
            cantidades = {}
            for cierre in cierres:
                cantidades[cierre] = cantidades.get(cierre, 0) + 1
            resumen = '; '.join(
                f'{cierre} (×{cantidad})' if cantidad > 1 else cierre
                for cierre, cantidad in cantidades.items()
            )
            return coincidencia.group(1) + resumen

        return patron.sub(compactar, texto)


    def dibujar_arbol_rapido(arbol, paso, hl):
        # dibuja el árbol que recorrió el método rápido, hasta el nodo número «paso»
        def ancho(s, size):
            return len(s) * size * 0.6

        PX, PY, LH, GX, GY, MARCA = 10, 8, 20, 30, 56, 34
        # nodos del recorrido hasta el paso pedido
        crudos = []
        for i, n in enumerate(arbol[:paso + 1]):
            crudos.append({'id': i, 'padre': n['padre'], 'hijos': [], 'dato': n})
        for n in crudos:
            if n['padre'] is not None:
                crudos[n['padre']]['hijos'].append(n)

        # una cadena de nodos con un solo hijo se junta en una caja, para que el árbol no sea una línea larguísima
        nodos = []

        def armar(n, padre_vis):
            cadena = [n]
            while n['padre'] is not None and len(cadena[-1]['hijos']) == 1:
                cadena.append(cadena[-1]['hijos'][0])
            ult = cadena[-1]
            if n['padre'] is None:
                lineas = [f'raíz: R1 … R{len(valid)} verdaderas']
                if n['dato']['lits']:
                    lineas.append(f'obligadas ({len(n["dato"]["lits"])}): ' + resumen_letras(n['dato']['lits']))
            else:
                lineas = [letra_de(n['dato']['decision'])]
                if len(cadena) > 1:
                    resto = [f'{letra_de(c["dato"]["decision"])}' for c in cadena[1:]]
                    txt = ', '.join(resto[:4]) + (f', … (+{len(resto) - 4})' if len(resto) > 4 else '')
                    lineas.append(f'luego 1ª rama en {len(resto)} bifurcacion{"es" if len(resto) > 1 else ""}: {txt}')
                obl = sum(len(c['dato']['lits']) - 1 for c in cadena)
                if obl:
                    todas = [x for c in cadena for x in c['dato']['lits'][1:]]
                    lineas.append(f'+ obligadas ({obl}): ' + resumen_letras(todas, 4))
            vis = {'id': ult['id'], 'ids': [c['id'] for c in cadena], 'padre': padre_vis, 'lineas': lineas,
                   'hijos': [], 'dato': ult['dato'], 'primero': n}
            nodos.append(vis)
            for h in ult['hijos']:
                vis['hijos'].append(armar(h, vis))
            return vis

        import sys
        sys.setrecursionlimit(max(10000, sys.getrecursionlimit()))
        armar(crudos[0], None)
        hl = {nodos[k]['id'] for k in range(len(nodos)) if any(i in hl for i in nodos[k]['ids'])}

        def etiqueta_hoja(n):
            d = n['dato']
            if d['cerrada'] is not None:
                x = L[d['cerrada']]
                return f'✕ cerrada: {x} y ¬{x}'
            if d['modelo'] is not None:
                return f'○ abierta → M{d["modelo"] + 1}'
            return '...'

        def etiqueta_rama(n):
            h = n['hijos'][0]['primero']
            x = L[abs(h['dato']['decision']) - 1]
            return f'paso {h["id"]} · {h["dato"]["regla"]}: {x} | ¬{x}'

        # medidas sin recursión (el árbol puede ser profundo)
        orden = []
        pila = [nodos[0]]
        while pila:
            n = pila.pop()
            orden.append(n)
            pila.extend(n['hijos'])
        for n in reversed(orden):
            n['w'] = max(30, max(ancho(t, 14) for t in n['lineas'])) + 2 * PX
            n['h'] = len(n['lineas']) * LH + 2 * PY - 4
            hijos = sum(c['sw'] for c in n['hijos']) + GX * max(0, len(n['hijos']) - 1)
            extra = n['w'] + 2 * (ancho(etiqueta_rama(n), 11) + 10) if n['hijos'] else ancho(etiqueta_hoja(n), 12) + 10
            n['sw'] = max(n['w'], extra, hijos)
        fondo = 0
        nodos[0]['cx'], nodos[0]['y'] = nodos[0]['sw'] / 2 + 10, 10
        for n in orden:
            n['x'] = n['cx'] - n['w'] / 2
            fondo = max(fondo, n['y'] + n['h'] + (0 if n['hijos'] else MARCA))
            hijos = sum(c['sw'] for c in n['hijos']) + GX * max(0, len(n['hijos']) - 1)
            x = n['cx'] - hijos / 2
            for c in n['hijos']:
                c['cx'], c['y'] = x + c['sw'] / 2, n['y'] + n['h'] + GY + (16 if n['padre'] is None else 0)
                x += c['sw'] + GX
        W, H = nodos[0]['sw'] + 20, fondo + 10

        partes = []
        for n in orden:
            d = n['dato']
            if n['hijos']:
                y0 = n['y'] + n['h'] + (18 if n['padre'] is None else 0)
                for c in n['hijos']:
                    color = FG if c['id'] in hl else LINE
                    partes.append(f'<line x1="{n["cx"]}" y1="{y0}" x2="{c["cx"]}" y2="{c["y"]}" stroke="{color}" stroke-width="1.2"/>')
                partes.append(f'<text x="{n["x"] + n["w"] + 8}" y="{n["y"] + n["h"] - 6}" fill="{DIM}" font-size="11">'
                              f'{esc(etiqueta_rama(n))}</text>')
            hoja = not n['hijos']
            if d['cerrada'] is not None:
                borde = BAD
            elif d['modelo'] is not None:
                borde = OK
            else:
                borde = FG if n['padre'] is None else LINE
            grosor = 2.4 if n['id'] in hl else 1.4
            partes.append(f'<rect x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" fill="{BG}" '
                          f'stroke="{borde}" stroke-width="{grosor}"/>')
            for i, t in enumerate(n['lineas']):
                color = FG if i == 0 else DIM
                partes.append(f'<text x="{n["x"] + PX}" y="{n["y"] + PY + 14 + i * LH}" fill="{color}" font-size="14">{esc(t)}</text>')
            if hoja:
                color = BAD if d['cerrada'] is not None else (OK if d['modelo'] is not None else DIM)
                partes.append(f'<text x="{n["cx"]}" y="{n["y"] + n["h"] + 18}" fill="{color}" font-size="12" text-anchor="middle">'
                              f'{esc(etiqueta_hoja(n))}</text>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
               f'font-family="Consolas, Courier New, monospace"><rect width="100%" height="100%" fill="{BG}"/>'
               f'{"".join(partes)}</svg>')
        return svg, W


    total = pasos_arbol(texto)
    T = None

    # árbol semántico paso a paso
    with st.expander('árbol semántico', expanded=False):
        with st.container(border=True):
            titulo_caja('árbol semántico')
            RAPIDO, COMPLETO = 'rápido (con poda)', 'completo (método clásico)'
            modo = st.radio('tipo de árbol', [RAPIDO, COMPLETO], index=1 if total is not None else 0, horizontal=True,
                            key='modo_arbol')
            if modo == RAPIDO:
                # base grande: el árbol completo sería enorme, así que se dibuja el árbol que recorre el método rápido
                res = resolver(texto)
                arbol = res['arbol']
                linea(f'la base tiene {len(valid)} reglas: se dibuja el árbol con poda. en cada nodo se aplican primero todas las '
                      f'letras obligadas (como las reglas que no bifurcan) y solo se bifurca cuando una regla todavía no se cumple: '
                      f'una rama con la letra verdadera y otra con la letra falsa. cada rama se cierra en cuanto aparece una contradicción.',
                      'linea dim')
                clave = 'rap:' + str(hash(texto))
                ultimo = len(arbol) - 1
                if st.session_state.get('last_text') != clave:
                    st.session_state.last_text = clave
                    st.session_state.step = ultimo
                step = min(st.session_state.get('step', ultimo), ultimo)
                c1, c2, c3, c4, c5 = st.columns([1, 1, 1.4, 1, 1])
                if c1.button('|<', width='stretch', disabled=step <= 0):
                    step = 0
                if c2.button('<', width='stretch', disabled=step <= 0):
                    step = max(0, step - 1)
                if c4.button('>', width='stretch', disabled=step >= ultimo):
                    step = min(ultimo, step + 1)
                if c5.button('>|', width='stretch', disabled=step >= ultimo):
                    step = ultimo
                st.session_state.step = step
                c3.markdown(f'<div class="linea" style="text-align:center;padding-top:6px">paso {step}/{ultimo}</div>',
                            unsafe_allow_html=True)
                if step == 0:
                    msg = f'paso 0: se suponen verdaderas las {len(valid)} reglas y se aplican {len(arbol[0]["lits"])} letras obligadas'
                else:
                    d = arbol[step]
                    x = letra_de(d['decision'])
                    msg = f'paso {step}: {d["regla"]} todavía no se cumple, se toma la rama {x} y se aplican {len(d["lits"]) - 1} letras obligadas'
                    if d['cerrada'] is not None:
                        msg += f' · se cierra: {L[d["cerrada"]]} y ¬{L[d["cerrada"]]}'
                    if d['modelo'] is not None:
                        msg += f' · rama abierta → M{d["modelo"] + 1}'
                msg = agrupar_cierres_texto(msg)
                linea(esc(msg), 'linea dim')
                linea(f'cláusulas: {res["clausulas"]} · nodos: {len(arbol)} · ramas cerradas: {res["cerradas"]} · '
                      f'tiempo: {res["segundos"]} s' + (' · se dibujan los primeros nodos' if res['arbol_cortado'] else '') +
                      ('' if res['completo'] else f' · se detuvo al encontrar {len(res["modelos"])} modelos'))
                hl = set()
                hojas_modelo = {d['modelo']: i for i, d in enumerate(arbol) if d['modelo'] is not None}
                if len(hojas_modelo) > 1:
                    sel = st.selectbox('resaltar', ['resaltar rama: (ninguna)'] + [f'M{k + 1}' for k in sorted(hojas_modelo)],
                                       label_visibility='collapsed')
                    if sel.startswith('M'):
                        i = hojas_modelo[int(sel[1:]) - 1]
                        while i is not None:
                            hl.add(i)
                            i = arbol[i]['padre']
                svg, W = dibujar_arbol_rapido(arbol, step, hl)
                mostrar_svg(svg, W)
                linea(f'recuadro <span class="V">verde</span> = rama abierta (modelo) · <span class="F">rojo</span> = rama cerrada · '
                      f'«obligadas» = letras que se deducen sin bifurcar · si el árbol no cabe, usa + zoom y desplázate', 'linea dim')
            elif total is None:
                # árbol completo de una base grande: método clásico construido rama por rama, escrito como carpetas
                linea('árbol completo con el método clásico: se desarrolla cada fórmula en todas las ramas, sin poda. '
                      'con muchas reglas crece muchísimo, así que se construye hasta el número de nodos elegido.', 'linea dim')
                cap = st.select_slider('nodos a construir', options=[2000, 5000, 10000, 20000, 50000], value=20000)
                with st.spinner('construyendo el árbol completo...'):
                    A, lineas_arbol = construir_completo(texto, cap)
                if A['completo']:
                    estado = '<span class="V">árbol completo terminado</span>'
                else:
                    estado = (f'<span class="F">se construyeron {len(A["nodos"])} nodos y quedaron {A["pendientes"]} ramas sin terminar</span>'
                              f' · el árbol completo de esta base es más grande que lo que cabe en la memoria de una computadora;'
                              f' el resultado de abajo se calcula con el método rápido')
                linea(f'{estado}<br>nodos: {len(A["nodos"])} · ramas abiertas: {A["abiertas"]} · ramas cerradas: {A["cerradas"]} · '
                      f'tiempo: {A["segundos"]} s')
                cuerpo = []
                for t, fin in lineas_arbol:
                    if fin.startswith('✕'):
                        cuerpo.append(esc(t[:-len(fin)]) + f'<span class="F">{esc(fin)}</span>')
                    elif fin.startswith('○'):
                        cuerpo.append(esc(t[:-len(fin)]) + f'<span class="V">{esc(fin)}</span>')
                    else:
                        cuerpo.append(esc(t))
                st.markdown(f'<div style="max-height:700px;overflow:auto;white-space:pre;font-size:13px;line-height:1.5;'
                            f'border:1px solid #222;padding:8px">' + '\n'.join(cuerpo) + '</div>', unsafe_allow_html=True)
                st.download_button('descargar el árbol completo (.txt)', '\n'.join(t for t, _ in lineas_arbol),
                                   file_name='arbol_completo.txt')
                linea('├─ └─ = bifurcación (β) · renglón sin rama = regla que no bifurca (α) · '
                      '<span class="F">✕</span> rama cerrada · <span class="V">○</span> rama abierta', 'linea dim')
            else:
                if st.session_state.get('last_text') != texto:
                    st.session_state.last_text = texto
                    st.session_state.step = total
                step = min(st.session_state.get('step', total), total)

                c1, c2, c3, c4, c5 = st.columns([1, 1, 1.4, 1, 1])
                if c1.button('|<', width='stretch', disabled=step <= 0):
                    step = 0
                if c2.button('<', width='stretch', disabled=step <= 0):
                    step = max(0, step - 1)
                if c4.button('>', width='stretch', disabled=step >= total):
                    step = min(total, step + 1)
                if c5.button('>|', width='stretch', disabled=step >= total):
                    step = total
                st.session_state.step = step
                c3.markdown(f'<div class="linea" style="text-align:center;padding-top:6px">paso {step}/{total}</div>',
                            unsafe_allow_html=True)

                T = run_tableau(valid, L, step)
                open_idx = {leaf.id: i + 1 for i, leaf in enumerate(T['open'])} if T['done'] else {}
                models = [model_of(leaf, len(atoms)) for leaf in T['open']] if T['done'] else []

                # explicación del paso actual
                if step == 0:
                    msg = 'paso 0: se suponen verdaderas todas las reglas (' + ', '.join(r.label for r in valid) + ')'
                else:
                    lg = T['log'][step - 1]
                    if lg['kind'] == 'α':
                        como = 'no bifurca: ' + lg['branches'][0]
                    else:
                        como = 'bifurca en ' + lg['branches'][0] + ' | ' + lg['branches'][1]
                    msg = f'paso {step}: se aplica {lg["src"] + " = " if lg["src"] else ""}{lg["str"]} ({lg["rule"]}), {como}'
                    if lg['closed']:
                        msg += ' · se cierra: ' + '; '.join(' y '.join(c) for c in lg['closed'])
                    msg = agrupar_cierres_texto(msg)
                if T['done']:
                    msg += ' · fin'
                linea(esc(msg), 'linea dim')

                # resaltar la rama de un modelo
                hl = set()
                if len(models) > 1:
                    sel = st.selectbox('resaltar', ['resaltar rama: (ninguna)'] + [f'M{i + 1}' for i in range(len(models))],
                                       label_visibility='collapsed')
                    if sel.startswith('M'):
                        hl = set(models[int(sel[1:]) - 1][1])

                # medidas del dibujo
                def ancho(s, size):
                    return len(s) * size * 0.6

                PX, PY, LH, GX, GY, MARCA = 10, 8, 20, 30, 56, 34

                def etiqueta_rama(n):
                    # texto que va en la rama que sale de este nodo
                    v = n.children[0].via
                    src = v['src'] if len(v['src']) <= 12 else ''
                    return f'paso {v["step"]} · {src} ({v["rule"]})'.replace(' ·  (', ' · (')

                def etiqueta_hoja(n):
                    if n.closed:
                        return '✕ cerrada: ' + ' y '.join(n.close_lits)
                    if T['done']:
                        return '○ abierta → M%d' % open_idx[n.id]
                    return '...'

                def medir(n):
                    w = 30
                    for e in n.entries:
                        t = (e.label + ' ' if e.label else '') + e.str
                        x = ancho(t, 14)
                        if e.applied:
                            x += 6 + ancho('✓' + str(e.applied), 12)
                        w = max(w, x)
                    n.w = w + 2 * PX
                    n.h = len(n.entries) * LH + 2 * PY - 4
                    extra = ancho(etiqueta_hoja(n), 12) + 10 if not n.children else 0
                    for c in n.children:
                        medir(c)
                    hijos = sum(c.sw for c in n.children) + GX * max(0, len(n.children) - 1)
                    if n.children:
                        extra = n.w + 2 * (ancho(etiqueta_rama(n), 11) + 10)
                    n.sw = max(n.w, extra, hijos)

                fondo = [0]

                def ubicar(n, cx, y):
                    n.cx, n.x, n.y = cx, cx - n.w / 2, y
                    bajo = 16 if n.parent is None else 0
                    fondo[0] = max(fondo[0], y + n.h + (0 if n.children else MARCA))
                    hijos = sum(c.sw for c in n.children) + GX * max(0, len(n.children) - 1)
                    x = cx - hijos / 2
                    for c in n.children:
                        ubicar(c, x + c.sw / 2, y + n.h + GY + bajo)
                        x += c.sw + GX

                raiz = T['root']
                medir(raiz)
                ubicar(raiz, raiz.sw / 2 + 10, 10)
                W, H = raiz.sw + 20, fondo[0] + 10

                partes = []
                for n in T['nodes']:
                    enc = n.id in hl
                    # ramas hacia los hijos
                    if n.children:
                        y0 = n.y + n.h + (18 if n.parent is None else 0)
                        for c in n.children:
                            color = FG if c.id in hl else LINE
                            partes.append(f'<line x1="{n.cx}" y1="{y0}" x2="{c.cx}" y2="{c.y}" stroke="{color}" stroke-width="1.2"/>')
                        partes.append(f'<text x="{n.x + n.w + 8}" y="{n.y + n.h - 6}" fill="{DIM}" font-size="11">{esc(etiqueta_rama(n))}</text>')
                    if n.parent is None:
                        partes.append(f'<text x="{n.cx}" y="{n.y + n.h + 13}" fill="{DIM}" font-size="11" text-anchor="middle">'
                                      f'raíz: todas las reglas verdaderas</text>')
                    # caja del nodo
                    hoja = not n.children
                    borde = BAD if n.closed else (OK if hoja and T['done'] else (FG if n.parent is None else LINE))
                    grosor = 2.4 if enc else 1.4
                    partes.append(f'<rect x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" fill="{BG}" stroke="{borde}" stroke-width="{grosor}"/>')
                    for i, e in enumerate(n.entries):
                        ty = n.y + PY + 14 + i * LH
                        t = (e.label + ' ' if e.label else '') + e.str
                        partes.append(f'<text x="{n.x + PX}" y="{ty}" fill="{FG}" font-size="14">{esc(t)}</text>')
                        if e.applied:
                            partes.append(f'<text x="{n.x + PX + ancho(t, 14) + 6}" y="{ty}" fill="{OK}" font-size="12">✓{e.applied}</text>')
                    if hoja:
                        color = BAD if n.closed else (OK if T['done'] else DIM)
                        partes.append(f'<text x="{n.cx}" y="{n.y + n.h + 18}" fill="{color}" font-size="12" text-anchor="middle">'
                                      f'{esc(etiqueta_hoja(n))}</text>')

                svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
                       f'font-family="Consolas, Courier New, monospace"><rect width="100%" height="100%" fill="{BG}"/>'
                       f'{"".join(partes)}</svg>')
                mostrar_svg(svg, W)
                linea(f'recuadro <span class="V">verde</span> = rama abierta (modelo) · <span class="F">rojo</span> = rama cerrada · '
                      f'✓n = regla ya aplicada en el paso n · si el árbol no cabe, usa + zoom y desplázate', 'linea dim')

    # resultado
    with st.expander('resultado', expanded=False):
        with st.container(border=True):
            titulo_caja('resultado')
            if T is not None:
                # resultado del árbol dibujado
                if not T['done']:
                    linea('en proceso... avanza hasta el último paso (>|)', 'linea dim')
                elif not T['open']:
                    linea('<span class="F">INSATISFACIBLE</span> · todas las ramas se cierran, la base de conocimiento es inconsistente')
                    por_letra = {a.letter: a for a in atoms}
                    choques = []
                    for n in T['nodes']:
                        if n.closed:
                            letra = n.close_lits[0].lstrip('¬')
                            a = por_letra[letra]
                            txt = f'✕ «{esc(a.meaning)}» y «{esc(negar(a))}» no pueden ser ciertas a la vez ({letra}, ¬{letra})'
                            if txt not in choques:
                                choques.append(txt)
                    linea('<br>'.join(choques), 'linea F')
                else:
                    linea(f'SATISFACIBLE · {len(T["open"])} abierta(s), {T["closed_count"]} cerrada(s)')
                    vistos = {}
                    for i, (v, _) in enumerate(models):
                        clave = tuple(v)
                        igual = f'&nbsp;&nbsp;<span class="dim">(igual a M{vistos[clave]})</span>' if clave in vistos else ''
                        vistos.setdefault(clave, i + 1)
                        nv, nf, nx = v.count('V'), v.count('F'), v.count(None)
                        with st.expander(f'M{i + 1} · {nv} verdaderas · {nf} falsas · {nx} da igual', expanded=(i == 0)):
                            mostrar_modelo(i, v, igual)
            else:
                # resultado del método rápido
                res = resolver(texto)
                if not res['modelos']:
                    linea('<span class="F">INSATISFACIBLE</span> · todas las ramas se cierran, la base de conocimiento es inconsistente')
                    choques = [f'✕ «{esc(atoms[k].meaning)}» y «{esc(negar(atoms[k]))}» no pueden ser ciertas a la vez '
                               f'({L[k]}, ¬{L[k]})' for k in res['choques']]
                    linea('<br>'.join(choques), 'linea F')
                else:
                    n = len(res['modelos'])
                    if res['completo']:
                        cuantos = f'{n} rama(s) abierta(s) (modelos)'
                    else:
                        cuantos = f'se muestran las primeras {n} ramas abiertas (hay más)'
                    linea(f'SATISFACIBLE · {cuantos} · {res["cerradas"]} cerrada(s)')
                    linea('cada modelo está en su desplegable; ábrelo para ver lo que se cumple y lo que no', 'linea dim')
                    for i, v in enumerate(res['modelos']):
                        nv, nf, nx = v.count('V'), v.count('F'), v.count(None)
                        with st.expander(f'M{i + 1} · {nv} verdaderas · {nf} falsas · {nx} da igual', expanded=(i == 0 and len(atoms) <= 30)):
                            mostrar_modelo(i, v)


def _frase_lit_app(lit, atoms):
    i, verdad = lit
    return atoms[i].meaning if verdad else negar(atoms[i])


def _meta_de_texto(texto_meta, atoms):
    encontrados = interpretar_pista(texto_meta, atoms)
    buenos = [x for x in encontrados if x.get('letra') and x['confianza'] >= 0.6]
    if len(buenos) == 1:
        atomo = next((i for i, a in enumerate(atoms) if a.letter == buenos[0]['letra']), None)
        if atomo is not None:
            return (atomo, not buenos[0].get('negada', False)), True
    return None, False


def _hechos_por_defecto(rules):
    hechos, _, _ = base_de_reglas(rules)
    return list(dict.fromkeys(lit for lit, _ in hechos))


def _reglas_con_hechos(rules, seleccion):
    """Crea una vista en memoria con solo reglas y los hechos seleccionados."""
    reglas = [r for r in rules if r.f and r.f[0] in ('imp', 'iff')]
    for n, (i, verdad) in enumerate(seleccion, 1):
        formula = ('atom', i) if verdad else ('not', ('atom', i))
        reglas.append(SimpleNamespace(f=formula, label=f'Hecho elegido {n}'))
    return reglas


def _cambio_hechos_forward():
    st.session_state.pop('forward_result', None)


def _cambio_hechos_back():
    st.session_state.pop('back_result', None)


def _opciones_hechos(rules, atoms):
    _, reglas, _ = base_de_reglas(rules)
    premisas = {i for regla in reglas for i, _ in regla['premisas']}
    conclusiones = {i for regla in reglas for i, _ in regla['conclusiones']}
    observables = premisas - conclusiones
    orden = sorted(range(len(atoms)), key=lambda i: (i not in observables, i))
    return [(i, verdad) for i in orden for verdad in (True, False)]


with tab_delante:
    st.subheader('Encadenamiento hacia adelante')
    st.caption('Elige los hechos iniciales y observa cada regla conforme se dispara.')
    opciones_hechos = _opciones_hechos(valid, atoms)
    hechos_iniciales = _hechos_por_defecto(valid)
    seleccion_forward = st.multiselect(
        'Hechos de partida', opciones_hechos, default=hechos_iniciales,
        format_func=lambda x: _frase_lit_app(x, atoms), key='forward_facts',
        on_change=_cambio_hechos_forward)
    contradictorios = {i for i, _ in seleccion_forward
                       if (i, True) in seleccion_forward and (i, False) in seleccion_forward}
    if contradictorios:
        st.warning('No puedes elegir un hecho y su negación a la vez.')
    if st.button('Ejecutar encadenamiento hacia adelante', key='run_forward'):
        if not contradictorios:
            st.session_state['forward_result'] = encadenar_adelante(
                _reglas_con_hechos(valid, seleccion_forward), L)
    resultado_delante = st.session_state.get('forward_result')
    if resultado_delante:
        if resultado_delante['pasos']:
            for i, paso in enumerate(resultado_delante['pasos'], 1):
                premisas = paso['premisas']
                texto_premisas = ' y '.join(f'{L[x[0]]} = {"V" if x[1] else "F"} («{_frase_lit_app(x, atoms)}»)' for x in premisas)
                conclusiones = paso['nuevas'] or paso['conclusiones']
                texto_conclusiones = ', '.join(f'{L[x[0]]} = {"V" if x[1] else "F"} («{_frase_lit_app(x, atoms)}»)' for x in conclusiones)
                st.markdown(f'**Paso {i} · {esc(paso["regla"])} se dispara porque {esc(texto_premisas)} → {esc(texto_conclusiones)}**')
        else:
            st.info('Ninguna regla se disparó con los hechos iniciales.')
        iniciales = []
        deducidos = []
        for i, atom in enumerate(atoms):
            dato = resultado_delante['conocido'].get(i)
            if dato is None:
                continue
            valor, origen, ciclo = dato
            fila = [atom.letter, atom.meaning, 'V' if valor else 'F', origen]
            (iniciales if ciclo == 0 else deducidos).append(fila)
        st.markdown('**Hechos iniciales**')
        st.dataframe({'Átomo': [x[0] for x in iniciales], 'Frase': [x[1] for x in iniciales],
                      'Valor': [x[2] for x in iniciales], 'Origen': [x[3] for x in iniciales]},
                     hide_index=True, width='stretch')
        st.markdown('**Hechos deducidos**')
        st.dataframe({'Átomo': [x[0] for x in deducidos], 'Frase': [x[1] for x in deducidos],
                      'Valor': [x[2] for x in deducidos], 'Origen': [x[3] for x in deducidos]},
                     hide_index=True, width='stretch')
        if st.button('Leer resultado', key='speak_forward'):
            decir('El encadenamiento hacia adelante disparó ' + str(len(resultado_delante['pasos'])) + ' reglas. ' +
                  (f'El total de hechos conocidos es {len(resultado_delante["conocido"])}.' if resultado_delante['conocido'] else 'No se dedujeron hechos nuevos.'))


with tab_detras:
    st.subheader('Encadenamiento hacia atrás')
    opciones_lit = [(i, verdad) for i in range(len(atoms)) for verdad in (True, False)]
    hips_meta = []
    etiquetas_meta = {}
    for nombre, frase in leer_hipotesis(texto):
        hip, clara = _meta_de_texto(frase, atoms)
        if clara and hip not in hips_meta:
            for opcion in (hip, (hip[0], not hip[1])):
                if opcion not in hips_meta:
                    hips_meta.append(opcion)
                    etiquetas_meta[opcion] = f'{nombre}: {_frase_lit_app(opcion, atoms)}'
    _, reglas_motor, _ = base_de_reglas(valid)
    conclusiones = []
    for regla in reglas_motor:
        for lit in regla['conclusiones']:
            if lit not in conclusiones:
                conclusiones.append(lit)
    opciones_meta = hips_meta + [x for x in conclusiones if x not in hips_meta]
    opciones_meta += [x for x in opciones_lit if x not in opciones_meta]
    meta_elegida = st.selectbox(
        'Meta', opciones_meta, index=None, placeholder='Elige una meta…',
        format_func=lambda x: etiquetas_meta.get(x, _frase_lit_app(x, atoms)),
        key='back_goal_choice', on_change=al_cambiar_meta)
    hechos_iniciales_back = _hechos_por_defecto(valid)
    seleccion_back = st.multiselect(
        'Hechos de partida', _opciones_hechos(valid, atoms), default=hechos_iniciales_back,
        format_func=lambda x: _frase_lit_app(x, atoms), key='back_facts',
        on_change=_cambio_hechos_back)
    with st.expander('O escribe la meta', expanded=False):
        texto_meta = st.text_input('Meta en español', key='back_goal', on_change=al_cambiar_meta)
    meta_texto, clara = _meta_de_texto(texto_meta, atoms) if texto_meta.strip() else (None, False)
    meta = meta_texto if clara else meta_elegida
    if st.button('Demostrar meta', key='run_backward', disabled=meta is None):
        reglas_atras = _reglas_con_hechos(valid, seleccion_back)
        res_atras = encadenar_atras(reglas_atras, L, meta)
        st.session_state['back_result'] = (res_atras, meta)
    if st.session_state.get('back_result'):
        res_atras, meta_resultado = st.session_state['back_result']
        frase_meta = _frase_lit_app(meta_resultado, atoms)
        st.markdown(f"## {'Se demuestra' if res_atras['demostrada'] else 'No se demuestra'}")
        st.markdown(f'**Meta:** {esc(frase_meta)}')
        arbol_atras = atras_en_texto(res_atras['nodos'], L, atoms)
        st.code('\n'.join(x[0] for x in arbol_atras), language=None)
        cadena = [n['texto'] for n in res_atras['nodos'] if n['lit'] is None and n['estado'] == 'ok']
        st.markdown('**Cadena de reglas:** ' + (' → '.join(esc(x) for x in cadena) if cadena else 'ninguna regla logró demostrar la meta.'))
        if st.button('Leer resultado', key='speak_backward'):
            decir((f'Sí, se puede demostrar que {frase_meta}.' if res_atras['demostrada'] else
                   f'No se puede demostrar que {frase_meta}.') + (' Se usaron ' + ', '.join(res_atras['nodos'][i]['texto'].split(':', 1)[0].replace('por ', '') for i in range(len(res_atras['nodos'])) if res_atras['nodos'][i]['lit'] is None and res_atras['nodos'][i]['estado'] == 'ok') if res_atras['demostrada'] else ''))


def _clasificar_voz(texto):
    if not texto.strip(): return 'Hecho'
    a = analyze(st.session_state.get('kb', ''))[0]
    return {'regla': 'Regla', 'hecho': 'Hecho', 'pregunta': 'Pregunta'}[interpretar_dictado(texto, a)['tipo']]


def _guardar_voz(confirmar=False):
    s = st.session_state
    texto = s.get('voice_text', '').strip()
    tipo = s.get('voice_type', 'Automático')
    atoms_v, rules_v, letras_v = analyze(s.kb)
    entendido = interpretar_dictado(texto, atoms_v)
    if tipo == 'Automático': tipo = {'regla':'Regla','hecho':'Hecho','pregunta':'Pregunta'}[entendido['tipo']]
    s.voice_class = tipo
    if not texto:
        s.voice_feedback = 'Escribe o dicta un texto primero.'
        return
    s.voice_understood = entendido
    if entendido['nuevas']:
        s.voice_notices = []
        for x in entendido['nuevas']:
            sugerida = parecidas(x, atoms_v, n=1)
            aviso = f'«{x}» no aparece en ninguna regla'
            if sugerida: aviso += f', ¿quisiste decir «{sugerida[0]}»?'
            else: aviso += '.'
            s.voice_notices.append(aviso)
    else: s.voice_notices = []
    if entendido['tipo'] == 'regla' and entendido['confianza'] < .6 and not confirmar:
        s.voice_feedback = 'Entendí ' + tipo.upper() + ': ' + entendido['canonico'] + '. ¿Lo agrego?'
        s.voice_speak = s.voice_feedback
        s.voice_pending = True
        s.voice_needs_confirm = True
        return
    s.voice_needs_confirm = False
    previo = s.kb
    if tipo != 'Pregunta':
        s.voice_tree = ''
    if tipo == 'Regla':
        # si el tipo se forzó a mano y el intérprete no vio una regla, se usa lo dictado tal cual
        regla = entendido['canonico'] if entendido['tipo'] == 'regla' else texto[0].upper() + texto[1:]
        s.kb = _insertar_regla(s.kb, regla)
        s.voice_undo = previo
        s.voice_feedback = f'Agregué la regla: {regla}'
        s.voice_speak = s.voice_feedback
    elif tipo == 'Hecho':
        hechos = entendido['canonico'].splitlines()
        kb = s.kb.rstrip('\n')
        if ENCABEZADO_D not in kb:
            kb += '\n\n' + ENCABEZADO_D
        s.kb = kb + '\n' + '\n'.join(hechos) + '\n'
        s.voice_undo = previo
        s.voice_feedback = f'Agregué los hechos: {y_lista(hechos)}'
        s.voice_speak = s.voice_feedback
    else:
        atoms_v, rules_v, letras_v = analyze(s.kb)
        meta_v, clara_v = _meta_de_texto(entendido['canonico'], atoms_v)
        if not clara_v:
            s.voice_feedback = 'No encontré una meta clara. Prueba escribiendo una frase de la base.'
            return
        resultado_v = encadenar_atras([r for r in rules_v if r.f], letras_v, meta_v)
        frase_v = _frase_lit_app(meta_v, atoms_v)
        s.voice_feedback = (f'Sí, se puede demostrar que {frase_v}.' if resultado_v['demostrada'] else
                            f'No se puede demostrar que {frase_v}.')
        s.voice_tree = '\n'.join(x[0] for x in atras_en_texto(resultado_v['nodos'], letras_v, atoms_v))
        s.voice_speak = s.voice_feedback
    if tipo in ('Regla', 'Hecho'):
        if s.sel == BORR:
            almacen.guardar_borrador(s.kb)
        else:
            almacen.guardar(s.sel, s.kb)
    s.voice_pending = True


def _deshacer_voz():
    # en un callback: la base (key 'kb') no se puede cambiar después de dibujar su cuadro de texto
    s = st.session_state
    if not s.get('voice_undo'):
        return
    s.kb = s.pop('voice_undo')
    if s.sel == BORR:
        almacen.guardar_borrador(s.kb)
    else:
        almacen.guardar(s.sel, s.kb)
    s.voice_feedback = 'Se deshizo la última adición de Voz.'
    s.voice_speak = s.voice_feedback
    s.voice_pending = True
    s.voice_understood = None
    s.voice_tree = ''


with tab_voz:
    st.subheader('Voz')
    st.audio_input('Dicta una regla, un hecho o una pregunta', key='voice_mic', on_change=al_grabar_voz)
    if st.session_state.get('voice_error'):
        st.warning(f'No se pudo transcribir el audio: {st.session_state.voice_error}')
    if st.session_state.get('voice_text'):
        st.caption('Lo dictado ya se procesó. Si se entendió mal, corrígelo abajo y pulsa «Procesar texto».')
    st.text_area('Texto dictado o escrito', key='voice_text', height=90,
                 placeholder='Cuando tiene gasolina el tanque arranca el auto / El auto arranca porque tiene gasolina / ¿gira el motor al dar contacto?')
    clase_auto = _clasificar_voz(st.session_state.get('voice_text', ''))
    st.caption(f'Clasificación automática: {clase_auto}')
    st.radio('Tipo', ['Automático', 'Regla', 'Hecho', 'Pregunta'], horizontal=True, key='voice_type')
    st.button('Procesar texto', key='voice_process', on_click=_guardar_voz)
    if st.session_state.get('voice_understood'):
        u = st.session_state.voice_understood
        st.info(f"Entendí: {st.session_state.get('voice_class', u['tipo']).upper()} · {u['canonico']} · confianza {u['confianza']:.2f}")
        for aviso in st.session_state.get('voice_notices', []): st.warning(aviso)
    if st.session_state.get('voice_needs_confirm'):
        st.button('Confirmar y agregar', key='voice_confirm', on_click=lambda: _guardar_voz(True))
    st.button('Deshacer lo último', key='voice_undo_btn', disabled=not st.session_state.get('voice_undo'),
              on_click=_deshacer_voz)
    if st.session_state.get('voice_feedback'):
        st.success(st.session_state.voice_feedback)
    if st.session_state.get('voice_tree'):
        st.code(st.session_state.voice_tree, language=None)
    if st.session_state.pop('voice_pending', False) and st.session_state.get('voice_speak'):
        decir(st.session_state.voice_speak)
