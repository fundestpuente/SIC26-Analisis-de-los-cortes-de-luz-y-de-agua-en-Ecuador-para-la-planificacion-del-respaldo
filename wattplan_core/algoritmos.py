"""
Algoritmos implementados a mano (Capítulos 4, 5 y 6 del curso).

* ``merge_sort``      -> ordenamiento por mezcla, O(n log n), estable.
* ``quick_sort``      -> ordenamiento rápido, O(n log n) en promedio.
* ``insertion_sort``  -> ordenamiento por inserción, O(n^2); útil para comparar.
* ``busqueda_binaria_bloque`` -> encuentra el bloque tarifario de un consumo.
* ``mochila_01``      -> programación dinámica para el problema de la mochila.
* ``seleccion_voraz`` -> algoritmo voraz (greedy) para el mismo problema.

Se usan en la app en lugar de ``sorted()`` para demostrar los métodos
vistos en clase. En ``tests/test_algoritmos.py`` se comprueba que dan
el mismo resultado que las funciones de Python.
"""

from __future__ import annotations

from typing import Any, Callable, Sequence

Clave = Callable[[Any], Any]


def _identidad(x: Any) -> Any:
    return x


# ---------------------------------------------------------------------------
# Ordenamiento
# ---------------------------------------------------------------------------
def merge_sort(datos: Sequence, clave: Clave = _identidad, descendente: bool = False) -> list:
    """Ordena por mezcla sin modificar la lista original (estable)."""
    elementos = list(datos)
    if len(elementos) <= 1:
        return elementos

    mitad = len(elementos) // 2
    izquierda = merge_sort(elementos[:mitad], clave, descendente)
    derecha = merge_sort(elementos[mitad:], clave, descendente)

    resultado = []
    i = j = 0
    while i < len(izquierda) and j < len(derecha):
        a, b = clave(izquierda[i]), clave(derecha[j])
        # Para mantener la estabilidad, en empate gana el de la izquierda.
        toma_izquierda = (a >= b) if descendente else (a <= b)
        if toma_izquierda:
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1
    resultado.extend(izquierda[i:])
    resultado.extend(derecha[j:])
    return resultado


def quick_sort(datos: Sequence, clave: Clave = _identidad, descendente: bool = False) -> list:
    """Ordenamiento rápido con pivote central (versión funcional)."""
    elementos = list(datos)
    if len(elementos) <= 1:
        return elementos
    pivote = clave(elementos[len(elementos) // 2])
    menores = [x for x in elementos if clave(x) < pivote]
    iguales = [x for x in elementos if clave(x) == pivote]
    mayores = [x for x in elementos if clave(x) > pivote]
    if descendente:
        return quick_sort(mayores, clave, True) + iguales + quick_sort(menores, clave, True)
    return quick_sort(menores, clave) + iguales + quick_sort(mayores, clave)


def insertion_sort(datos: Sequence, clave: Clave = _identidad, descendente: bool = False) -> list:
    """Ordenamiento por inserción (simple, pero lento con listas grandes)."""
    elementos = list(datos)
    for i in range(1, len(elementos)):
        actual = elementos[i]
        k = clave(actual)
        j = i - 1
        while j >= 0 and ((clave(elementos[j]) < k) if descendente else (clave(elementos[j]) > k)):
            elementos[j + 1] = elementos[j]
            j -= 1
        elementos[j + 1] = actual
    return elementos


# ---------------------------------------------------------------------------
# Búsqueda
# ---------------------------------------------------------------------------
def busqueda_binaria_bloque(limites_inferiores: Sequence[float], valor: float) -> int:
    """Índice del último bloque cuyo límite inferior es <= ``valor``.

    ``limites_inferiores`` debe estar ordenado de menor a mayor.
    Ej.: límites [0, 50, 100] y valor 75 -> índice 1.
    """
    if not limites_inferiores:
        raise ValueError("No hay bloques para buscar.")
    bajo, alto = 0, len(limites_inferiores) - 1
    respuesta = 0
    while bajo <= alto:
        medio = (bajo + alto) // 2
        if limites_inferiores[medio] <= valor:
            respuesta = medio
            bajo = medio + 1
        else:
            alto = medio - 1
    return respuesta


# ---------------------------------------------------------------------------
# Resolución de problemas: la mochila (Capítulo 6)
# ---------------------------------------------------------------------------
def mochila_01(pesos: Sequence[float], valores: Sequence[float], capacidad: float,
               resolucion: float = 5.0) -> tuple[float, list[int]]:
    """Problema de la mochila 0/1 por programación dinámica.

    Elige qué elementos llevar para obtener el mayor valor posible sin
    pasar la capacidad. Aquí: qué aparatos conectar sin agotar la batería.

    Los pesos (Wh) se redondean hacia arriba a múltiplos de ``resolucion``
    para que la tabla no sea gigante; así nunca se excede la capacidad real.

    Devuelve (valor_total, índices_elegidos).
    """
    if len(pesos) != len(valores):
        raise ValueError("pesos y valores deben tener el mismo tamaño")
    if capacidad <= 0 or not pesos:
        return 0.0, []

    import math

    cap = int(capacidad // resolucion)
    w = [int(math.ceil(p / resolucion)) for p in pesos]
    n = len(pesos)

    # tabla[i][c] = mejor valor usando los primeros i elementos con capacidad c
    tabla = [[0.0] * (cap + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wi, vi = w[i - 1], valores[i - 1]
        fila_ant, fila = tabla[i - 1], tabla[i]
        for c in range(cap + 1):
            fila[c] = fila_ant[c]
            if wi <= c and fila_ant[c - wi] + vi > fila[c]:
                fila[c] = fila_ant[c - wi] + vi

    # Reconstrucción de la solución (camino de regreso en la tabla)
    elegidos = []
    c = cap
    for i in range(n, 0, -1):
        if tabla[i][c] != tabla[i - 1][c]:
            elegidos.append(i - 1)
            c -= w[i - 1]
    elegidos.reverse()
    return tabla[n][cap], elegidos


def seleccion_voraz(pesos: Sequence[float], valores: Sequence[float], capacidad: float) -> tuple[float, list[int]]:
    """Algoritmo voraz: toma primero lo que más valor da por cada Wh.

    Es rápido pero no siempre encuentra la mejor combinación; por eso la
    app lo compara con la programación dinámica.
    """
    indices = list(range(len(pesos)))
    densidad = lambda i: valores[i] / pesos[i] if pesos[i] > 0 else float("inf")  # noqa: E731
    orden = merge_sort(indices, clave=densidad, descendente=True)
    usado, total, elegidos = 0.0, 0.0, []
    for i in orden:
        if usado + pesos[i] <= capacidad:
            usado += pesos[i]
            total += valores[i]
            elegidos.append(i)
    return total, sorted(elegidos)
