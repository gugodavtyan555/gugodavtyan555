#!/usr/bin/env python3
"""Բլեքջեքի սիմուլյատոր (բազային ռազմավարություն, 6 տախտակ, S17, DAS, BJ 3:2).
Օգտագործում: python3 bj_sim.py [ձեռքերի_քանակ=100000] [խաղադրույք=1000] [բանկրոլ=100000]"""
import random, sys

def total(c):
    t = sum(c); a = c.count(11)
    while t > 21 and a: t -= 10; a -= 1
    return t, a > 0

def action(c, up, can_dbl, can_split):
    t, soft = total(c)
    if can_split and len(c) == 2 and c[0] == c[1]:
        p = c[0]
        if (p in (11, 8) or (p == 9 and up not in (7, 10, 11)) or (p == 7 and 2 <= up <= 7)
            or (p == 6 and 2 <= up <= 6) or (p == 4 and up in (5, 6)) or (p in (2, 3) and 2 <= up <= 7)):
            return 'P'
    d = 'D' if can_dbl else 'H'
    if soft:
        if t >= 19: return 'S'
        if t == 18: return d if 3 <= up <= 6 and can_dbl else ('S' if up <= 8 else 'H')
        if t == 17: return d if 3 <= up <= 6 else 'H'
        if t >= 15: return d if 4 <= up <= 6 else 'H'
        return d if 5 <= up <= 6 else 'H'
    if t >= 17: return 'S'
    if t >= 13: return 'S' if up <= 6 else 'H'
    if t == 12: return 'S' if 4 <= up <= 6 else 'H'
    if t == 11: return d
    if t == 10: return d if up <= 9 else 'H'
    if t == 9: return d if 3 <= up <= 6 else 'H'
    return 'H'

class Shoe:
    def __init__(s): s.cards = []
    def draw(s):
        if len(s.cards) < 80:
            s.cards = [min(r, 10) if r != 1 else 11 for r in range(1, 14)] * 24
            random.shuffle(s.cards)
        return s.cards.pop()

def play_hand(shoe, c, up, bet, depth=0):
    """Վերադարձնում է ձեռքի վերջնական գումարը և կատարված խաղադրույքը (ցուցակ)։"""
    out = []
    while True:
        a = action(c, up, len(c) == 2, depth < 3)
        if a == 'P':
            for _ in range(2):
                out += play_hand(shoe, [c[0], shoe.draw()], up, bet, depth + 1)
            return out
        if a == 'D': c.append(shoe.draw()); out.append((c, bet * 2)); return out
        if a == 'S': out.append((c, bet)); return out
        c.append(shoe.draw())
        if total(c)[0] > 21: out.append((c, bet)); return out

def round_(shoe, bet):
    p = [shoe.draw(), shoe.draw()]; up = shoe.draw(); hole = shoe.draw()
    dealer = [up, hole]
    pbj = total(p)[0] == 21; dbj = total(dealer)[0] == 21
    if pbj or dbj: return 0 if pbj and dbj else (bet * 1.5 if pbj else -bet)
    hands = play_hand(shoe, p, up, bet)
    if any(total(h)[0] <= 21 for h, _ in hands):
        while total(dealer)[0] < 17: dealer.append(shoe.draw())
    dt = total(dealer)[0]; res = 0
    for h, b in hands:
        pt = total(h)[0]
        if pt > 21: res -= b
        elif dt > 21 or pt > dt: res += b
        elif pt < dt: res -= b
    return res

def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100000
    bet = float(sys.argv[2]) if len(sys.argv) > 2 else 1000
    bank = float(sys.argv[3]) if len(sys.argv) > 3 else 100000
    shoe = Shoe(); pnl = 0; low = 0; wagered = 0; played = 0
    cur = bank
    for _ in range(n):
        if cur < bet: break
        r = round_(shoe, bet); pnl += r; cur += r; wagered += bet; played += 1
        low = min(low, pnl)
    print(f"Խաղացված ձեռքեր: {played}")
    print(f"Ընդհանուր արդյունք: {pnl:+.0f}  (բանկրոլ {bank:.0f} -> {cur:.0f})")
    print(f"Տան առավելություն (փորձնական): {-pnl/wagered*100:.2f}%  (տեսական ~0.5%)")
    print(f"Ամենամեծ անկում: {low:.0f}")
    if cur < bet: print("Բանկրոլը սպառվեց։")

if __name__ == "__main__": main()
