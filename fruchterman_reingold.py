"""
Disposición de grafos por equilibrio de fuerzas (force-directed).

Algoritmo de T. M. J. Fruchterman y E. M. Reingold (1991),
"Graph Drawing by Force-directed Placement".

Cada iteración:
  1. Repulsión entre TODOS los pares de vértices:  f_r(d) = k^2 / d   -> O(n^2)
  2. Atracción entre vértices adyacentes:          f_a(d) = d^2 / k   -> O(m)
  3. Cada vértice se desplaza en la dirección de su fuerza neta, limitado
     por la "temperatura" t, que se enfría en cada iteración.
  4. Los vértices se mantienen dentro del marco W x L.

con k = C * sqrt(área / n), la distancia ideal entre vértices.
"""

import math
import time
import random
from typing import Dict, List, Set, Tuple, Union

from grafo import Grafo

NodoID = Union[int, str]


class LayoutFuerzasBase:
    """
    Estado y física comunes a Fruchterman-Reingold y a Barnes-Hut.
    Las subclases sólo cambian cómo se calcula la repulsión.
    """

    nombre_algoritmo = "Force-directed"
    complejidad = ""

    def __init__(
        self,
        grafo: Grafo,
        max_iteraciones: int = 500,
        c: float = 1.0,
        lado_por_nodo: float = 10.0,
        gravedad: float = 0.3,
        factor_marco: float = 3.0,
        semilla: Union[int, None] = None,
    ):
        self.grafo = grafo
        self.max_iteraciones = max_iteraciones
        self.gravedad = gravedad
        self.factor_marco = factor_marco
        self.random = random.Random(semilla)

        # Indexación numérica de vértices
        self.ids: List[NodoID] = list(grafo.nodos.keys())
        self.n: int = len(self.ids)
        id_a_idx: Dict[NodoID, int] = {nid: i for i, nid in enumerate(self.ids)}

        self.aristas_idx: List[Tuple[int, int]] = []
        vistas: Set[Tuple[int, int]] = set()
        for arista in grafo.obtener_todas_las_aristas():
            u = id_a_idx[arista.fuente.id]
            v = id_a_idx[arista.destino.id]
            par = (u, v) if u < v else (v, u)
            if u != v and par not in vistas:
                vistas.add(par)
                self.aristas_idx.append(par)
        self.m: int = len(self.aristas_idx)

        # Marco W x L (cuadrado) y distancia ideal k = C * sqrt(área / n)
        self.ancho: float = lado_por_nodo * math.sqrt(max(self.n, 1))
        self.alto: float = self.ancho
        area = self.ancho * self.alto
        self.k: float = c * math.sqrt(area / max(self.n, 1))
        self.k2: float = self.k * self.k

        # Temperatura inicial: una décima parte del ancho del marco (como en el artículo)
        self.t_inicial: float = self.ancho / 10.0
        self.t_minima: float = self.k * 0.01

        self.pos_x: List[float] = [0.0] * self.n
        self.pos_y: List[float] = [0.0] * self.n
        self.temperatura: float = self.t_inicial
        self.iteracion_actual: int = 0
        self.ms_ultima_iteracion: float = 0.0
        self.reiniciar()

    # ------------------------------------------------------------------
    def reiniciar(self) -> None:
        """Coloca los vértices en posiciones aleatorias dentro del marco."""
        mx, my = self.ancho / 2.0, self.alto / 2.0
        r = self.random
        self.pos_x = [r.uniform(-mx, mx) for _ in range(self.n)]
        self.pos_y = [r.uniform(-my, my) for _ in range(self.n)]
        self.temperatura = self.t_inicial
        self.iteracion_actual = 0

    def terminado(self) -> bool:
        return self.iteracion_actual >= self.max_iteraciones

    def enfriar(self) -> None:
        """Enfriamiento lineal de t_inicial hasta t_minima."""
        progreso = self.iteracion_actual / max(self.max_iteraciones, 1)
        self.temperatura = max(self.t_minima, self.t_inicial * (1.0 - progreso))

    # ------------------------------------------------------------------
    def calcular_repulsion(self, disp_x: List[float], disp_y: List[float]) -> None:
        raise NotImplementedError

    def calcular_atraccion(self, disp_x: List[float], disp_y: List[float]) -> None:
        """f_a(d) = d^2 / k sobre cada arista: O(m)."""
        pos_x, pos_y = self.pos_x, self.pos_y
        k = self.k
        for u, v in self.aristas_idx:
            dx = pos_x[u] - pos_x[v]
            dy = pos_y[u] - pos_y[v]
            d = math.sqrt(dx * dx + dy * dy)
            if d < 1e-9:
                continue
            # (dx/d) * (d^2/k) = dx * d / k
            f = d / k
            fx = dx * f
            fy = dy * f
            disp_x[u] -= fx
            disp_y[u] -= fy
            disp_x[v] += fx
            disp_y[v] += fy

    def calcular_gravedad(self, disp_x: List[float], disp_y: List[float]) -> None:
        g = self.gravedad
        for i in range(self.n):
            disp_x[i] -= g * self.pos_x[i]
            disp_y[i] -= g * self.pos_y[i]

    def paso(self) -> bool:
        """Ejecuta una iteración. Devuelve False si ya había terminado."""
        if self.n == 0 or self.terminado():
            return False

        inicio = time.perf_counter()

        n = self.n
        disp_x = [0.0] * n
        disp_y = [0.0] * n

        self.calcular_repulsion(disp_x, disp_y)
        self.calcular_atraccion(disp_x, disp_y)
        if self.gravedad:
            self.calcular_gravedad(disp_x, disp_y)

        # Desplazamiento limitado por la temperatura y confinado al marco
        t = self.temperatura
        mx = self.ancho / 2.0 * self.factor_marco
        my = self.alto / 2.0 * self.factor_marco
        pos_x, pos_y = self.pos_x, self.pos_y
        for i in range(n):
            dx, dy = disp_x[i], disp_y[i]
            d = math.sqrt(dx * dx + dy * dy)
            if d > 1e-12:
                escala = min(d, t) / d
                x = pos_x[i] + dx * escala
                y = pos_y[i] + dy * escala
                pos_x[i] = -mx if x < -mx else (mx if x > mx else x)
                pos_y[i] = -my if y < -my else (my if y > my else y)

        self.iteracion_actual += 1
        self.enfriar()
        self.ms_ultima_iteracion = (time.perf_counter() - inicio) * 1000.0
        return True


