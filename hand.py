
class Hand:


    def __init__(self):
        self.cards = []
        self.bet = 1
        self.final_profit = 0
        self.is_complete = False
        self.split_count = 0
        self.is_split_aces = False


    def get_value(self):
        value = 0
        aces = 0

        for c in self.cards:
            if c == 'A':
                aces += 1
                value += 11
            elif c in ['J','Q','K']:
                value += 10
            else:
                value += int(c)

        while value > 21 and aces:
            value -= 10
            aces -= 1

        is_soft = (aces > 0)
        return value, is_soft
    
    def add_card(self, card):
        self.cards.append(card)
    
    def is_blackjack(self):
        return len(self.cards) == 2 and self.get_value()[0] == 21
    
    def is_bust(self):
        return (self.get_value()[0] > 21)
    
    def can_split(self, rules):
        if (len(self.cards) != 2):
            return False
        
        if (self.cards[0] != self.cards[1]):
            return False
        
        if self.split_count >= rules.max_splits:
            return False
        
        if (
            self.is_split_aces and
            self.cards[0] == "A" and
            not rules.resplit_aces
        ):
            return False

        return True
        
    def can_double(self, rules):
        if len(self.cards) != 2:
            return False
        if not rules.double_after_split and self.split_count > 0:
            return False 
        value, _ = self.get_value()
        if not rules.double_any_two and (value < rules.double_range[0] or value > rules.double_range[1]):
            return False
        return True
    
    def get_cards(self):
        return self.cards
    
    def __str__(self):
        value, soft = self.get_value()
        soft_print = "soft " if soft else ""
        return ", ".join(self.cards) + "(" + soft_print + str(value) + ")"