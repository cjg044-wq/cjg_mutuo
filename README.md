# cjg_mutuo

Skill para generar contratos de mutuo (préstamo de dinero entre particulares) en PDF con el formato del estudio.

- `SKILL.md`: instrucciones de la skill (qué datos pedir, validaciones y cómo generar).
- `scripts/generar_mutuo.py`: genera el PDF a partir de un JSON.
- `ejemplos/datos_ejemplo.json`: estructura de datos de ejemplo, con datos ficticios.

```bash
pip install reportlab
python3 scripts/generar_mutuo.py ejemplos/datos_ejemplo.json Contrato_Mutuo_Ejemplo.pdf
```
