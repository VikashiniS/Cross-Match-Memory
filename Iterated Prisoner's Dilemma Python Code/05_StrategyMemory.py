import random
import matplotlib.pyplot as plt
import numpy as np

# --- Configuration ---
ROUNDS = 200
FORGIVENESS_PROB = 0.1
PAYOFFS = {('C', 'C'): (3, 3), ('D', 'D'): (1, 1), ('D', 'C'): (5, 0), ('C', 'D'): (0, 5)}

class PersistentChampion:
    def __init__(self, strat_name):
        self.name = strat_name
        self.my_history = []
        self.opp_history = []
        self.state = {} 
        self.cumulative_score = 0

    def move(self, round_num_in_match):
        return get_strategy_move(self.name, self.my_history, self.opp_history, round_num_in_match, self.state)

    def update(self, my, opp, score):
        self.my_history.append(my)
        self.opp_history.append(opp)
        self.cumulative_score += score

def get_strategy_move(strat_name, my_hist, opp_hist, round_num, state):
    if strat_name == "AC": return 'C'
    if strat_name == "AD": return 'D'
    if strat_name == "Random": return 'C' if random.random() < 0.5 else 'D'
    if strat_name == "TFT": 
        if not opp_hist: return 'C'
        return opp_hist[-1]
    if strat_name == "STFT":
        if not opp_hist: return 'D'
        return opp_hist[-1]
    if strat_name == "ATFT": 
        if not opp_hist: return 'C'
        return 'D' if opp_hist[-1] == 'C' else 'C'
    if strat_name == "WSLS":
        if not my_hist: return 'C'
        m_last, o_last = my_hist[-1], opp_hist[-1]
        if (m_last, o_last) in [('C', 'C'), ('D', 'C')]: return m_last 
        else: return 'D' if m_last == 'C' else 'C' 
    if strat_name == "Punisher":
        return 'D' if 'D' in opp_hist else 'C'
    if strat_name == "Forgiving Punisher":
        if 'punishing' not in state: state['punishing'] = False
        if not state['punishing']:
            if opp_hist and opp_hist[-1] == 'D':
                state['punishing'] = True
                return 'D'
            return 'C'
        else:
            if random.random() < FORGIVENESS_PROB:
                state['punishing'] = False
                return 'C'
            return 'D'
    if strat_name == "PD":
        if round_num < 4: return ['C', 'D', 'C', 'C'][round_num]
        return opp_hist[-1] if 'D' in opp_hist[:4] else 'D'
    if strat_name == "Tester":
        if round_num == 0: return 'D'
        if round_num == 1: return 'C'
        return opp_hist[-1] if (len(opp_hist) > 1 and opp_hist[1] == 'D') else 'D'
    if strat_name == "Majority":
        if not opp_hist: return 'C'
        return 'C' if opp_hist.count('C') >= opp_hist.count('D') else 'D'
    if strat_name == "Exploit Majority":
        if not opp_hist: return 'D'
        return 'C' if opp_hist.count('D') > opp_hist.count('C') else 'D'
    return 'D'

# --- Execution ---
all_strats = ["AC", "AD", "Random", "TFT", "STFT", "ATFT", "WSLS", "Punisher", 
              "Forgiving Punisher", "PD", "Tester", "Majority", "Exploit Majority"]

print("--- Select Your Champion ---")
for i, s in enumerate(all_strats, 1):
    print(f"{i}. {s}")

try:
    choice = int(input(f"\nChoose (1-{len(all_strats)}): ")) - 1
    selected_name = all_strats[choice]
except:
    selected_name = "WSLS"

champion = PersistentChampion(selected_name)
results = []

for match_num, opp_name in enumerate(all_strats, 1):
    opp_my_hist, opp_opp_hist, opp_state = [], [], {}
    c_match, o_match = 0, 0
    
    print(f"\nMATCH {match_num}: {champion.name} vs {opp_name}")
    print("-" * 30)

    for r in range(ROUNDS):
        c_move = champion.move(r)
        o_move = get_strategy_move(opp_name, opp_my_hist, opp_opp_hist, r, opp_state)
        cs, os = PAYOFFS[(c_move, o_move)]
        c_match += cs; o_match += os
        
        print(f"Rd {r+1} | {c_move} vs {o_move} | ({cs},{os})")
        
        champion.update(c_move, o_move, cs)
        opp_my_hist.append(o_move); opp_opp_hist.append(c_move)
    
    results.append({"opp": opp_name, "c": c_match, "o": o_match})

# --- Plotting with Numbers ---
plt.figure(figsize=(12, 6))
x = np.arange(len(all_strats))
width = 0.4

b1 = plt.bar(x - width/2, [r['c'] for r in results], width, label=f'Champ ({champion.name})', color='#1f77b4')
b2 = plt.bar(x + width/2, [r['o'] for r in results], width, label='Opponents', color='#ff7f0e')

# Adding the numeric labels on top of the bars
plt.bar_label(b1, padding=3, fontsize=9, fontweight='bold')
plt.bar_label(b2, padding=3, fontsize=9)

plt.xticks(x, [r['opp'] for r in results], rotation=45)
plt.title(f"Persistent Memory Tournament: {champion.name} Scores per Match")
plt.ylabel("Score")
plt.legend()
plt.tight_layout()
plt.show()

print(f"\nFinal Cumulative Score for {champion.name}: {champion.cumulative_score}")