class LayoutFruchtermanReingold(LayoutFuerzasBase):
    """Fruchterman-Reingold clásico: repulsión exacta entre todos los pares, O(n^2)."""

    nombre_algoritmo = "Fruchterman-Reingold (1991)"
    complejidad = "O(n^2)"

    def calcular_repulsion(self, disp_x: List[float], disp_y: List[float]) -> None:
        """f_r(d) = k^2 / d para cada par {u, v}: n(n-1)/2 pares."""
        n = self.n
        pos_x, pos_y = self.pos_x, self.pos_y
        k2 = self.k2
        rnd = self.random.uniform
        for u in range(n - 1):
            ux, uy = pos_x[u], pos_y[u]
            acc_x = 0.0
            acc_y = 0.0
            for v in range(u + 1, n):
                dx = ux - pos_x[v]
                dy = uy - pos_y[v]
                d2 = dx * dx + dy * dy
                if d2 < 1e-12:
                    # Vértices encimados: empujón aleatorio pequeño
                    dx = rnd(-0.1, 0.1)
                    dy = rnd(-0.1, 0.1)
                    d2 = dx * dx + dy * dy + 1e-12
                # (dx/d) * (k^2/d) = dx * k^2 / d^2
                f = k2 / d2
                fx = dx * f
                fy = dy * f
                acc_x += fx
                acc_y += fy
                disp_x[v] -= fx
                disp_y[v] -= fy
            disp_x[u] += acc_x
            disp_y[u] += acc_y
