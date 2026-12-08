# Genera bases/personajes_dc.txt: base de conocimientos tipo Akinator con personajes de DC Comics.
# Cada personaje se escribe como una regla  «Si rasgo y no rasgo y … entonces es <personaje>»
# con TODAS las características (las que tiene y las que no), así el modo Akinator con
# mundo cerrado puede descartar personajes con cualquier respuesta.
# Los rasgos marcados con «?» son dudosos (dependen de la versión del personaje): no se escriben
# en su regla, así una respuesta en cualquier sentido no lo descarta.
# Uso:  python generar_dc.py
import os
import sys

RASGOS = {
    'villano': 'es un villano',
    'mujer': 'es mujer',
    'poderes': 'tiene superpoderes',
    'vuela': 'puede volar',
    'capa': 'usa capa',
    'mascara': 'usa máscara',
    'casco': 'usa casco',
    'armadura': 'usa armadura',
    'sombrero': 'usa sombrero',
    'lentes': 'usa lentes',
    'gotham': 'vive en Gotham',
    'metropolis': 'vive en Metrópolis',
    'liga': 'es miembro de la Liga de la Justicia',
    'jsa': 'es miembro de la Sociedad de la Justicia',
    'titanes': 'es miembro de los Jóvenes Titanes',
    'batfam': 'pertenece a la familia de Batman',
    'escuadron': 'ha estado en el Escuadrón Suicida',
    'linternas': 'pertenece a una tropa de Linternas',
    'anillo': 'usa un anillo de poder',
    'companero': 'fue compañero juvenil de un héroe',
    'gobierno': 'trabaja para el gobierno',
    'militar': 'es militar',
    'policia': 'trabaja como policía',
    'periodista': 'trabaja como periodista',
    'rico': 'es millonario',
    'genio': 'es un genio científico',
    'marcial': 'es experto en artes marciales',
    'asesino': 'es un asesino a sueldo',
    'armas': 'usa armas de fuego',
    'flechas': 'dispara flechas',
    'espada': 'pelea con espada',
    'latigo': 'usa látigo',
    'bumeran': 'lanza bumeranes',
    'fuerza': 'tiene súper fuerza',
    'velocidad': 'tiene súper velocidad',
    'rayos': 'dispara rayos de energía',
    'telepatia': 'tiene telepatía',
    'sonico': 'tiene un grito sónico',
    'forma': 'puede cambiar de forma',
    'estirar': 'puede estirar su cuerpo',
    'tamano': 'puede cambiar de tamaño',
    'magia': 'usa magia',
    'palabra': 'se transforma con una palabra mágica',
    'hielo': 'controla el hielo',
    'fuego': 'controla el fuego',
    'plantas': 'controla las plantas',
    'electricidad': 'controla la electricidad',
    'tierra': 'controla la tierra',
    'toxinas': 'usa toxinas',
    'kriptonita': 'usa kriptonita',
    'tiempo': 'viaja en el tiempo',
    'agua': 'respira bajo el agua',
    'alas': 'tiene alas',
    'inmortal': 'es inmortal',
    'fantasma': 'es un fantasma',
    'demonio': 'es un demonio',
    'divino': 'es de origen divino',
    'alien': 'es extraterrestre',
    'artificial': 'es un ser artificial',
    'animal': 'es un animal',
    'monstruo': 'tiene apariencia monstruosa',
    'cara': 'tiene la cara desfigurada',
    'tematica': 'tiene temática animal',
    'payaso': 'tiene aspecto de payaso',
    'krypton': 'viene de Krypton',
    'apokolips': 'viene de Apokolips',
    'themyscira': 'viene de Themyscira',
    'atlantida': 'viene de Atlántida',
    'britanico': 'es británico',
    'joven': 'es adolescente',
    'calvo': 'es calvo',
    'pelirrojo': 'tiene el pelo rojo',
    'rubio': 'tiene el pelo rubio',
    'rojo': 'viste de rojo',
    'azul': 'viste de azul',
    'verde': 'viste de verde',
    'negro': 'viste de negro',
    'morado': 'viste de morado',
    'amarillo': 'viste de amarillo',
}

