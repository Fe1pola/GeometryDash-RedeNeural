import pygame
import json
from pathlib import Path

pygame.init()

# Configurações da janela
width = 1200
height = 800
tile_size = 50
map_column = 760
map_row = 240
map_width = map_column * tile_size
map_height = map_row * tile_size
camera_x = 0
camera_y = 0

# Posição do topo do chão, igual à do nosso jogo
ground_top = height - 250 + 25

window = pygame.display.set_mode((width, height))
pygame.display.set_caption("Criador de Mapas")

running = True
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)
small_font = pygame.font.SysFont(None, 22)

tiles = {}
mapname = "level1.json"
file = Path(__file__).resolve().parent / "maps" / mapname
seletcted_type = "block"

def get_cell_clicked(pos):
    mouse_x, mouse_y = pos

    if not (0 <= mouse_x < width and 0 <= mouse_y < ground_top):
        return None

    column = (mouse_x + camera_x) // tile_size
    layer = ((ground_top - 1 - mouse_y) - camera_y) // tile_size

    if not (0 <= column < map_column):
        return None
    if not (0 <= layer < map_row):
        return None
    
    return column, layer

def save(tiles):
    data = {
        "tile_size": tile_size,
        "columns": map_column,
        "rows": map_row,
        "ground_top": ground_top,
        "tiles": [
            {
                "column": column,
                "layer": layer,
                "type": tile_type
            }
            for (column, layer), tile_type in tiles.items()
        ]
    }

    file.parent.mkdir(parents=True, exist_ok=True)
    with open(file, "w", encoding="utf-8") as savefile:
        json.dump(data, savefile, indent=4)
    print("Saved!")

def load():
    if file.exists():
        with open(file, "r", encoding="utf-8") as savefile:
            data = json.load(savefile)
    else:
        return None

    loaded = {}
    for item in data["tiles"]:
        column = item["column"]
        layer = item["layer"]
        tile_type = item["type"]    
        loaded[(column, layer)] = tile_type
    return loaded

while running:
    # Eventos
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            # Mudar seleção
            if event.key == pygame.K_1:
                seletcted_type = "block"
            elif event.key == pygame.K_2:
                seletcted_type = "spike"
            elif event.key == pygame.K_3:
                seletcted_type = "spikeR"
            elif event.key == pygame.K_4:
                seletcted_type = "slabup"
            elif event.key == pygame.K_5:
                seletcted_type = "slabdown"

            # Mover camera
            if event.key == pygame.K_RIGHT:
                camera_x = min(camera_x + tile_size * 5, map_width - width)
            elif event.key == pygame.K_LEFT:
                camera_x = max(camera_x - tile_size * 5, 0)
            elif event.key == pygame.K_e:
                camera_x = min(camera_x + tile_size * 50, map_width - width)
            elif event.key == pygame.K_q:
                camera_x = max(camera_x - tile_size * 50, 0)
            elif event.key == pygame.K_UP:
                camera_y = max(camera_y - tile_size * 5, ground_top - map_height)
            elif event.key == pygame.K_DOWN:
                camera_y = min(camera_y + tile_size * 5, 0)
            elif event.key == pygame.K_s:
                save(tiles)
            elif event.key == pygame.K_l:
                loaded = load()
                if loaded is not None:
                    tiles = loaded
                    print("Daaaaamn!")

        elif event.type == pygame.MOUSEBUTTONDOWN:
            cell = get_cell_clicked(event.pos)

            if cell is not None:
                if event.button == 1:
                    tiles[cell] = seletcted_type
                elif event.button == 3:
                    tiles.pop(cell, None)
            else:
                print("Clique fora da área")

    # Fundo
    window.fill((125, 0, 0))

    # Linhas verticais da grade
    for x in range(0, width + 1, tile_size):
        pygame.draw.line(window, (80, 80, 80), (x, 0), (x, ground_top))

    # Linhas horizontais da grade, partindo do chão
    for layer in range(map_row + 1):
        y = ground_top - layer * tile_size - camera_y

        if 0 <= y <= ground_top:
            pygame.draw.line(window, (80, 80, 80), (0, y), (width, y))

    old_clip = window.get_clip()
    window.set_clip(pygame.Rect(0, 0, width, ground_top))

    # Desenhar
    for (column, layer), tiles_type in tiles.items():
        x = column * tile_size - camera_x
        y = (ground_top - (layer + 1) * tile_size) - camera_y
        tile_rect = pygame.Rect(x, y, tile_size, tile_size)
        if tiles_type == "block":
            pygame.draw.rect(window, pygame.Color("orange"), tile_rect)
        elif tiles_type == "spike":
            points = [(tile_rect.left, tile_rect.bottom), (tile_rect.centerx, tile_rect.top), (tile_rect.right, tile_rect.bottom)]
            pygame.draw.polygon(window, pygame.Color("red"), points)
        elif tiles_type == "spikeR":
            points = [(tile_rect.left, tile_rect.top), (tile_rect.centerx, tile_rect.bottom), (tile_rect.right, tile_rect.top)]
            pygame.draw.polygon(window, pygame.Color("red"), points)
        elif tiles_type == "slabup":
            slabup_tile = pygame.Rect(x, y, tile_size, tile_size/2)
            pygame.draw.rect(window, pygame.Color("orange"), slabup_tile)
        elif tiles_type == "slabdown":
            slabdown_tile = pygame.Rect(x, y + (tile_size / 2), tile_size, tile_size/2)
            pygame.draw.rect(window, pygame.Color("orange"), slabdown_tile)
    window.set_clip(old_clip)

    # Chão
    pygame.draw.rect(window, pygame.Color("blue"), (0, ground_top, width, height - ground_top))

    if seletcted_type == "block":
        tool_name = "Bloco"
    elif seletcted_type == "spike":
        tool_name = "Espinho"
    elif seletcted_type == "slabup":
        tool_name = "Degrau Cima"
    elif seletcted_type == "slabdown":
        tool_name = "Degrau Baixo"
    elif seletcted_type == "spikeR":
        tool_name = "Espinho Inverso"

    tool_text = font.render(f"Ferramenta selecionada: {tool_name}", True, pygame.Color("white"))
    window.blit(tool_text, (15, ground_top + 15))
    help_text = small_font.render("1: Bloco | 2: Espinho | 3: Espinho Inverso", True, pygame.Color("white"))
    help_text2 = small_font.render("4: Degrau Cima | 5: Degrau Baixo", True, pygame.Color("white"))
    help_text3 = small_font.render("MB1: colocar | ""MB2: apagar", True, pygame.Color("white"))
    window.blit(help_text, (15, ground_top + 50))
    window.blit(help_text2, (15, ground_top + 75))
    window.blit(help_text3, (15, ground_top + 100))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()