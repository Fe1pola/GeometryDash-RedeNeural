import pygame
import random
import math

PLAYING = "play"
DEAD = "dead"
COMPLETED = "completed"

sangles = [0, 5, 15, 35, 70, 285, 300, 315, 330, 340, 355]
sensor_dir = [(math.cos(math.radians(angle)), -math.sin(math.radians(angle))) for angle in sangles]
type_encode = {
            "none": 0,
            "ground": 1/2,
            "block": 1/2,
            "slabup": 1/2,
            "slabdown": 1/2,
            "spike": 2/2,
            "spikeR": 2/2
}

class Player:

    def __init__(self, startposx = None):
        if startposx is None:
            startposx = random.randint(10, 150)
        self.startposx = startposx
        self.startposy = 575
        self.rect = pygame.Rect(self.startposx, self.startposy, 50, 50)
        self.spdx = 8
        self.spdy = 0
        self.grav = 1
        self.onground = False
        self.oldbottom = self.rect.bottom
        self.r = random.randint(0,255)
        self.g = random.randint(0,255)
        self.b = random.randint(0,255)
        self.death_rect = None
        self.worldx = self.startposx
        self.highscore = self.worldx
        self.lasthighscore = None
        self.progress = 0
        self.lastprogress = None
        self.bestprogress = None
        self.states = PLAYING
        self.angles = sangles
        self.sensor_range = 500

    def updategravity(self):
        self.oldbottom = self.rect.bottom
        self.spdy += self.grav
        self.rect.y += self.spdy

    def move(self):
        self.worldx += self.spdx
        if self.worldx > self.highscore:
            self.highscore = self.worldx

    def jump(self):
        if self.onground:
            self.spdy = -15

    def get_hitbox(self):
        side_margin = 3
        top_margin = 5

        return pygame.Rect(self.rect.x + side_margin, self.rect.y + top_margin, self.rect.width - 2 * side_margin, self.rect.height - top_margin)

    def _die(self, level):
        if self.states == DEAD:
            return

        self.states = DEAD
        self.lasthighscore = self.highscore

        self.death_rect = pygame.Rect(self.worldx, self.rect.y, self.rect.width, self.rect.height)
        self.register_result(self.get_progress(level.finish))

        self.spdx = 0
        self.spdy = 0
        self.grav = 0

    def collision(self, level):
        player_hitbox = self.get_hitbox()

        #Colisão com chão
        if  player_hitbox.colliderect(level.ground):
            self.rect.bottom = level.ground.top
            self.spdy = 0
            self.onground = True

        #Colisão
        for hazardhitbox in level.hazard_hitboxes:
            if player_hitbox.colliderect(hazardhitbox):
                self._die(level)
                return

        for obstaclehitbox in level.solid_hitboxes:
            if player_hitbox.colliderect(obstaclehitbox):
                if self.oldbottom <= obstaclehitbox.top and self.spdy >= 0:
                    self.rect.bottom = obstaclehitbox.top
                    self.spdy = 0
                    self.onground = True
                else:
                    self._die(level)
                    break
        

    #Reviver
    def reset(self):
        self.rect = pygame.Rect(self.startposx, self.startposy, 50, 50)
        self.states = PLAYING
        self.spdx = 8
        self.spdy = 0
        self.grav = 1
        self.worldx = self.startposx
        self.onground = False
        self.oldbottom = self.rect.bottom
        self.highscore = self.worldx
        self.r = random.randint(0,255)
        self.g = random.randint(0,255)
        self.b = random.randint(0,255)

    def get_progress(self, finish):
        if finish <= 0:
            return 0
        
        self.progress = (self.highscore / finish) * 100
        self.progress = max(0, min(self.progress, 100))
        return self.progress

    def register_result(self, progress):
        self.lastprogress = progress
        if self.bestprogress is None or progress > self.bestprogress:
            self.bestprogress = progress

    def draw(self, window, scroll_offset=0):
        pygame.draw.rect(window, pygame.Color(self.r, self.g, self.b), self.rect)
        if self.death_rect is not None:
            marker = self.death_rect.copy()
            marker.x -= scroll_offset
            pygame.draw.rect(window, pygame.Color("green"), marker, 3)

        #pygame.draw.rect(window, pygame.Color("yellow"), self.get_hitbox(), 1)

    def get_sensor_end(self, level):
        origin = self.rect.midright
        endpoints = []
        hitboxes = [rect for rect, type in level.sensor_hitboxes]
        hitboxes.append(level.ground)

        for angle in self.angles:
            radians = math.radians(angle)
            dx = math.cos(radians)
            dy = -math.sin(radians)
            nearest_distance = self.sensor_range

            for hitbox in hitboxes:
                distance = self.sensor_rect_distance(origin, dx, dy, hitbox)

                if distance is not None:
                    if distance < nearest_distance:
                        nearest_distance = distance

            endx = origin[0] + dx * nearest_distance
            endy = origin[1] + dy * nearest_distance
            endpoints.append((endx, endy))
        return endpoints

    def sensor_rect_distance(self, origin, dx, dy, rect):
        tmin = 0
        tmax = self.sensor_range

        for position, direction, minimum, maximum in ((origin[0], dx, rect.left, rect.right),(origin[1], dy, rect.top, rect.bottom)):
            if abs(direction) < 0.000001:
                if position < minimum or position > maximum:
                    return None
            else:
                t1 = (minimum - position) / direction
                t2 = (maximum - position) / direction
                near = min(t1, t2)
                far = max(t1, t2)
                tmin = max(tmin, near)
                tmax = min(tmax, far)

                if tmin > tmax:
                    return None

        return tmin

    def get_sensor_value(self, level):
        origin = self.rect.midright
        distances = []
        ground = level.ground
        types = []
        hitboxes = level.sensor_hitboxes
    
        for dx, dy in sensor_dir:                    
            nearest_distance = self.sensor_range
            nearest_type = "none"

            for rect, type in hitboxes:
                if rect.right < origin[0]:
                    continue
                distance = self.sensor_rect_distance(origin, dx, dy, rect)
                if distance is not None and distance < nearest_distance:
                    nearest_distance = distance
                    nearest_type = type

            distance = self.sensor_rect_distance(origin, dx, dy, ground)
            if distance is not None and distance < nearest_distance:
                nearest_distance = distance
                nearest_type = "ground"

            distances.append(nearest_distance)
            types.append(nearest_type)
        normalized_d = [distance / self.sensor_range for distance in distances]
        return normalized_d, types

    def neural_inputs(self, level):
        distances, types = self.get_sensor_value(level)
        inputs = []

        for distance, type in zip(distances, types):
            inputs.append(distance)
            inputs.append(type_encode[type])

        inputs.append(self.spdy)
        inputs.append(int(self.onground))

        return inputs
