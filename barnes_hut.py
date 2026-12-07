"""
Force-directed con la optimización de J. Barnes y P. Hut (1986).

La física es la de Fruchterman-Reingold (1991), pero la repulsión entre
todos los pares, que cuesta O(n^2), se aproxima con un quadtree:

  1. Se construye un quadtree con los vértices; cada celda guarda cuántos
     vértices contiene (su "masa") y su centro de masa.          O(n log n)
  2. Para cada vértice se recorre el árbol desde la raíz. Si una celda de
     lado s está a distancia d de su centro de masa y s / d < theta, toda la
     celda se trata como un solo cuerpo de masa M en su centro de masa:
         f_r = M * k^2 / d
     si no, se baja a sus cuatro hijos.                    O(log n) por vértice

Resultado: O(n log n) por iteración en lugar de O(n^2).
"""

import math
from typing import List, Optional, Tuple

from grafo import Grafo
from fruchterman_reingold import LayoutFuerzasBase

PROFUNDIDAD_MAXIMA = 32


class CeldaQuadtree:
    __slots__ = ("cx", "cy", "mitad", "masa", "com_x", "com_y", "hijos", "cuerpos")

    def __init__(self, cx: float, cy: float, mitad: float):
        self.cx = cx            # centro geométrico de la celda
        self.cy = cy
        self.mitad = mitad      # mitad del lado de la celda
        self.masa = 0           # número de vértices dentro
        self.com_x = 0.0        # centro de masa
        self.com_y = 0.0
        self.hijos: Optional[List["CeldaQuadtree"]] = None
        self.cuerpos: List[int] = []  # índices de vértices (sólo en hojas)


class Quadtree:
    def __init__(self, pos_x: List[float], pos_y: List[float]):
        self.pos_x = pos_x
        self.pos_y = pos_y
        n = len(pos_x)
        if n == 0:
            self.raiz = CeldaQuadtree(0.0, 0.0, 1.0)
            return

        min_x, max_x = min(pos_x), max(pos_x)
        min_y, max_y = min(pos_y), max(pos_y)
        mitad = max(max_x - min_x, max_y - min_y) / 2.0 + 1e-6
        self.raiz = CeldaQuadtree((min_x + max_x) / 2.0, (min_y + max_y) / 2.0, mitad)

        for i in range(n):
            self._insertar(self.raiz, i, 0)
        self._calcular_masas(self.raiz)

    def _cuadrante(self, celda: CeldaQuadtree, i: int) -> int:
        q = 0
        if self.pos_x[i] >= celda.cx:
            q += 1
        if self.pos_y[i] >= celda.cy:
            q += 2
        return q

    def _subdividir(self, celda: CeldaQuadtree) -> None:
        h = celda.mitad / 2.0
        cx, cy = celda.cx, celda.cy
        celda.hijos = [
            CeldaQuadtree(cx - h, cy - h, h),  # 0: izquierda-arriba
            CeldaQuadtree(cx + h, cy - h, h),  # 1: derecha-arriba
            CeldaQuadtree(cx - h, cy + h, h),  # 2: izquierda-abajo
            CeldaQuadtree(cx + h, cy + h, h),  # 3: derecha-abajo
        ]

    def _insertar(self, celda: CeldaQuadtree, i: int, profundidad: int) -> None:
        while True:
            if celda.hijos is None:
                # Hoja vacía, o ya no se puede subdividir (vértices encimados)
                if not celda.cuerpos or profundidad >= PROFUNDIDAD_MAXIMA:
                    celda.cuerpos.append(i)
                    return
                # Hoja ocupada: se subdivide y se baja el cuerpo que ya estaba
                self._subdividir(celda)
                anteriores = celda.cuerpos
                celda.cuerpos = []
                for j in anteriores:
                    self._insertar(celda.hijos[self._cuadrante(celda, j)], j, profundidad + 1)
            celda = celda.hijos[self._cuadrante(celda, i)]
            profundidad += 1

    def _calcular_masas(self, celda: CeldaQuadtree) -> None:
        """Post-orden: masa y centro de masa de cada celda."""
        if celda.hijos is None:
            m = len(celda.cuerpos)
            if m:
                celda.masa = m
                celda.com_x = sum(self.pos_x[j] for j in celda.cuerpos) / m
                celda.com_y = sum(self.pos_y[j] for j in celda.cuerpos) / m
            return
        masa = 0
        sx = sy = 0.0
        for h in celda.hijos:
            self._calcular_masas(h)
            if h.masa:
                masa += h.masa
                sx += h.com_x * h.masa
                sy += h.com_y * h.masa
        celda.masa = masa
        if masa:
            celda.com_x = sx / masa
            celda.com_y = sy / masa

    def rectangulos(self) -> List[Tuple[float, float, float]]:
        """(cx, cy, mitad) de cada celda no vacía, para dibujar el árbol."""
        res: List[Tuple[float, float, float]] = []
        pila = [self.raiz]
        while pila:
            c = pila.pop()
            if c.masa == 0:
                continue
            res.append((c.cx, c.cy, c.mitad))
            if c.hijos is not None:
                pila.extend(c.hijos)
        return res


class LayoutBarnesHut(LayoutFuerzasBase):
    """Fruchterman-Reingold con repulsión aproximada por Barnes-Hut, O(n log n)."""

    nombre_algoritmo = "Barnes-Hut (1986)"
    complejidad = "O(n log n)"

    def __init__(self, grafo: Grafo, theta: float = 0.8, **kwargs):
        self.theta = theta
        self.quadtree: Optional[Quadtree] = None
        self.interacciones_ultima_iteracion = 0
        super().__init__(grafo, **kwargs)

    def calcular_repulsion(self, disp_x: List[float], disp_y: List[float]) -> None:
        pos_x, pos_y = self.pos_x, self.pos_y
        self.quadtree = arbol = Quadtree(pos_x, pos_y)
        raiz = arbol.raiz
        k2 = self.k2
        theta2 = self.theta * self.theta
        rnd = self.random.uniform
        interacciones = 0

        for i in range(self.n):
            xi, yi = pos_x[i], pos_y[i]
            fx = 0.0
            fy = 0.0
            pila = [raiz]
            while pila:
                c = pila.pop()
                if c.masa == 0:
                    continue
                if c.hijos is None:
                    # Hoja: interacción exacta con cada cuerpo
                    for j in c.cuerpos:
                        if j == i:
                            continue
                        dx = xi - pos_x[j]
                        dy = yi - pos_y[j]
                        d2 = dx * dx + dy * dy
                        if d2 < 1e-12:
                            dx = rnd(-0.1, 0.1)
                            dy = rnd(-0.1, 0.1)
                            d2 = dx * dx + dy * dy + 1e-12
                        f = k2 / d2
                        fx += dx * f
                        fy += dy * f
                        interacciones += 1
                    continue

                dx = xi - c.com_x
                dy = yi - c.com_y
                d2 = dx * dx + dy * dy
                lado = 2.0 * c.mitad
                # Criterio de apertura: s / d < theta  <=>  s^2 < theta^2 * d^2
                if lado * lado < theta2 * d2:
                    f = c.masa * k2 / d2
                    fx += dx * f
                    fy += dy * f
                    interacciones += 1
                else:
                    pila.extend(c.hijos)

            disp_x[i] += fx
            disp_y[i] += fy

        self.interacciones_ultima_iteracion = interacciones
