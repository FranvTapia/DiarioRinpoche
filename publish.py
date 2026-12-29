#!/usr/bin/env python3
"""Valida editions/AAAA-MM-DD.json y la registra en editions.json.

Uso: python3 publish.py AAAA-MM-DD
"""
import datetime, json, pathlib, re, sys

MAX_DIAS = 10              # antigüedad máxima de una noticia o de la última novedad de un aviso
MAX_PALABRAS = 20          # por oración en inglés
LIMITES = {'important': (1, 5), 'chile': (0, 5), 'world': (0, 5)}
TIB = re.compile(r'[\u0F40-\u0FBC]')
MESES = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
         'August', 'September', 'October', 'November', 'December']

def cifras(t):
    """Números del texto; un mes escrito en inglés cuenta como su número."""
    n = set(re.findall(r'\d+', t.replace(',', '')))
    return n | {str(i) for i, m in enumerate(MESES, 1) if re.search(rf'\b{m}\b', t)}

# Reglas de TIBETAN_GUIDE.md: la forma de estas partículas depende de la letra final anterior.
GRUPOS = [
    ({'གི': 'གང', 'ཀྱི': 'དབས', 'གྱི': 'ནམརལ'}, 'genitivo'),
    ({'གིས': 'གང', 'ཀྱིས': 'དབས', 'གྱིས': 'ནམརལ'}, 'agente'),
    ({'ཅེས': 'གདབ', 'ཞེས': 'ངནམརལས'}, 'cita'),
    ({'ཅིག': 'གདབ', 'ཞིག': 'ངནམརལ', 'ཤིག': 'ས'}, 'artículo'),
    ({'ཏུ': 'གབ', 'དུ': 'ངདནམརལ', 'སུ': 'ས'}, 'lugar'),
]

def letra_final(silaba):
    """Consonante final de una sílaba, o None si termina en vocal."""
    pilas = re.findall(r'[\u0F40-\u0F6C][\u0F71-\u0F84\u0F90-\u0FBC]*', silaba)
    if len(pilas) > 1 and pilas[-1] in 'གངདནབམརལས':
        return pilas[-1]
    return None

def errores_tibetano(t):
    e = []
    for tramo in re.findall(r'[\u0F40-\u0FBC་]+', t):
        s = [x for x in tramo.split('་') if x]
        for a, b in zip(s, s[1:]):
            f = letra_final(a)
            for formas, nombre in GRUPOS:
                if f and b in formas and f not in formas[b]:
                    bien = next((k for k, v in formas.items() if f in v), '?')
                    e.append(f'{nombre}: "{a}་{b}" debería ser "{a}་{bien}"')
    if re.search('ང།', t):
        e.append('falta el tsheg entre ང y །')
    if re.search('[^་།\\s]ག།', t) or re.search('་ག།', t):
        e.append('no se escribe །  después de ག')
    for m in re.findall(r'(?:ཡིན|ཡོད)།', t):
        e.append(f'cierre en primera persona: "{m}" (usa རེད, ཡོད་རེད o ཡོད་པ་རེད)')
    return e

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    fecha = sys.argv[1]
    hoy = datetime.date.fromisoformat(fecha)
    raiz = pathlib.Path(__file__).resolve().parent
    e = json.loads((raiz / 'editions' / f'{fecha}.json').read_text(encoding='utf-8'))
    fallas = []
    if e.get('date') != fecha:
        fallas.append('"date" no coincide con el nombre del archivo')
    if set(e) != {'date', *LIMITES}:
        fallas.append('las claves deben ser: date, important, chile, world')

    for sec, (mn, mx) in LIMITES.items():
        items = e.get(sec, [])
        if not mn <= len(items) <= mx:
            fallas.append(f'{sec}: debe tener entre {mn} y {mx} noticias')
        for i, s in enumerate(items, 1):
            d = f'{sec} {i}'
            extra = set(s) - {'title', 'text', 'do', 'date', 'ongoing', 'sources'}
            if extra:
                fallas.append(f'{d}: claves desconocidas {sorted(extra)}')
            try:
                dias = (hoy - datetime.date.fromisoformat(s['date'])).days
                if dias < 0:
                    fallas.append(f'{d}: fecha futura')
                elif dias > MAX_DIAS:
                    fallas.append(f'{d}: tiene {dias} días, máximo {MAX_DIAS}')
            except (KeyError, ValueError):
                fallas.append(f'{d}: falta "date" (AAAA-MM-DD)')
            if sec == 'important' and 'do' not in s:
                fallas.append(f'{d}: falta "do" (qué hacer)')
            fuentes = s.get('sources') or []
            if not fuentes or any(not x.get('name') or not re.match(r'https?://', x.get('url', '')) for x in fuentes):
                fallas.append(f'{d}: faltan fuentes con nombre y enlace')
            for campo in ('title', 'text', 'do'):
                if campo == 'do' and campo not in s:
                    continue
                par = s.get(campo) or {}
                ing, tib = par.get('en', '').strip(), par.get('bo', '').strip()
                if not ing or not tib:
                    fallas.append(f'{d}.{campo}: falta inglés o tibetano')
                    continue
                if not TIB.search(tib):
                    fallas.append(f'{d}.{campo}: "bo" no está en tibetano')
                if re.search(r'[༠-༩]', tib):
                    fallas.append(f'{d}.{campo}: usa cifras 0-9 en el tibetano')
                fallas += [f'{d}.{campo}: {x}' for x in errores_tibetano(tib)]
                # Una cifra que está en tibetano y no en inglés suele ser un error de traducción.
                if cifras(tib) - cifras(ing):
                    fallas.append(f'{d}.{campo}: cifras en tibetano que no están en inglés: {sorted(cifras(tib) - cifras(ing))}')
                for o in re.split(r'(?<=[.!?])\s+', ing):
                    if len(o.split()) > MAX_PALABRAS:
                        fallas.append(f'{d}.{campo}: oración de {len(o.split())} palabras, máximo {MAX_PALABRAS}: "{o[:60]}..."')
    if fallas:
        sys.exit('No se registró la edición:\n- ' + '\n- '.join(fallas))

    indice = raiz / 'editions.json'
    previas = json.loads(indice.read_text(encoding='utf-8')) if indice.exists() else []
    todas = sorted({*previas, fecha}, reverse=True)
    indice.write_text(json.dumps(todas, indent=1) + '\n', encoding='utf-8')
    print(f'Edición {fecha} registrada. Total: {len(todas)}')

main()
