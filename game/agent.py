from game.player import Player
import random

class Agent:
    def __init__(self, network):
        self.player = Player(startposx = random.randint(10, 150))
        self.network = network
        self.fitness = 0
        self.alive = True
        self.jump_signal = False
        self.predict = 0.0