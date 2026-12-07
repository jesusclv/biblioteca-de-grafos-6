# Proyecto 6 · Disposición de grafos (parte II)

Visualización en **pygame** de la disposición de grafos mediante dos algoritmos *force-directed*:

| Algoritmo | Archivo | Costo por iteración |
|---|---|---|
| Fruchterman y Reingold (1991) | `fruchterman_reingold.py` | O(n²) |
| Force-directed con la optimización de Barnes y Hut (1986) | `barnes_hut.py` | O(n log n) |

Los grafos se generan con la biblioteca de los proyectos anteriores (`grafo.py`, `generadores.py`): seis modelos, cada uno con 100 y 500 nodos.

## Ejecución

Requisitos: Python 3 y pygame (o pygame-ce).

```
pip install pygame-ce
python main.py
```

1. Elige el algoritmo (1 = Fruchterman-Reingold, 2 = Barnes-Hut).
2. Elige uno de los 12 grafos, o 13 para ejecutarlos todos en secuencia.
3. La ventana abre **en pausa** para que puedas empezar a grabar; presiona ESPACIO.

| Tecla | Acción |
|---|---|
| ESPACIO | Iniciar / pausar (al terminar, reinicia la simulación) |
| R | Reiniciar con posiciones aleatorias |
| Q | Mostrar / ocultar el quadtree (sólo Barnes-Hut) |
| S | Guardar captura |
| ESC | Volver al menú |

Al terminar las iteraciones la captura se guarda sola en `capturas/fruchterman_reingold/` o `capturas/barnes_hut/`.

Para regenerar las 24 capturas sin intervención: `python main.py --capturas`.

## Algoritmos

### Fruchterman-Reingold (1991) · O(n²)

Con `k = C·√(área / n)` como distancia ideal entre vértices, en cada iteración:

1. **Repulsión** entre todos los pares de vértices: `f_r(d) = k² / d` (n(n−1)/2 pares, O(n²)).
2. **Atracción** entre los extremos de cada arista: `f_a(d) = d² / k` (O(m)).
3. Cada vértice se mueve en la dirección de su fuerza neta, con un desplazamiento máximo igual a la **temperatura** `t`, que empieza en `W/10` y se enfría linealmente.
4. Los vértices se mantienen dentro de un marco.

Además de lo anterior, se aplica una **gravedad suave** hacia el centro (`−0.3·posición`) y un marco tres veces mayor que el área ideal. Sin ellas, los vértices aislados (frecuentes en Gilbert y Erdős-Rényi) se iban a las paredes y las mallas grandes quedaban aplastadas contra el borde. Ambos valores son parámetros (`gravedad`, `factor_marco`) de `LayoutFuerzasBase`.

### Barnes-Hut (1986) · O(n log n)

Usa la misma física, pero aproxima la repulsión con un **quadtree**:

1. En cada iteración se construye un quadtree con los vértices. Cada celda guarda su número de vértices (masa) y su centro de masa.
2. Para cada vértice se recorre el árbol desde la raíz. Si una celda de lado `s` está a distancia `d` de su centro de masa y `s / d < θ` (θ = 0.8), la celda entera se trata como un solo cuerpo: `f_r = M·k² / d`. Si no, se baja a sus cuatro hijos.

El HUD muestra cuántas interacciones se calcularon contra las n(n−1) de la versión exacta. Con 500 nodos son alrededor de 25 000 contra 249 500, y el tiempo por iteración baja a entre la mitad y un tercio (unos 4 a 6 ms contra 12 a 13 ms en las pruebas).

## Estructura

```
grafo.py                  Clases Nodo, Arista, Grafo (proyectos anteriores)
generadores.py            Modelos de generación (proyectos anteriores)
fruchterman_reingold.py   LayoutFuerzasBase y LayoutFruchtermanReingold
barnes_hut.py             Quadtree y LayoutBarnesHut
visualizador.py           Ventana de pygame y animación
main.py                   Menú y generación de capturas
capturas/                 24 capturas (2 algoritmos × 6 modelos × 2 tamaños)
```

## Capturas y videos

### Fruchterman-Reingold · O(n²)

| Modelo | 100 nodos | 500 nodos | Video |
|---|---|---|---|
| Malla | ![](capturas/fruchterman_reingold/Malla_100.png) | ![](capturas/fruchterman_reingold/Malla_500.png) | [100](LINK) · [500](LINK) |
| Erdős-Rényi | ![](capturas/fruchterman_reingold/ErdosRenyi_100.png) | ![](capturas/fruchterman_reingold/ErdosRenyi_500.png) | [100](LINK) · [500](LINK) |
| Gilbert | ![](capturas/fruchterman_reingold/Gilbert_100.png) | ![](capturas/fruchterman_reingold/Gilbert_500.png) | [100](LINK) · [500](LINK) |
| Geográfico | ![](capturas/fruchterman_reingold/Geografico_100.png) | ![](capturas/fruchterman_reingold/Geografico_500.png) | [100](LINK) · [500](LINK) |
| Barabási-Albert | ![](capturas/fruchterman_reingold/BarabasiAlbert_100.png) | ![](capturas/fruchterman_reingold/BarabasiAlbert_500.png) | [100](LINK) · [500](LINK) |
| Dorogovtsev-Mendes | ![](capturas/fruchterman_reingold/DorogovtsevMendes_100.png) | ![](capturas/fruchterman_reingold/DorogovtsevMendes_500.png) | [100](LINK) · [500](LINK) |

### Barnes-Hut · O(n log n)

| Modelo | 100 nodos | 500 nodos | Video |
|---|---|---|---|
| Malla | ![](capturas/barnes_hut/Malla_100.png) | ![](capturas/barnes_hut/Malla_500.png) | [100](LINK) · [500](LINK) |
| Erdős-Rényi | ![](capturas/barnes_hut/ErdosRenyi_100.png) | ![](capturas/barnes_hut/ErdosRenyi_500.png) | [100](LINK) · [500](LINK) |
| Gilbert | ![](capturas/barnes_hut/Gilbert_100.png) | ![](capturas/barnes_hut/Gilbert_500.png) | [100](LINK) · [500](LINK) |
| Geográfico | ![](capturas/barnes_hut/Geografico_100.png) | ![](capturas/barnes_hut/Geografico_500.png) | [100](LINK) · [500](LINK) |
| Barabási-Albert | ![](capturas/barnes_hut/BarabasiAlbert_100.png) | ![](capturas/barnes_hut/BarabasiAlbert_500.png) | [100](LINK) · [500](LINK) |
| Dorogovtsev-Mendes | ![](capturas/barnes_hut/DorogovtsevMendes_100.png) | ![](capturas/barnes_hut/DorogovtsevMendes_500.png) | [100](LINK) · [500](LINK) |

## Referencias

- T. M. J. Fruchterman y E. M. Reingold. *Graph Drawing by Force-directed Placement*. Software: Practice and Experience, 21(11), 1991.
- J. Barnes y P. Hut. *A hierarchical O(N log N) force-calculation algorithm*. Nature, 324, 1986.
