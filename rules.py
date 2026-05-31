class Rules:
    def __init__(self):
        self.dealer_hits_soft_17 = False
        self.dealer_peeks_for_blackjack = True

        self.double_any_two = True
        self.double_range = (9, 11)

        self.double_after_split = True
        self.resplit_aces = False
        self.blackjack_payout = 1.5

        self.decks = 6
        self.penetration = 0.75

        self.max_splits = 4
        self.hit_split_aces = True