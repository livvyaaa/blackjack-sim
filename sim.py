from game import Game
from shoe import Shoe 
from rules import Rules
import numpy as np
import matplotlib.pyplot as plt
import random
from concurrent.futures import ProcessPoolExecutor, as_completed
import os
from tqdm import tqdm
from strategy import basic_strategy, apply_deviations
import math


def true_count_int(shoe):
    true_count = shoe.running_count / (shoe.cards_remaining() / len(shoe.BASE_DECK))
    return math.floor(true_count)


def bet_for_true_count(tc_int):
    if tc_int <= 0:
        return 0.25
    if tc_int == 1:
        return 3
    if tc_int == 2:
        return 8
    if tc_int == 3:
        return 16
    if tc_int == 4:
        return 25
    if tc_int == 5:
        return 50
    return 60



def up_value(card):
    if card == "A":
        return 11
    if card in ("J", "Q", "K"):
        return 10
    return int(card)

def run_ev_stats(rules, n=100000):
    

    shoe = Shoe(size=rules.decks, penetration=rules.penetration)
    shoe.shuffle()

    profits = []

    for _ in range(n):
        g = Game(s=shoe, r=rules)
        g.phase = "ROUND_START"

        while g.phase != "ROUND_OVER":
            g.step()

            if g.phase == "PLAYER_BET":
                g.player_hands[g.hand_index].bet = 1

            if g.phase == "PLAYER_TURN":
                hand = g.player_hands[g.hand_index]
                dealer_up = g.dealer_hand.cards[0]

                action = basic_strategy(hand, dealer_up, rules)

                if action == "double" and not hand.can_double(rules):
                    action = "hit"
                if action == "split" and not hand.can_split(rules):
                    action = "hit"

                if action == "hit":
                    g.player_hit()
                elif action == "stand":
                    g.player_stand()
                elif action == "double":
                    g.player_double()
                elif action == "split":
                    g.player_split()

        profit = sum(h.final_profit for h in g.player_hands)
        profits.append(profit)

    ev = sum(profits) / n
    variance = sum((x - ev) ** 2 for x in profits) / n

    return ev, variance

def run_card_counting_stats(rules, n=10_000_000):
    shoe = Shoe(size=rules.decks, penetration=rules.penetration)
    shoe.shuffle()

    profits = []
    bets = []
    total_action = []

    tc_stats = {}
    bet_frequency = {}

    for _ in range(n):
        g = Game(s=shoe, r=rules)
        g.phase = "PLAYER_BET"

        round_tc = 0
        initial_bet = 0.5

        while g.phase != "ROUND_OVER":

            if g.phase == "PLAYER_BET":
                tc_int = true_count_int(shoe)
                bet = bet_for_true_count(tc_int)

                if tc_int <= -5:
                    round_tc = -5
                elif tc_int >= 5:
                    round_tc = 5
                else:
                    round_tc = tc_int
                
                g.player_hands[0].bet = bet
                initial_bet = bet
                g.phase = "ROUND_START"
                continue

            if g.phase == "INSURANCE":
                tc_int = true_count_int(shoe)

                if tc_int >= 3:
                    g.take_insurance()
                else:
                    g.reject_insurance()
                continue

            if g.phase == "PLAYER_TURN":
                hand = g.player_hands[g.hand_index]
                dealer_up = g.dealer_hand.cards[0]

                tc_int = true_count_int(shoe)

                action = basic_strategy(hand, dealer_up, rules)
                action = apply_deviations(action, hand, dealer_up, tc_int)

                if action == "double" and not hand.can_double(rules):
                    action = "hit"
                if action == "split" and not hand.can_split(rules):
                    action = "hit"

                if action == "hit":
                    g.player_hit()
                elif action == "stand":
                    g.player_stand()
                elif action == "double":
                    g.player_double()
                elif action == "split":
                    g.player_split()
                continue

            g.step()


        profit = sum(h.final_profit for h in g.player_hands)
        profits.append(profit)
        bets.append(initial_bet)
        action = sum(h.bet for h in g.player_hands)
        total_action.append(action)

        if round_tc not in tc_stats:
            tc_stats[round_tc] = {
                "profit": 0.0,
                "action": 0.0,
                "hands": 0
            }

        tc_stats[round_tc]["profit"] += profit
        tc_stats[round_tc]["action"] += action
        tc_stats[round_tc]["hands"] += 1

        bet_frequency[initial_bet] = bet_frequency.get(initial_bet, 0) + 1

    total_profit = sum(profits)
    total_wager = sum(total_action)

    ev = total_profit / n
    player_edge = total_profit / total_wager
    variance = sum((x - ev) ** 2 for x in profits) / n

    for tc in sorted(tc_stats):
        data = tc_stats[tc]

        edge = data["profit"] / data["action"] if data["action"] else 0
        action_share = data["action"] / total_wager
        contribution = data["profit"] / total_wager

        print(
            f"TC {tc:>3}: "
            f"hands={data['hands']:,} "
            f"edge={edge*100:.3f}% "
            f"action_share={action_share*100:.3f}% "
            f"contribution={contribution*100:.3f}%"
        )

    for b in sorted(bet_frequency):
        print(b, bet_frequency[b] / n)
    return ev, variance, player_edge

def run_sim(n=5000000):

    rules = Rules()

    rules.blackjack_payout = 1.5
    rules.dealer_hits_soft_17 = False
    rules.dealer_peeks_for_blackjack = False

    rules.double_any_two = True
    rules.double_range = (9, 11)

    rules.double_after_split = True
    rules.resplit_aces = False

    rules.decks = 8
    rules.penetration = 0.85
    rules.max_splits = 4
    rules.hit_split_aces = True

    ev, variance, player_edge = run_card_counting_stats(rules, n=n)

    return ev, variance, player_edge


    
def main():
    ev, variance, player_edge = run_sim()
    house_edge = -player_edge if player_edge is not None else None
    print(f"House edge: {round(house_edge*100, 3)}%, Player edge: {round(player_edge*100, 3)}%, variance: {variance}")
    
def worker(args):
    payout, n, seed = args
    random.seed(seed)

    rules = Rules()
    rules.dealer_hits_soft_17 = False
    rules.dealer_peeks_for_blackjack = True

    rules.double_any_two = True
    rules.double_range = (9, 11)

    rules.double_after_split = True
    rules.resplit_aces = False

    rules.blackjack_payout = payout

    rules.decks = 6
    rules.penetration = 0.75
    rules.max_splits = 4
    rules.hit_split_aces = True

    ev, var = run_ev_stats(rules, n)

    return (payout, ev, var)

def run_parallel(payouts, n=100000):
    results = []

    with ProcessPoolExecutor(max_workers=os.cpu_count()) as ex:
        futures = [ex.submit(worker, (p, n, i)) for i, p in enumerate(payouts)]

        for f in tqdm(as_completed(futures), total=len(futures)):
            results.append(f.result())

    return results
    
def run_payout_sweep():
    payouts = np.linspace(1.1, 1.6, 200)
    results = run_parallel(payouts, n=200000)
    xs = [r[0] for r in results]
    ys = [r[1] for r in results]

    plt.scatter(xs, ys)
    plt.xlabel("Payout")
    plt.ylabel("EV")
    plt.show()

if __name__ == "__main__":
    main()
