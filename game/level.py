import pygame
import json
from pathlib import Path

class Level:

    def __init__(self, width, height, mapname = "level1.json"):
        self.ground = pygame.Rect(0, height-250+25, width * 1.5 , 250)
        self.map = (Path(__file__).resolve().parent.parent/"maps"/mapname)
        self.objs = [

        ]
        self.hazards = [
            
        ]

        self.load()

        self.initial_objs = [(obj.copy(), tile_type) for obj, tile_type in self.objs]
        self.initial_hazards = [(hazard.copy(), tile_type) for hazard, tile_type in self.hazards]

        self.finish = self.map_width - 50
        self.finish_screen_x = self.finish
        self.scroll_offset = 0

        # Set cor de fundo
        self.bg1 = 125
        self.bg2 = 0
        self.bg3 = 0
        self.bgcolor = (self.bg1, self.bg2, self.bg3)
        self.sensor_hitboxes = []
        self.solid_hitboxes = []
        self.hazard_hitboxes = []

    def draw(self, window):
        window.fill(self.bgcolor)
        pygame.draw.rect(window, pygame.Color("black"), self.ground)

        # Desenhar objetos
        for obstacles, tile_type in self.objs:
            pygame.draw.rect(window, pygame.Color("orange"), obstacles)
  
        pygame.draw.line(window, pygame.Color("yellow"), (int(self.finish_screen_x), 0), (int(self.finish_screen_x), self.ground.top))

        #Desenhar perigos
        for hazard, tile_type in self.hazards:
            if tile_type == "spike":
                pygame.draw.polygon(window, pygame.Color("red"), [(hazard.left, hazard.bottom), (hazard.centerx, hazard.top), (hazard.right, hazard.bottom)])
                #pygame.draw.rect(window, pygame.Color("yellow"), self.get_hazard_hitbox((hazard, tile_type)), 1)
            if tile_type == "spikeR":
                pygame.draw.polygon(window, pygame.Color("red"), [(hazard.left, hazard.top), (hazard.centerx, hazard.bottom), (hazard.right, hazard.top)])
                #pygame.draw.rect(window, pygame.Color("yellow"), self.get_hazard_hitbox((hazard, tile_type)), 1)

    def getobjs(self):
        return self.objs

    def get_objs_hitbox(self, obj):
        rect, tile_type = obj
        if tile_type == "block":
            return pygame.Rect(rect.x, rect.y, rect.width, rect.height)
        if  tile_type == "slabup" or tile_type == "slabdown":
            return pygame.Rect(rect.x, rect.y, rect.width, rect.height)

    def get_obj_type(self, obj):
        rect, tile_type = obj
        return tile_type

    def gethazards(self):
        return self.hazards

    def get_hazard_hitbox(self, hazard):
        rect, tile_type = hazard
        hitbox_width = int(rect.width * 0.3)
        hitbox_height = int(rect.height * 0.5)

        if tile_type == "spike":
            return pygame.Rect(rect.centerx - hitbox_width // 2, rect.centery - (hitbox_height / 2) + 3, hitbox_width, hitbox_height)
        if tile_type == "spikeR":
            return pygame.Rect(rect.centerx - hitbox_width // 2, rect.centery - (hitbox_height / 2) - 3, hitbox_width, hitbox_height)

    def get_hazard_type(self, hazard):
        rect, tile_type = hazard
        return tile_type

    def get_hitbox_all(self):
        hitbox = [self.ground]
        
        for obstcle in self.objs:
            hitbox.append(self.get_objs_hitbox(obstcle))

        for hazard in self.hazards:
            hitbox.append(self.get_hazard_hitbox(hazard))

        return hitbox

    def update_sensor_hitbox(self, width, range):
        self.sensor_hitboxes = []
        self.solid_hitboxes = []
        self.hazard_hitboxes = []
        min_x = 0
        max_x = width + range

        for rect, type in self.objs:
            if rect.right >= min_x and rect.left <= max_x:
                hitbox = self.get_objs_hitbox((rect, type))
                self.sensor_hitboxes.append((hitbox, type))
                self.solid_hitboxes.append(hitbox)

        for rect, type in self.hazards:
            if rect.right >= min_x and rect.left <= max_x:
                hitbox = self.get_hazard_hitbox((rect, type))
                self.sensor_hitboxes.append((hitbox, type))
                self.hazard_hitboxes.append(hitbox)

    def scroll(self, amount):
        for obj, tile_type in self.objs:
            obj.x -= amount

        for hazard, tile_type in self.hazards:
            hazard.x -= amount

        self.finish_screen_x -= amount
        self.scroll_offset += amount

    def reset(self):
        self.objs = [(obj.copy(), tile_type) for obj, tile_type in self.initial_objs]
        self.hazards = [(hazard.copy(), tile_type) for hazard, tile_type in self.initial_hazards]
        self.finish_screen_x = self.finish
        self.scroll_offset = 0

    def load(self):
        if self.map.exists():
            with open(self.map, "r", encoding="utf-8") as savefile:
                data = json.load(savefile)
                       
            self.size = data["tile_size"]
            self.columns = data["columns"]
            self.rows = data["rows"]
            self.map_width = self.columns * self.size
            self.map_height = self.rows * self.size
            self.ground.top = data["ground_top"]
            
            for item in data["tiles"]:
                columns = item["column"]
                layer = item["layer"]
                tile_type = item["type"]

                x = columns * self.size
                y = self.ground.top - (layer + 1) * self.size
                
                if tile_type == "block":
                    self.objs.append((pygame.Rect(x, y, self.size, self.size),tile_type))
                if tile_type == "spike":
                    self.hazards.append((pygame.Rect(x, y, self.size, self.size), tile_type))
                if tile_type == "spikeR":
                    self.hazards.append((pygame.Rect(x, y, self.size, self.size), tile_type))
                if tile_type == "slabup":
                    self.objs.append((pygame.Rect(x, y, self.size, self.size / 2), tile_type))
                if tile_type == "slabdown":
                    self.objs.append((pygame.Rect(x, y + (self.size / 2), self.size, self.size / 2), tile_type))

        else:
            raise FileNotFoundError(f"Map not found: {self.map}")
        