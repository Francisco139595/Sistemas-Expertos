# Sistemas Expertos · Motor de inferencia

Motor de inferencia de lógica proposicional en español con Streamlit.

| Carpeta | Contenido | README |
|---|---|---|
| [2do-parcial](2do-parcial/README.md) | Motor de inferencia, árbol semántico e hipótesis | [README](2do-parcial/README.md) |
| [3er-parcial](3er-parcial/README.md) | Encadenamiento hacia adelante y hacia atrás e interfaz de voz | [README](3er-parcial/README.md) |

## Cómo correrlo

Crear el entorno en la raíz:

```sh
python -m venv .venv
.venv/bin/pip install -r 3er-parcial/requirements.txt
```

Después, entrar a `3er-parcial` y ejecutar:

```sh
cd 3er-parcial
../.venv/bin/streamlit run app.py
```

Hay que ejecutarlo desde esa carpeta para que Streamlit lea `.streamlit/config.toml`.
