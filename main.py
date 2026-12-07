"""
Proyecto 6 - Disposición de grafos, parte II.

Visualización en pygame de:
  1. Fruchterman-Reingold (1991)             O(n^2)      por iteración
  2. Force-directed con Barnes-Hut (1986)    O(n log n)  por iteración

Uso:
  python main.py              menú interactivo
  python main.py --capturas   genera las 24 capturas sin intervención
"""

import math
import os
import sys
from typing import Callable, List, Tuple

from barnes_hut import LayoutBarnesHut
from fruchterman_reingold import LayoutFruchtermanReingold
from generadores import GeneradorGrafos
from grafo import Grafo
from visualizador import visualizar_layout

ALGORITMOS = [
    ("Fruchterman-Reingold (1991) - O(n^2)", LayoutFruchtermanReingold, "fruchterman_reingold"),
    ("Barnes-Hut (1986) - O(n log n)", LayoutBarnesHut, "barnes_hut"),
]


def construir_catalogo() -> List[Tuple[str, Callable[[], Grafo]]]:
    """6 modelos de generación x 2 tamaños (100 y 500 nodos)."""
    tamanos = [(100, (10, 10)), (500, (25, 20))]
    catalogo: List[Tuple[str, Callable[[], Grafo]]] = []
    for n, (filas, cols) in tamanos:
        catalogo.extend([
            (f"Malla_{n}", lambda f=filas, c=cols: GeneradorGrafos.malla(f, c)),
            (f"ErdosRenyi_{n}", lambda tam=n: GeneradorGrafos.erdos_renyi(tam, tam * 3)),
            (f"Gilbert_{n}", lambda tam=n: GeneradorGrafos.gilbert(tam, 6.0 / tam)),
            (
                f"Geografico_{n}",
                lambda tam=n: GeneradorGrafos.geografico(tam, math.sqrt(10 / (math.pi * tam))),
            ),
            (f"BarabasiAlbert_{n}", lambda tam=n: GeneradorGrafos.barabasi_albert(tam, 3)),
            (f"DorogovtsevMendes_{n}", lambda tam=n: GeneradorGrafos.dorogovtsev_mendes(tam)),
        ])
    return catalogo


def ejecutar(clase_layout, carpeta: str, nombre: str, constructor, auto: bool = False) -> None:
    print(f"\n[Cargando] {nombre}...")
    grafo = constructor()
    layout = clase_layout(grafo)
    visualizar_layout(layout, nombre, os.path.join("capturas", carpeta), auto=auto)


def generar_todas_las_capturas() -> None:
    catalogo = construir_catalogo()
    for _, clase, carpeta in ALGORITMOS:
        for nombre, constructor in catalogo:
            ejecutar(clase, carpeta, nombre, constructor, auto=True)
    print("\nCapturas guardadas en la carpeta 'capturas'.")


def elegir_algoritmo():
    while True:
        print("\n" + "=" * 62)
        print(" PROYECTO 6 - DISPOSICIÓN DE GRAFOS (PARTE II) EN PYGAME")
        print("=" * 62)
        for idx, (titulo, _, _) in enumerate(ALGORITMOS, start=1):
            print(f"  {idx}. {titulo}")
        print("  0. Salir")
        print("=" * 62)
        opcion = input("Selecciona el algoritmo: ").strip()
        if opcion == "0":
            return None
        if opcion.isdigit() and 1 <= int(opcion) <= len(ALGORITMOS):
            return ALGORITMOS[int(opcion) - 1]
        print("[Aviso] Opción inválida.")


def menu_grafos(titulo: str, clase, carpeta: str) -> None:
    catalogo = construir_catalogo()
    opcion_todos = len(catalogo) + 1
    while True:
        print("\n" + "-" * 62)
        print(f" {titulo}")
        print("-" * 62)
        for idx, (nombre, _) in enumerate(catalogo, start=1):
            print(f"  {idx:2d}. {nombre}")
        print(f"  {opcion_todos:2d}. Ejecutar todos en secuencia")
        print("   0. Volver")
        print("-" * 62)
        opcion = input("Selecciona el grafo a visualizar: ").strip()
        if opcion == "0":
            return
        if opcion == str(opcion_todos):
            for nombre, constructor in catalogo:
                ejecutar(clase, carpeta, nombre, constructor)
        elif opcion.isdigit() and 1 <= int(opcion) <= len(catalogo):
            nombre, constructor = catalogo[int(opcion) - 1]
            ejecutar(clase, carpeta, nombre, constructor)
        else:
            print(f"[Aviso] Opción inválida. Ingresa un número entre 0 y {opcion_todos}.")


def main() -> None:
    if "--capturas" in sys.argv:
        generar_todas_las_capturas()
        return
    while True:
        eleccion = elegir_algoritmo()
        if eleccion is None:
            print("Programa finalizado.")
            break
        menu_grafos(*eleccion)


if __name__ == "__main__":
    main()
