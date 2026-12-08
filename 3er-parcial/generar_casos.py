# Genera bases/caso_dc_*.txt: casos de detective para el «modo caso» (el jugador es el comisionado Jim Gordon).
# Cada caso tiene sospechosos (hipótesis), rasgos de cada sospechoso y pistas que el jugador debe
# deducir leyendo el informe policial. Las reglas se escriben encadenadas:
#     pista  →  rasgo del culpable  →  se descarta a quien no encaja
# La «escena» dice qué pasó en realidad (sirve para calificar) y hay un informe por dificultad.
# Uso:  python generar_casos.py
import os
import sys

DIFICULTADES = ['fácil', 'medio', 'difícil', 'extremo']

CASOS = [
    {
        'archivo': 'caso_dc_1_gotham',
        'titulo': '¿quién atacó la Galería de Arte de Gotham?',
        'sujeto': 'el culpable',
        'sospechosos': {
            'el Guasón': ['toxinas', 'payaso', 'risa'],
            'el Pingüino': ['armas', 'animal'],
            'el Espantapájaros': ['toxinas', 'mascara', 'genio'],
            'Hiedra Venenosa': ['toxinas', 'plantas', 'mujer'],
            'el Acertijo': ['acertijos', 'genio'],
        },
        'solucion': 'el Guasón',
        # rasgo: frase (con el sujeto delante)
        'rasgos': {
            'toxinas': 'usa toxinas',
            'payaso': 'tiene aspecto de payaso',
            'risa': 'usa gas de la risa',
            'armas': 'usa armas de fuego',
            'animal': 'tiene temática animal',
            'mascara': 'usa máscara',
            'genio': 'es un genio científico',
            'plantas': 'controla las plantas',
            'mujer': 'es mujer',
            'acertijos': 'deja acertijos',
        },
        # pista: (rasgo que revela, ¿pasó en realidad?)
        'pistas': {
            'las víctimas tienen veneno en la sangre': ('toxinas', True),
            'las víctimas quedaron riendo': ('risa', True),
            'los testigos vieron una cara pintada de blanco': ('payaso', True),
            'los testigos vieron una máscara': ('mascara', False),
            'hay enredaderas en la escena': ('plantas', False),
            'hay casquillos de bala en la escena': ('armas', False),
            'hay un acertijo escrito en la pared': ('acertijos', False),
            'la alarma fue desactivada con un aparato sofisticado': ('genio', False),
            'las cámaras grabaron a una mujer': ('mujer', False),
            'hay plumas negras en la escena': ('animal', False),
            'el forense encontró restos de gas en el aire': ('toxinas', True),
        },
    },
    {
        'archivo': 'caso_dc_2_metropolis',
        'titulo': '¿qué héroe salvó el vuelo 107 sobre Metrópolis?',
        'sujeto': 'el héroe',
        'sospechosos': {
            'Superman': ['vuela', 'capa', 'krypton', 'velocidad', 'rayos', 'periodista'],
            'Flash': ['velocidad'],
            'la Mujer Maravilla': ['vuela', 'mujer'],
            'Shazam': ['vuela', 'capa', 'magia', 'velocidad', 'amarillo'],
            'el Detective Marciano': ['vuela', 'capa', 'forma', 'verde'],
        },
        'solucion': 'Superman',
        'rasgos': {
            'vuela': 'puede volar',
            'capa': 'usa capa',
            'krypton': 'viene de Krypton',
            'velocidad': 'tiene súper velocidad',
            'rayos': 'dispara rayos de energía',
            'periodista': 'trabaja como periodista',
            'mujer': 'es mujer',
            'magia': 'se transforma con una palabra mágica',
            'amarillo': 'viste de amarillo',
            'forma': 'puede cambiar de forma',
            'verde': 'tiene la piel verde',
        },
        'pistas': {
            'el héroe atrapó el avión en el aire': ('vuela', True),
            'los testigos vieron una capa': ('capa', True),
            'la kriptonita lo debilitó': ('krypton', True),
            'cayó un rayo del cielo despejado': ('magia', False),
            'las cámaras grabaron a una mujer': ('mujer', False),
            'los testigos vieron que cambió de forma': ('forma', False),
            'el héroe llegó en un destello de velocidad': ('velocidad', True),
            'sus ojos lanzaron rayos de calor': ('rayos', True),
            'el traje tenía un rayo dorado en el pecho': ('amarillo', False),
            'el reportero Clark Kent desapareció justo antes': ('periodista', True),
            'los testigos vieron piel verde': ('verde', False),
        },
    },
    {
        'archivo': 'caso_dc_3_linterna',
        'titulo': '¿qué Linterna Verde aterrizó junto a la base aérea?',
        'sujeto': 'el linterna',
        'sospechosos': {
            'Hal Jordan': ['mascara', 'militar', 'piloto'],
            'John Stewart': ['militar', 'arquitecto', 'detroit'],
            'Guy Gardner': ['pelorojo', 'arrogante'],
            'Kyle Rayner': ['mascara', 'dibujante'],
            'Jessica Cruz': ['mascara', 'mujer'],
        },
        'solucion': 'John Stewart',
        'rasgos': {
            'mascara': 'usa máscara',
            'militar': 'es militar',
            'piloto': 'es piloto de pruebas',
            'arquitecto': 'es arquitecto',
            'detroit': 'es de Detroit',
            'pelorojo': 'tiene el pelo rojo',
            'arrogante': 'es arrogante',
            'dibujante': 'es dibujante',
            'mujer': 'es mujer',
        },
        'pistas': {
            'su rostro quedó cubierto en las fotos': ('mascara', False),
            'el linterna saludó como soldado': ('militar', True),
            'el linterna llevaba una chaqueta de la Marina': ('militar', True),
            'los testigos vieron pelo rojo': ('pelorojo', False),
            'las cámaras grabaron a una mujer': ('mujer', False),
            'el linterna llevaba planos de un edificio': ('arquitecto', True),
            'sus construcciones parecían edificios exactos': ('arquitecto', True),
            'el linterna llegó en un avión de pruebas': ('piloto', False),
            'el linterna dejó un dibujo firmado': ('dibujante', False),
            'el linterna insultó a los soldados': ('arrogante', False),
            'el linterna hablaba con acento de Detroit': ('detroit', True),
        },
    },
]