# personaje: rasgos que SÍ tiene  (?rasgo = dudoso, no se escribe en la regla)
PERSONAJES = '''
Superman: poderes vuela capa metropolis liga alien krypton fuerza velocidad rayos azul rojo periodista ?lentes
Batman: capa mascara gotham liga batfam rico marcial tematica negro ?genio ?gris
la Mujer Maravilla: mujer poderes vuela liga divino themyscira fuerza inmortal rojo azul ?espada ?armadura
Flash: poderes velocidad mascara liga rojo policia tiempo ?genio ?amarillo
Linterna Verde Hal Jordan: poderes vuela mascara liga anillo linternas verde militar
Linterna Verde John Stewart: poderes vuela liga anillo linternas verde militar ?negro
Guy Gardner: poderes vuela liga anillo linternas verde pelirrojo ?negro
Kyle Rayner: poderes vuela mascara liga anillo linternas verde ?negro
Jessica Cruz: mujer poderes vuela mascara liga anillo linternas verde ?negro
Simon Baz: poderes vuela mascara liga anillo linternas verde armas ?negro
Alan Scott: poderes vuela capa jsa anillo magia verde rojo ?morado
Aquaman: poderes liga atlantida agua fuerza telepatia rubio verde ?amarillo ?espada
Mera: mujer poderes atlantida agua fuerza pelirrojo verde ?liga
el Detective Marciano: poderes vuela capa liga alien forma telepatia fuerza azul ?policia ?rojo
Flecha Verde: mascara liga rico flechas rubio verde ?marcial
Canario Negro: mujer liga sonico marcial rubio negro ?jsa ?mascara
Cyborg: poderes liga titanes artificial fuerza rayos armadura ?genio ?azul
Shazam: poderes vuela capa liga fuerza velocidad palabra joven rojo amarillo ?electricidad
Supergirl: mujer poderes vuela capa alien krypton fuerza velocidad rayos rubio joven azul rojo ?liga ?titanes
Power Girl: mujer poderes vuela capa alien krypton fuerza velocidad rayos rubio jsa ?liga ?rojo ?azul
Superboy: poderes fuerza titanes joven artificial negro ?vuela ?alien ?krypton ?rayos ?metropolis
Krypto: animal poderes vuela capa alien krypton fuerza velocidad rojo ?rayos ?metropolis
Nightwing: mascara gotham batfam titanes marcial companero negro azul ?liga
Robin Damian Wayne: mascara capa gotham batfam titanes marcial companero joven rico espada rojo verde ?amarillo
Red Hood: casco gotham batfam armas marcial companero rojo negro ?villano ?mascara
Red Robin: mascara capa gotham batfam titanes marcial companero joven rojo negro ?genio
Batgirl: mujer mascara capa gotham batfam marcial pelirrojo ?genio ?negro ?amarillo ?morado
Batwoman: mujer mascara capa gotham batfam militar rico pelirrojo rojo negro
Alfred Pennyworth: gotham batfam britanico ?militar ?negro ?calvo
el Comisionado Gordon: gotham policia lentes ?pelirrojo
Lucius Fox: gotham genio ?rico ?lentes
la Cazadora: mujer mascara gotham batfam flechas marcial morado ?capa
Cassandra Cain: mujer mascara gotham batfam marcial joven negro ?capa
Spoiler: mujer mascara capa gotham batfam rubio joven morado ?companero
Ace el Bati-sabueso: animal gotham batfam mascara ?capa
el Guasón: villano gotham payaso toxinas morado verde ?armas
Harley Quinn: villano mujer gotham payaso escuadron marcial rubio rojo negro ?mascara
Gatúbela: mujer gotham mascara marcial latigo tematica negro ?villano
el Pingüino: villano gotham rico tematica armas sombrero negro ?calvo
el Acertijo: villano gotham genio verde ?mascara ?sombrero
Dos Caras: villano gotham armas cara ?monstruo ?negro
el Espantapájaros: villano gotham mascara genio toxinas ?sombrero
Hiedra Venenosa: villano mujer poderes gotham plantas toxinas pelirrojo verde
el Señor Frío: villano gotham hielo genio armadura casco calvo azul
Bane: villano gotham fuerza mascara marcial ?poderes ?genio ?toxinas ?negro ?escuadron
Ra's al Ghul: villano inmortal marcial rico espada verde ?genio
Talia al Ghul: villano mujer marcial rico ?espada ?asesino ?negro
Killer Croc: villano poderes gotham monstruo fuerza tematica escuadron ?agua
Clayface: villano poderes gotham forma monstruo fuerza tamano
el Hombre Murciélago: villano poderes gotham monstruo tematica alas genio
el Sombrerero Loco: villano gotham genio sombrero
Deadshot: villano asesino armas mascara escuadron rojo ?militar
Deathstroke: villano poderes asesino armas mascara marcial militar espada ?escuadron
Máscara Negra: villano gotham mascara cara rico armas negro
Hush: villano gotham genio mascara rico ?armas
Luciérnaga: villano gotham fuego armadura casco ?vuela ?armas
Victor Zsasz: villano gotham asesino calvo ?marcial
Lady Shiva: mujer marcial asesino ?villano ?negro
Lex Luthor: villano metropolis rico genio calvo ?armadura ?morado ?verde ?kriptonita
Lois Lane: mujer metropolis periodista
Jimmy Olsen: metropolis periodista pelirrojo ?joven ?lentes
Perry White: metropolis periodista
Brainiac: villano alien artificial genio calvo verde ?telepatia
Doomsday: villano poderes alien monstruo fuerza inmortal ?velocidad ?artificial
el General Zod: villano poderes vuela alien krypton fuerza velocidad rayos militar negro
Bizarro: villano poderes vuela capa fuerza artificial monstruo azul rojo ?metropolis ?rayos
Metallo: villano artificial kriptonita fuerza ?metropolis ?poderes
Parásito: villano poderes monstruo morado ?metropolis
Darkseid: villano poderes alien divino apokolips inmortal fuerza rayos ?monstruo ?calvo
Mongul: villano poderes alien monstruo fuerza ?armadura
Livewire: villano mujer poderes metropolis electricidad ?vuela
Mxyzptlk: villano poderes magia inmortal sombrero ?alien ?morado
Steel: metropolis genio armadura casco capa ?vuela ?fuerza ?liga
Cheetah: villano mujer poderes tematica monstruo fuerza velocidad amarillo
Ares: villano poderes divino inmortal armadura casco fuerza espada
Circe: villano mujer poderes magia inmortal ?divino ?morado
Giganta: villano mujer poderes tamano fuerza pelirrojo ?genio
Steve Trevor: militar gobierno armas rubio
Donna Troy: mujer poderes vuela themyscira titanes fuerza companero negro ?liga ?inmortal
Wonder Girl Cassie Sandsmark: mujer poderes vuela divino fuerza joven rubio titanes companero rojo
Hipólita: mujer themyscira inmortal armadura espada ?divino ?fuerza ?poderes
Wally West: poderes velocidad mascara titanes liga companero pelirrojo rojo tiempo ?amarillo
Jay Garrick: poderes velocidad casco sombrero jsa rojo ?azul
Impulso: poderes velocidad mascara titanes joven tiempo ?rojo ?companero
el Capitán Frío: villano hielo armas ?azul
el Flash Reverso: villano poderes velocidad mascara tiempo genio amarillo ?rojo
Gorila Grodd: villano animal telepatia genio fuerza ?monstruo ?escuadron
Ola de Calor: villano fuego armas
Zoom: villano poderes velocidad mascara negro ?tiempo
el Capitán Bumerán: villano bumeran escuadron ?azul
Sinestro: villano poderes vuela alien anillo linternas amarillo negro
Atrocitus: villano poderes vuela alien anillo linternas monstruo rojo
Larfleeze: villano poderes alien anillo linternas monstruo ?vuela
Kilowog: poderes vuela alien anillo linternas monstruo fuerza verde
Star Sapphire: mujer poderes vuela anillo linternas rico morado ?villano
Manta Negra: villano agua casco armadura rayos negro ?armas
el Amo del Océano: villano atlantida agua casco ?magia ?verde ?morado
Raven: mujer poderes magia titanes capa joven azul ?demonio ?telepatia
Starfire: mujer poderes vuela alien titanes fuerza rayos pelirrojo morado
Chico Bestia: poderes forma titanes joven verde ?tematica ?morado
Terra: mujer poderes tierra titanes rubio joven ?villano ?vuela
Aqualad: poderes atlantida agua titanes joven companero electricidad
Blue Beetle Jaime Reyes: poderes vuela armadura titanes joven azul ?alien ?liga
Trigon: villano poderes demonio magia inmortal monstruo ?rojo
Hawkman: vuela alas casco liga jsa tematica ?inmortal ?verde ?amarillo
Hawkgirl: mujer vuela alas casco liga jsa tematica pelirrojo ?alien ?amarillo
Atom: poderes tamano genio liga mascara azul rojo
Zatanna: mujer magia liga sombrero negro
Hombre Plástico: poderes forma estirar liga rojo ?lentes
el Hombre Elástico: poderes estirar ?liga ?morado
Firestorm: poderes vuela fuego liga joven rayos rojo amarillo ?genio
Vixen: mujer poderes liga tematica ?amarillo
Booster Gold: vuela tiempo liga rubio amarillo azul ?armadura ?rico
Blue Beetle Ted Kord: genio rico liga mascara azul
la Pregunta: mascara sombrero ?marcial ?azul
Rayo Negro: poderes electricidad liga ?azul ?negro ?mascara
Tornado Rojo: poderes vuela artificial liga jsa rojo capa amarillo
el Doctor Destino: poderes magia vuela casco capa jsa amarillo azul ?liga
el Espectro: poderes divino fantasma inmortal magia capa verde jsa
Deadman: poderes fantasma rojo ?mascara ?liga
John Constantine: magia britanico ?liga
Etrigan: poderes demonio monstruo fuego magia inmortal ?amarillo
la Cosa del Pantano: poderes monstruo plantas fuerza verde ?inmortal ?liga
el Extraño Fantasma: poderes magia inmortal sombrero capa ?divino
Señor Terrífico: genio mascara jsa marcial ?negro ?rico
Stargirl: mujer vuela jsa rubio joven azul ?companero
Wildcat: jsa marcial tematica mascara negro
Big Barda: mujer poderes divino apokolips fuerza armadura casco liga
Mister Miracle: divino apokolips mascara capa rojo verde amarillo ?liga ?poderes
Orion: poderes divino apokolips fuerza casco ?vuela ?liga ?azul
Steppenwolf: villano poderes divino apokolips armadura casco fuerza ?inmortal
Lobo: poderes alien inmortal fuerza asesino negro ?villano
el Capitán Átomo: poderes vuela rayos militar liga ?rojo
Amazo: villano poderes vuela artificial fuerza velocidad ?verde
Despero: villano poderes alien telepatia monstruo ?rojo
Vandal Savage: villano inmortal genio ?rico ?espada
Amanda Waller: mujer escuadron gobierno ?villano
Rick Flag: militar gobierno armas escuadron
Katana: mujer escuadron marcial espada mascara ?magia
Enchantress: mujer poderes magia escuadron ?villano ?verde
el Diablo: poderes fuego escuadron
King Shark: villano poderes animal monstruo fuerza agua escuadron
Peacemaker: armas casco escuadron militar ?villano ?azul
el Anti-Monitor: villano poderes alien monstruo inmortal rayos ?armadura
Starro: villano alien animal telepatia monstruo
'''


