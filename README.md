# Daily News · ཉིན་རེའི་གསར་འགྱུར།

Diario de noticias en inglés sencillo y tibetano, sin farándula ni entretención. Lo redacta una IA (Claude) a partir de las fuentes enlazadas en cada noticia, y se actualiza cada mañana.

## Cómo está organizado

- `editions/AAAA-MM-DD.json`: una edición, con tres secciones: `important`, `chile` y `world`.
- `editions.json`: lista de ediciones. La actualiza `publish.py`; no se edita a mano.
- `GLOSSARY.md`: palabras tibetanas acordadas. **Las correcciones del lector van aquí.**
- `TIBETAN_GUIDE.md`: reglas de tibetano que la tarea lee antes de traducir.
- `publish.py`: revisa una edición, incluidas varias reglas del tibetano, y la registra.
- `index.html`, `style.css`, `app.js`: el sitio. GitHub Pages lo sirve desde la raíz de `main`.

## Formato de una noticia

```json
{
  "title": {"en": "...", "bo": "..."},
  "text": {"en": "...", "bo": "..."},
  "do": {"en": "...", "bo": "..."},
  "date": "AAAA-MM-DD",
  "ongoing": true,
  "sources": [{"name": "...", "url": "https://..."}]
}
```

`do` (qué hacer) es obligatorio en `important` y opcional en el resto. `date` es la fecha de la noticia, y no puede tener más de 10 días. `ongoing` marca un aviso anterior que sigue vigente; en ese caso `date` es la fecha de su última novedad.

Para publicar: `python3 publish.py AAAA-MM-DD`, commit y push a `main`.

La tipografía Noto Serif Tibetan se distribuye bajo la SIL Open Font License 1.1.
