from shoe import Shoe
from hand import Hand
from rules import Rules
class Game:

    def __init__(self, s = None, r = None):
        if r is not None:
            self.rules = r
        else:
            self.rules = Rules()
        self.player_hands = [Hand()]
        self.dealer_hand = Hand()
        self.pending_player_blackjack = False
        if s is not None:
            self.shoe = s 
        else:
            self.shoe = Shoe(size=self.rules.decks, penetration=self.rules.penetration)
        self.phase = "ROUND_OVER"
        self.result = ""
        self.hand_index = 0
        self.insurance_bet = 0

    def get_current_hand(self):
        if self.phase == "PLAYER_TURN":
            return self.player_hands[self.hand_index]

    def start_round(self):
        self.player_hands = [Hand()]
        self.dealer_hand = Hand()
        self.hand_index = 0
        self.pending_player_blackjack = False

        if self.shoe.needs_shuffle():
            self.shoe.shuffle()

        p = self.player_hands[0]

        p1 = self.shoe.draw()
        p.add_card(p1)
        self.shoe.observe(p1)
        d = self.shoe.draw()
        self.dealer_hand.add_card(d)
        self.shoe.observe(d)
        p2 = self.shoe.draw()
        p.add_card(p2)
        self.shoe.observe(p2)
        self.dealer_hand.add_card(self.shoe.draw()) # hole card
        self.dealer_hole_observed = False

        self.insurance_bet = 0

        if self.dealer_hand.is_blackjack() and self.rules.dealer_peeks_for_blackjack:
            self.resolve_natural_blackjack(p, self.dealer_hand)
            self.phase = "ROUND_OVER"
            return
        
        if (self.dealer_hand.cards[0] == 'A') and not self.rules.dealer_peeks_for_blackjack:
            self.pending_player_blackjack = p.is_blackjack()
            self.phase = "INSURANCE"
            return           

        if p.is_blackjack():
            self.resolve_natural_blackjack(p, self.dealer_hand)
            self.phase = "ROUND_OVER"
            return

        self.phase = "PLAYER_TURN"

    def resolve_natural_blackjack(self, player, dealer):
        p = player.is_blackjack()
        d = dealer.is_blackjack()
        self.reveal_dealer_hole()

        bet = player.bet

        if p and d:
            player.final_profit = 0
        elif p:
            player.final_profit = self.rules.blackjack_payout * bet
        else:
            player.final_profit = -bet

    def settle_insurance(self):
        if not self.insurance_bet:
            return

        h = self.player_hands[0]
        if self.dealer_hand.is_blackjack():
            h.final_profit += 2 * self.insurance_bet
        else:
            h.final_profit -= self.insurance_bet

    def reveal_dealer_hole(self):
        if not self.dealer_hole_observed:
            hole = self.dealer_hand.cards[1]
            self.shoe.observe(hole)
            self.dealer_hole_observed = True
    
    def player_hit(self):
        if self.phase != "PLAYER_TURN":
            return
        hand = self.player_hands[self.hand_index]
        card = self.shoe.draw()
        self.shoe.observe(card)
        hand.add_card(card)

        if hand.is_bust() or (not self.rules.hit_split_aces and hand.is_split_aces):
            hand.is_complete = True
            self.advance_player()

    def player_stand(self):
        if self.phase != "PLAYER_TURN":
            return
        hand = self.player_hands[self.hand_index]
        hand.is_complete = True

        self.advance_player()

    def player_split(self):
        if self.phase != "PLAYER_TURN":
            return

        hand = self.player_hands[self.hand_index]

        if not hand.can_split(self.rules):
            return

        card1, card2 = hand.cards

        hand1 = Hand()
        hand2 = Hand()

        hand1.bet = hand.bet
        hand2.bet = hand.bet

        hand1.add_card(card1)
        hand2.add_card(card2)

        card3 = self.shoe.draw()
        card4 = self.shoe.draw()

        self.shoe.observe(card3)
        self.shoe.observe(card4)

        hand1.add_card(card3)
        hand2.add_card(card4)

        hand1.split_count += 1
        hand2.split_count += 1

        if (card1 == "A" or hand.is_split_aces):
            hand1.is_split_aces = True
            hand2.is_split_aces = True

        self.player_hands[self.hand_index] = hand1
        self.player_hands.insert(self.hand_index + 1, hand2)

        if hand1.is_split_aces and not self.rules.hit_split_aces:
            hand1.is_complete = True
            hand2.is_complete = True
            self.advance_player()

    def player_double(self):
        if self.phase != "PLAYER_TURN":
            return
        
        hand = self.player_hands[self.hand_index]

        if not hand.can_double(self.rules):
            return 
        
        hand.bet *= 2
        c = self.shoe.draw()
        hand.add_card(c)
        self.shoe.observe(c)

        hand.is_complete = True
        self.advance_player()
    
    def resolve_round(self):
        dealer = self.dealer_hand
        self.reveal_dealer_hole()
        dv = dealer.get_value()[0]
        dbust = dealer.is_bust()
        dealer_blackjack = dealer.is_blackjack()

        for hand in self.player_hands:
            bet = hand.bet

            if hand.is_bust():
                hand.final_profit = -bet
            elif dealer_blackjack:
                hand.final_profit = 0 if hand.is_blackjack() else -bet
            elif dbust:
                hand.final_profit = bet
            else:
                pv = hand.get_value()[0]

                if pv > dv:
                    hand.final_profit = bet
                elif pv < dv:
                    hand.final_profit = -bet
                else:
                    hand.final_profit = 0

    def advance_player(self):
        self.hand_index += 1

        while self.hand_index < len(self.player_hands) and self.player_hands[self.hand_index].is_complete:
            self.hand_index += 1

        if self.hand_index >= len(self.player_hands):
            self.phase = "DEALER_TURN"

    def dealer_turn(self):
        d = self.dealer_hand
        self.reveal_dealer_hole()

        if all(hand.is_bust() for hand in self.player_hands):
            self.phase = "SETTLE"
            return

        while (d.get_value()[0] < 17 
               or (self.rules.dealer_hits_soft_17 and d.get_value() == (17, 1))):
            card = self.shoe.draw()
            self.shoe.observe(card)
            d.add_card(card)
        self.phase = "SETTLE"

    def take_insurance(self):
        if self.phase != "INSURANCE":
            return
        self.insurance_bet = self.player_hands[0].bet * 0.5
        if self.dealer_hand.is_blackjack():
            self.phase = "SETTLE"
        elif self.pending_player_blackjack:
            self.resolve_natural_blackjack(self.player_hands[0], self.dealer_hand)
            if self.insurance_bet:
                self.player_hands[0].final_profit -= self.insurance_bet
            self.phase = "ROUND_OVER"
        else:
            self.phase = "PLAYER_TURN"

    def reject_insurance(self):
        if self.phase != "INSURANCE":
            return
        if self.dealer_hand.is_blackjack():
            self.phase = "SETTLE"
        elif self.pending_player_blackjack:
            self.resolve_natural_blackjack(self.player_hands[0], self.dealer_hand)
            self.phase = "ROUND_OVER"
        else:
            self.phase = "PLAYER_TURN"

    def get_all_cards(self):
        l = []
        for hand in self.player_hands:
            for card in hand.get_cards():
                l.append(card)
        
        for card in self.dealer_hand.get_cards():
            l.append(card)
        return l

    def step(self):
        if self.phase == "ROUND_START":
            self.start_round()
            return
        
        elif self.phase == "INSURANCE":
            return

        elif self.phase == "PLAYER_TURN":
            return

        elif self.phase == "DEALER_TURN":
            self.dealer_turn()
            return

        elif self.phase == "SETTLE":
            self.resolve_round()
            self.settle_insurance()
            self.phase = "ROUND_OVER"
            return
        
        