def leer():
    perfiles = []
    for linea in PERSONAJES.strip().splitlines():
        nombre, rasgos = linea.split(':', 1)
        si, dudas = set(), set()
        for r in rasgos.split():
            k = r.lstrip('?')
            if k not in RASGOS:
                if r.startswith('?'):
                    continue  # duda sobre algo que no es rasgo de la base: se ignora
                sys.exit(f'rasgo desconocido «{r}» en {nombre}')
            (dudas if r.startswith('?') else si).add(k)
        perfiles.append((nombre.strip(), si, dudas))
    return perfiles


def revisar(perfiles):
    # dos personajes se distinguen si hay un rasgo seguro en ambos que uno tiene y el otro no
    problemas = []
    for i, (n1, s1, d1) in enumerate(perfiles):
        for n2, s2, d2 in perfiles[i + 1:]:
            if not ((s1 ^ s2) - d1 - d2):
                problemas.append(f'{n1} ~ {n2}')
    return problemas


def regla(nombre, si, dudas):
    partes = [RASGOS[k] for k in RASGOS if k in si] + ['no ' + RASGOS[k] for k in RASGOS if k not in si and k not in dudas]
    return 'Si ' + ' y '.join(partes) + ' entonces es ' + nombre


if __name__ == '__main__':
    perfiles = leer()
    malos = revisar(perfiles)
    if malos:
        sys.exit('no se distinguen: ' + ', '.join(malos))
    sin_uso = [k for k in RASGOS if not any(k in s for _, s, _ in perfiles)]
    if sin_uso:
        sys.exit('rasgos sin usar: ' + ', '.join(sin_uso))
    lineas = ['# Base de conocimientos · Akinator de personajes de DC Comics',
              f'# {len(perfiles)} personajes · {len(RASGOS)} características',
              '# Cada regla es el perfil completo de un personaje (lo que tiene y lo que no).',
              '# Usar en la pestaña Akinator con «mundo cerrado» activado.',
              '# Generado con generar_dc.py (edita ahí la lista y vuelve a correrlo).', '']
    lineas += [regla(*p) for p in perfiles]
    destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bases', 'personajes_dc.txt')
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lineas) + '\n')
    print(f'{len(perfiles)} personajes, {len(RASGOS)} características → {destino}')
