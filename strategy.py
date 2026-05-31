
# CONSTANTS

HIT = "hit"
STAND = "stand"
DOUBLE = "double"
SPLIT = "split"

SPLIT_TABLE = {
    "A":  {i: SPLIT for i in range(2, 12)},
    "8":  {i: SPLIT for i in range(2, 12)},

    "2":  {i: SPLIT if i <= 7 else HIT for i in range(2, 12)},
    "3":  {i: SPLIT if i <= 7 else HIT for i in range(2, 12)},

    "4":  {i: SPLIT if 5 <= i <= 6 else HIT for i in range(2, 12)},

    "5":  {i: DOUBLE if 2 <= i <= 9 else HIT for i in range(2, 12)},

    "6":  {i: SPLIT if i <= 6 else HIT for i in range(2, 12)},

    "7":  {i: SPLIT if i <= 7 else HIT for i in range(2, 12)},

    "9":  {i: SPLIT if i not in (7, 10, 11) else STAND for i in range(2, 12)},
}

SOFT_TABLE = {
    13: {i: HIT for i in range(2, 12)},
    14: {i: HIT for i in range(2, 12)},
    15: {i: HIT for i in range(2, 12)},
    16: {i: HIT for i in range(2, 12)},
    17: {i: HIT for i in range(2, 12)},

    18: {
        **{i: STAND for i in range(2, 12)},
        9: HIT, 10: HIT, 11: HIT,
        3: DOUBLE, 4: DOUBLE, 5: DOUBLE, 6: DOUBLE
    },

    19: {
        6: DOUBLE,
        **{i: STAND for i in range(2, 12)}
    },

    20: {i: STAND for i in range(2, 12)},
    21: {i: STAND for i in range(2, 12)},
}

HARD_TABLE = {
    5:  {i: HIT for i in range(2, 12)},
    6:  {i: HIT for i in range(2, 12)},
    7:  {i: HIT for i in range(2, 12)},
    8:  {i: HIT for i in range(2, 12)},

    9:  {i: DOUBLE if 3 <= i <= 6 else HIT for i in range(2, 12)},

    10: {i: DOUBLE if i <= 9 else HIT for i in range(2, 12)},

    11: {i: DOUBLE for i in range(2, 12)},

    12: {i: STAND if 4 <= i <= 6 else HIT for i in range(2, 12)},

    13: {i: STAND if 2 <= i <= 6 else HIT for i in range(2, 12)},
    14: {i: STAND if 2 <= i <= 6 else HIT for i in range(2, 12)},
    15: {i: STAND if 2 <= i <= 6 else HIT for i in range(2, 12)},
    16: {i: STAND if 2 <= i <= 6 else HIT for i in range(2, 12)},

    17: {i: STAND for i in range(2, 12)},
    18: {i: STAND for i in range(2, 12)},
    19: {i: STAND for i in range(2, 12)},
    20: {i: STAND for i in range(2, 12)},
    21: {i: STAND for i in range(2, 12)},
}

def up_value(card):
    if card == "A":
        return 11
    if card in ("J", "Q", "K"):
        return 10
    return int(card)

def basic_strategy(hand, dealer_up, rules):
    up = up_value(dealer_up)
    v, soft = hand.get_value()
    
    # SPLITS
    if hand.can_split(rules):
        r = hand.cards[0]

        if r in SPLIT_TABLE:
            return SPLIT_TABLE[r][up]

    # SOFT
    if soft:
        if v in SOFT_TABLE:
            return SOFT_TABLE[v][up]
        return STAND

    # HARD
    if v in HARD_TABLE:
        return HARD_TABLE[v][up]

    return STAND

def apply_deviations(action, hand, dealer_up, true_count):

    up = up_value(dealer_up)
    v, soft = hand.get_value()

    # 16 vs 10
    if not soft and v == 16 and up == 10:
        return STAND if true_count >= 0 else action

    # 16 vs 9
    if not soft and v == 16 and up == 9:
        return STAND if true_count >= 5 else action

    # 15 vs 10
    if not soft and v == 15 and up == 10:
        return STAND if true_count >= 4 else action

    # 15 vs 9
    if not soft and v == 15 and up == 9:
        return STAND if true_count >= 5 else action

    # 10 vs 10
    if not soft and v == 10 and up == 10:
        return DOUBLE if true_count >= 4 else action

    # 10 vs 9
    if not soft and v == 10 and up == 9:
        return DOUBLE if true_count >= 4 else action

    # 9 vs 2
    if not soft and v == 9 and up == 2:
        return DOUBLE if true_count >= 1 else action

    # 13 vs 2
    if not soft and v == 13 and up == 2:
        return STAND if true_count >= -1 else action

    # 12 vs 4
    if not soft and v == 12 and up == 4:
        return STAND if true_count >= 0 else action

    # 12 vs 5
    if not soft and v == 12 and up == 5:
        return STAND if true_count >= -2 else action

    # 12 vs 6
    if not soft and v == 12 and up == 6:
        return STAND if true_count >= -1 else action

    # 12 vs 3
    if not soft and v == 12 and up == 3:
        return STAND if true_count >= 2 else action

    # 12 vs 2
    if not soft and v == 12 and up == 2:
        return STAND if true_count >= 3 else action

    # 11 vs A
    if not soft and v == 11 and up == 11:
        return DOUBLE if true_count >= 2 else action

    # 10 vs A
    if not soft and v == 10 and up == 11:
        return DOUBLE if true_count >= 3 else action

    return action