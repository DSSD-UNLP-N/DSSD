"""Catálogo de tipos de recurso: copia fija del de la API Nacional (nacional/app/seed.py).

La app no llama a la API Nacional: solo Bonita lo hace. Por eso el catálogo con el que el Coordinador arma los lotes
vive acá. Si un código dejara de existir allá, la Nacional lo rechaza cuando Bonita valida las ofertas.
"""

TIPOS_RECURSO = [
    {"codigo": c, "nombre": n, "categoria": cat, "unidad": u, "certificacion_requerida": cert}
    for c, n, cat, u, cert in [
        ("PARAMEDICO", "Paramédico", "PERSONAL", "personas", "SALUD_PREHOSP"),
        ("AMBULANCIA", "Ambulancia", "VEHICULO", "unidades", "SALUD_PREHOSP"),
        ("RESCATISTA_ACUATICO", "Rescatista acuático", "PERSONAL", "personas", "RESCATE_ACUATICO"),
        ("BOTE_RESCATE", "Bote de rescate", "VEHICULO", "unidades", "RESCATE_ACUATICO"),
        ("BRIGADISTA_FORESTAL", "Brigadista forestal", "PERSONAL", "personas", "INCENDIO_FORESTAL"),
        ("AUTOBOMBA", "Autobomba", "VEHICULO", "unidades", "INCENDIO_FORESTAL"),
        ("RESCATISTA_URBANO", "Rescatista urbano", "PERSONAL", "personas", "RESCATE_URBANO"),
        ("GENERADOR", "Generador eléctrico", "EQUIPAMIENTO", "unidades", None),
        ("RACION_ALIMENTO", "Ración de alimento", "INSUMO", "raciones", None),
        ("AGUA_POTABLE", "Agua potable", "INSUMO", "litros", None),
        ("FRAZADA", "Frazada", "INSUMO", "unidades", None),
    ]
]


def tipo_recurso(codigo: str) -> dict | None:
    return next((t for t in TIPOS_RECURSO if t["codigo"] == codigo), None)
