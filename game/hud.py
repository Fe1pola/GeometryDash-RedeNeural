import pygame
from game.player import PLAYING, DEAD, COMPLETED


class Hud:

    def __init__(self):
        self.font = pygame.font.SysFont(None, 32)

        self.bar_width = 250
        self.bar_height = 18

    def draw(self, window, player, level):

        # Progresso atual
        if player.states == COMPLETED:
            current_progress = 100
        else:
            current_progress = player.get_progress(level.finish)

        text_current = self.font.render(f"Progresso: {current_progress:.1f}%", True, pygame.Color("white")
        )

        window.blit(text_current, (20, 20))

        # Barra de progresso
        bar_x = 220
        bar_y = 22

        bar_rect = pygame.Rect(bar_x, bar_y, self.bar_width, self.bar_height)

        pygame.draw.rect(
            window, pygame.Color("gray"), bar_rect
        )

        fill_width = int(self.bar_width * current_progress / 100)

        if fill_width > 0:
            fill_rect = pygame.Rect(bar_x, bar_y, fill_width, self.bar_height)

            pygame.draw.rect(window, pygame.Color("limegreen"), fill_rect)

        pygame.draw.rect(window, pygame.Color("white"), bar_rect, 2)

        # Resultado da última tentativa
        if player.lastprogress is not None:
            text_last = self.font.render(f"Última tentativa: {player.lastprogress:.1f}%", True, pygame.Color("yellow"))
            window.blit(text_last, (20, 55))

        # Resultado melhor tentativa
        if player.bestprogress is not None:
            text_last = self.font.render(f"Melhor tentativa: {player.bestprogress:.1f}%", True, pygame.Color("yellow"))
            window.blit(text_last, (20, 90))