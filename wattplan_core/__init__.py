"""Núcleo de WattPlan: modelos, algoritmos, cálculos y análisis de datos.

Este paquete no depende de la interfaz web, así que se puede usar desde la
consola (``python cli.py``) o desde las pruebas (``pytest``).
"""

from .modelos import Aparato, Hogar, TarifaEscalonada, crear_calculadora_costo  # noqa: F401

__version__ = "1.0.0"