# informes policiales por dificultad: se leen de bases/informes/<archivo>.txt si existen
# (secciones «[fácil]», «[medio]», «[difícil]», «[extremo]»; una línea por párrafo)
INFORMES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bases', 'informes')


def negar_frase(frase):
    # «hay enredaderas …» -> «no hay enredaderas …»; «el linterna saludó …» -> «el linterna no saludó …»
    for suj in ('el culpable ', 'el héroe ', 'el linterna ', 'las víctimas ', 'los testigos ', 'las cámaras ',
                'la alarma ', 'el forense ', 'la kriptonita ', 'sus ojos ', 'el traje ', 'el reportero Clark Kent ',
                'su rostro ', 'sus construcciones ', 'el linterna '):
        if frase.startswith(suj):
            return suj + 'no ' + frase[len(suj):]
    return 'no ' + frase


def informes(archivo):
    ruta = os.path.join(INFORMES, archivo + '.txt')
    if not os.path.exists(ruta):
        return {}
    out, actual = {}, None
    with open(ruta, encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            if linea.startswith('[') and linea.endswith(']'):
                actual = linea[1:-1].strip().lower()
                out[actual] = []
            elif linea and actual:
                out[actual].append(linea)
    return out


def generar(caso):
    s = caso['sujeto']
    sosp = caso['sospechosos']
    nombres = list(sosp)
    hip = {n: f'{s} es {n}' for n in nombres}
    L = [f'# Base de conocimientos · Caso DC: {caso["titulo"]}',
         '# El jugador es el comisionado Jim Gordon: lee el informe y contesta las preguntas.',
         '# Sospechosos a evaluar (hipótesis):']
    L += [f'#   h{i + 1}: {hip[n]}' for i, n in enumerate(nombres)]
    L += ['', '# Pistas → rasgos del culpable']
    for p, (r, _) in caso['pistas'].items():
        L.append(f'Si {p}, {s} {caso["rasgos"][r]}')
        L.append(f'Si {negar_frase(p)}, {negar_frase(s + " " + caso["rasgos"][r])}')
    L += ['', '# Rasgos → sospechosos descartados']
    for r, frase in caso['rasgos'].items():
        con = [n for n in nombres if r in sosp[n]]
        sin = [n for n in nombres if r not in sosp[n]]
        for n in con:
            L.append(f'Si {negar_frase(s + " " + frase)}, {negar_frase(hip[n])}')
        for n in sin:
            L.append(f'Si {s} {frase}, {negar_frase(hip[n])}')
    L += ['', '# Uno de ellos fue', ' o '.join(hip[n] for n in nombres).capitalize()]
    sol = nombres.index(caso['solucion']) + 1
    L += ['', '# Modo caso: el informe se muestra al jugador; la escena y la solución sirven para calificar',
          f'# Solución: h{sol}']
    L += [f'# Escena: {p if v else negar_frase(p)}' for p, (_, v) in caso['pistas'].items()]
    for dif, parrafos in informes(caso['archivo']).items():
        L += [f'# Informe {dif}: {x}' for x in parrafos]
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bases')
    for caso in CASOS:
        # comprobación: cada rasgo de la solución debe coincidir con la escena
        for p, (r, v) in caso['pistas'].items():
            if (r in caso['sospechosos'][caso['solucion']]) != v:
                sys.exit(f'{caso["archivo"]}: la pista «{p}» no concuerda con {caso["solucion"]}')
        with open(os.path.join(carpeta, caso['archivo'] + '.txt'), 'w', encoding='utf-8') as f:
            f.write(generar(caso))
        print('escrito', caso['archivo'], '·', len(caso['pistas']), 'pistas ·', len(caso['sospechosos']), 'sospechosos')
