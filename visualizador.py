import os
from typing import Tuple

import pygame

from barnes_hut import LayoutBarnesHut
from fruchterman_reingold import LayoutFuerzasBase

# Paleta de colores
COLOR_FONDO = (15, 23, 42)
COLOR_HUD = (30, 41, 59)
COLOR_BORDE_HUD = (51, 65, 85)
COLOR_ARISTA = (71, 85, 105)
COLOR_NODO_FR = (56, 189, 248)
COLOR_NODO_BH = (244, 114, 182)
COLOR_BORDE_NODO = (241, 245, 249)
COLOR_QUADTREE = (52, 211, 153)
COLOR_TEXTO = (241, 245, 249)
COLOR_TEXTO_SEC = (148, 163, 184)
COLOR_VERDE = (74, 222, 128)
COLOR_AMBAR = (251, 191, 36)


def _limites(layout: LayoutFuerzasBase) -> Tuple[float, float, float, float]:
    if layout.n == 0:
        return -1.0, 1.0, -1.0, 1.0
    return min(layout.pos_x), max(layout.pos_x), min(layout.pos_y), max(layout.pos_y)


def visualizar_layout(
    layout: LayoutFuerzasBase,
    nombre_grafo: str,
    carpeta_capturas: str,
    ancho: int = 1100,
    alto: int = 780,
    fps: int = 60,
    auto: bool = False,
) -> None:
    """
    Abre una ventana de pygame y anima la disposición del grafo.

    Controles:
      ESPACIO : iniciar / pausar (empieza en pausa para preparar la grabación)
      R       : reiniciar con posiciones aleatorias
      Q       : mostrar / ocultar el quadtree (sólo Barnes-Hut)
      S       : guardar captura PNG
      ESC     : volver al menú

    Con auto=True la simulación arranca sola, guarda la captura final y cierra.
    """
    os.makedirs(carpeta_capturas, exist_ok=True)
    ruta_png = os.path.join(carpeta_capturas, f"{nombre_grafo}.png")
    es_bh = isinstance(layout, LayoutBarnesHut)
    color_nodo = COLOR_NODO_BH if es_bh else COLOR_NODO_FR

    pygame.init()
    try:
        pantalla = pygame.display.set_mode((ancho, alto))
        pygame.display.set_caption(f"{layout.nombre_algoritmo} - {nombre_grafo}")
        reloj = pygame.time.Clock()
        fuente_titulo = pygame.font.SysFont(None, 28)
        fuente_info = pygame.font.SysFont(None, 22)

        alto_hud = 80
        margen = 40
        ancho_util = ancho - 2 * margen
        alto_util = alto - alto_hud - 2 * margen
        radio_nodo = 5 if layout.n <= 150 else 3

        cam = list(_limites(layout))
        en_ejecucion = auto
        mostrar_quadtree = False
        captura_guardada = False
        mensaje = ""
        corriendo = True

        while corriendo:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    corriendo = False
                elif evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        corriendo = False
                    elif evento.key == pygame.K_SPACE:
                        if layout.terminado():
                            layout.reiniciar()
                            cam = list(_limites(layout))
                            captura_guardada = False
                            mensaje = ""
                            en_ejecucion = True
                        else:
                            en_ejecucion = not en_ejecucion
                    elif evento.key == pygame.K_r:
                        layout.reiniciar()
                        cam = list(_limites(layout))
                        en_ejecucion = False
                        captura_guardada = False
                        mensaje = "Reiniciado (ESPACIO para iniciar)"
                    elif evento.key == pygame.K_q and es_bh:
                        mostrar_quadtree = not mostrar_quadtree
                    elif evento.key == pygame.K_s:
                        pygame.image.save(pantalla, ruta_png)
                        mensaje = f"Captura guardada: {ruta_png}"

            if en_ejecucion and not layout.terminado():
                layout.paso()

            # Cámara suavizada que sigue la caja envolvente del grafo
            objetivo = _limites(layout)
            for idx in range(4):
                cam[idx] += (objetivo[idx] - cam[idx]) * 0.2
            rango_x = max(cam[1] - cam[0], 1e-4)
            rango_y = max(cam[3] - cam[2], 1e-4)
            escala = min(ancho_util / rango_x, alto_util / rango_y)
            centro_x = (cam[0] + cam[1]) * 0.5
            centro_y = (cam[2] + cam[3]) * 0.5
            pan_x = ancho * 0.5
            pan_y = alto_hud + (alto - alto_hud) * 0.5

            def a_pantalla(x: float, y: float) -> Tuple[int, int]:
                return int(pan_x + (x - centro_x) * escala), int(pan_y + (y - centro_y) * escala)

            coords = [a_pantalla(layout.pos_x[i], layout.pos_y[i]) for i in range(layout.n)]

            pantalla.fill(COLOR_FONDO)

            if es_bh and mostrar_quadtree and layout.quadtree is not None:
                for cx, cy, mitad in layout.quadtree.rectangulos():
                    x0, y0 = a_pantalla(cx - mitad, cy - mitad)
                    lado = max(1, int(2 * mitad * escala))
                    pygame.draw.rect(pantalla, COLOR_QUADTREE, (x0, y0, lado, lado), 1)

            for u, v in layout.aristas_idx:
                pygame.draw.line(pantalla, COLOR_ARISTA, coords[u], coords[v], 1)
            for c in coords:
                pygame.draw.circle(pantalla, color_nodo, c, radio_nodo)
                if radio_nodo >= 5:
                    pygame.draw.circle(pantalla, COLOR_BORDE_NODO, c, radio_nodo, 1)

            # HUD
            pygame.draw.rect(pantalla, COLOR_HUD, (0, 0, ancho, alto_hud))
            pygame.draw.line(pantalla, COLOR_BORDE_HUD, (0, alto_hud), (ancho, alto_hud), 2)

            if layout.terminado():
                estado, color_estado = "COMPLETADO", COLOR_VERDE
            elif en_ejecucion:
                estado, color_estado = "SIMULANDO", COLOR_VERDE
            else:
                estado, color_estado = "PAUSADO (ESPACIO para iniciar)", COLOR_AMBAR

            linea_1 = (
                f"{layout.nombre_algoritmo} {layout.complejidad}  |  {nombre_grafo}  |  "
                f"n = {layout.n}  m = {layout.m}"
            )
            linea_2 = (
                f"Iteración {layout.iteracion_actual}/{layout.max_iteraciones}  |  "
                f"t = {layout.temperatura:.2f}  |  {layout.ms_ultima_iteracion:.1f} ms/iter  |  "
                f"FPS {reloj.get_fps():.0f}"
            )
            if es_bh:
                pares = layout.n * (layout.n - 1)
                linea_2 += (
                    f"  |  θ = {layout.theta}  interacciones {layout.interacciones_ultima_iteracion}"
                    f" de {pares}"
                )
            linea_3 = "[ESPACIO] Iniciar/Pausar  [R] Reiniciar  [S] Captura  [ESC] Menú"
            if es_bh:
                linea_3 += "  [Q] Quadtree"

            pantalla.blit(fuente_titulo.render(linea_1, True, COLOR_TEXTO), (16, 8))
            pantalla.blit(fuente_info.render(linea_2, True, COLOR_TEXTO_SEC), (16, 36))
            pantalla.blit(fuente_info.render(linea_3, True, COLOR_TEXTO_SEC), (16, 56))
            surf_estado = fuente_info.render(estado, True, color_estado)
            pantalla.blit(surf_estado, (ancho - surf_estado.get_width() - 16, 10))
            if mensaje:
                surf_msg = fuente_info.render(mensaje, True, COLOR_VERDE)
                pantalla.blit(surf_msg, (ancho - surf_msg.get_width() - 16, 56))

            pygame.display.flip()

            if layout.terminado() and not captura_guardada:
                pygame.image.save(pantalla, ruta_png)
                captura_guardada = True
                mensaje = f"Captura guardada: {ruta_png}"
                if auto:
                    corriendo = False

            reloj.tick(fps)
    finally:
        pygame.quit()
