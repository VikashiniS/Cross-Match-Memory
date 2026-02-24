import random
import itertools
import matplotlib.pyplot as plt
import numpy as np

# --- Configuration ---
ROUNDS = 200
ERROR_RATE = 0.05  # Corrected: 5% chance of move flipping (was 0.5/50%)
PAYOFF_BOTH_COOPERATE = 3
PAYOFF_BOTH_DEFECT = 1
PAYOFF_SUCKER = 0     
PAYOFF_TEMPTATION = 5 
FORGIVENESS_PROB = 0.1  

# --- Strategy Class Definitions ---

class Player:
    def __init__(self, name):
        self.name = name
        self.score = 0
        self.my_history = []
        self.opp_history = []
        self.internal_state = {} 

    def move(self): pass
    def update(self, my_move, opp_move):
        self.my_history.append(my_move)
        self.opp_history.append(opp_move)
    def reset(self):
        self.my_history, self.opp_history, self.internal_state = [], [], {}

class AC(Player):
    def move(self): return 'C'
class AD(Player):
    def move(self): return 'D'
class RandomPlayer(Player):
    def move(self): return 'C' if random.random() < 0.5 else 'D'
class TFT(Player):
    def move(self): return 'C' if not self.opp_history else self.opp_history[-1]
class STFT(Player):
    def move(self): return 'D' if not self.opp_history else self.opp_history[-1]
class ATFT(Player):
    def move(self):
        if not self.opp_history: return 'C'
        return 'D' if self.opp_history[-1] == 'C' else 'C'
class WSLS(Player):
    def calculate_payoff(self, my_m, opp_m):
        if my_m == 'C' and opp_m == 'C': return PAYOFF_BOTH_COOPERATE
        if my_m == 'D' and opp_m == 'D': return PAYOFF_BOTH_DEFECT
        if my_m == 'D' and opp_m == 'C': return PAYOFF_TEMPTATION
        return PAYOFF_SUCKER
    def move(self):
        if len(self.my_history) < 2: return 'C'
        p1 = self.calculate_payoff(self.my_history[-1], self.opp_history[-1])
        p2 = self.calculate_payoff(self.my_history[-2], self.opp_history[-2])
        last = self.my_history[-1]
        return last if p1 >= p2 else ('D' if last == 'C' else 'C')
class Punisher(Player):
    def move(self): return 'D' if 'D' in self.opp_history else 'C'
class ForgivingPunisher(Player):
    def move(self):
        if 'punishing' not in self.internal_state: self.internal_state['punishing'] = False
        if not self.internal_state['punishing']:
            if self.opp_history and self.opp_history[-1] == 'D':
                self.internal_state['punishing'] = True
                return 'D'
            return 'C'
        else:
            if random.random() < FORGIVENESS_PROB:
                self.internal_state['punishing'] = False
                return 'C'
            return 'D'
class PatternDetector(Player):
    def move(self):
        r = len(self.my_history)
        if r < 4: return ['C', 'D', 'C', 'C'][r]
        return self.opp_history[-1] if 'D' in self.opp_history[:4] else 'D'
class Tester(Player):
    def move(self):
        r = len(self.my_history)
        if r == 0: return 'D'
        if r == 1: return 'C'
        return self.opp_history[-1] if self.opp_history[1] == 'D' else 'D'
class Majority(Player):
    def move(self):
        if not self.opp_history: return 'C'
        return 'C' if self.opp_history.count('C') >= self.opp_history.count('D') else 'D'
class ExploitMajority(Player):
    def move(self):
        if not self.opp_history: return 'D'
        return 'C' if self.opp_history.count('D') > self.opp_history.count('C') else 'D'

# --- Tournament Logic with Noise ---

def calculate_score(p1_move, p2_move):
    if p1_move == 'C' and p2_move == 'C': return PAYOFF_BOTH_COOPERATE, PAYOFF_BOTH_COOPERATE
    if p1_move == 'D' and p2_move == 'D': return PAYOFF_BOTH_DEFECT, PAYOFF_BOTH_DEFECT
    if p1_move == 'D' and p2_move == 'C': return PAYOFF_TEMPTATION, PAYOFF_SUCKER
    return PAYOFF_SUCKER, PAYOFF_TEMPTATION

def apply_noise(move):
    """5% chance to flip the intended move."""
    if random.random() < ERROR_RATE:
        return 'D' if move == 'C' else 'C'
    return move

def run_tournament_and_plot(strategies):
    pairs = list(itertools.combinations(strategies, 2))
    
    for p1, p2 in pairs:
        p1.reset()
        p2.reset()
        for _ in range(ROUNDS):
            # 1. Strategies decide intended moves
            m1_intended = p1.move()
            m2_intended = p2.move()
            
            # 2. Apply Error (Noise)
            m1_actual = apply_noise(m1_intended)
            m2_actual = apply_noise(m2_intended)
            
            # 3. Calculate scores based on ACTUAL moves
            s1, s2 = calculate_score(m1_actual, m2_actual)
            p1.score += s1
            p2.score += s2
            
            # 4. Update history with ACTUAL moves (as players only see what happened)
            p1.update(m1_actual, m2_actual)
            p2.update(m2_actual, m1_actual)

    # --- Sort and Print Results (ADDED) ---
    ranked = sorted(strategies, key=lambda p: p.score, reverse=True)
    names = [p.name for p in ranked]
    scores = [p.score for p in ranked]

    print(f"\n{'Rank':<6} | {'Strategy Name':<25} | {'Total Score'}")
    print("-" * 50)
    for i, p in enumerate(ranked, 1):
        print(f"{i:<6} | {p.name:<25} | {p.score}")

    # --- Plotting ---
    plt.figure(figsize=(10, 6))
    y_pos = np.arange(len(names))
    # Using Reds colormap to signify the "Noisy" environment
    bars = plt.barh(y_pos, scores, color=plt.cm.Reds(np.linspace(0.8, 0.4, len(names))), edgecolor='black')
    
    plt.yticks(y_pos, names)
    plt.gca().invert_yaxis()
    plt.xlabel('Cumulative Score')
    plt.title(f'Tournament Results with {int(ERROR_RATE*100)}% Noise ({ROUNDS} Rounds)')
    
    for bar in bars:
        plt.text(bar.get_width() + 10, bar.get_y() + bar.get_height()/2, 
                 f'{int(bar.get_width())}', va='center', fontweight='bold')
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    player_list = [
        AC("AC"), AD("AD"), RandomPlayer("Random"), TFT("TFT"), 
        STFT("STFT"), ATFT("ATFT"), WSLS("WSLS"), 
        Punisher("Punisher"), ForgivingPunisher("Forgiving Punisher"), 
        PatternDetector("PD"), Tester("Tester"), Majority("Majority"), 
        ExploitMajority("Exploit Majority")
    ]
    run_tournament_and_plot(player_list)