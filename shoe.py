import random


class Shoe:

    BASE_DECK = [
        'A', 'A', 'A', 'A',
        '2', '2', '2', '2',
        '3', '3', '3', '3',
        '4', '4', '4', '4',
        '5', '5', '5', '5',
        '6', '6', '6', '6',
        '7', '7', '7', '7',
        '8', '8', '8', '8',
        '9', '9', '9', '9',
        '10', '10', '10', '10',
        'J', 'J', 'J', 'J',
        'Q', 'Q', 'Q', 'Q',
        'K', 'K', 'K', 'K'
    ]

    def __init__(self, size=6, penetration=0.75):
        """
        penetration=0.8 means reshuffle after 80% of shoe used
        """
        self.size = size
        self.penetration = penetration

        self.full_size = len(self.BASE_DECK) * size

        self.cards = []
        self.shuffle_count = -1
        self.shuffle()
        self.running_count = 0

    def shuffle(self):
        self.cards = self.BASE_DECK * self.size
        random.shuffle(self.cards)
        self.shuffle_count += 1
        self.running_count = 0

    def cards_remaining(self):
        return len(self.cards)

    def needs_shuffle(self):
        used = self.full_size - len(self.cards)
        return used / self.full_size >= self.penetration

    def draw(self):
        c = self.cards.pop()
        return c
    
    def observe(self, card):
        self.running_count += self.hi_lo(card)
    
    def hi_lo(self, card):
        if card in ['2', '3', '4', '5', '6']:
            return 1
        elif card in ['10', 'J', 'Q', 'K', 'A']:
            return -1
        return 0