class States:
    PLAYING = "play"
    DEAD = "dead"
    COMPLETED = "completed"

    def __init__(self):
        self.current = self.PLAYING