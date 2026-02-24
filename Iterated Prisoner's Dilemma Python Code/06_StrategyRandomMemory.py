import random
import matplotlib.pyplot as plt
import numpy as np

# --- Configuration ---
ROUNDS = 200 
FORGIVENESS_PROB = 0.1
PAYOFFS = {('C', 'C'): (3, 3), ('D', 'D'): (1, 1), ('D', 'C'): (5, 0), ('C', 'D'): (0, 5)}

# --- Champion Class with Persistent Memory ---
class PersistentChampion:
    def __init__(self, strat_name):
        self.name = strat_name
        self.my_history = []
        self.opp_history = []
        self.state = {} # Persistent internal state (e.g., for Forgiving Punisher)

    def move(self, round_num_in_match):
        # We pass the global history to the strategy logic
        return get_strategy_move(self.name, self.my_history, self.opp_history, round_num_in_match, self.state, is_champion=True)

    def update(self, my, opp):
        self.my_history.append(my)
        self.opp_history.append(opp)

# --- Universal Strategy Logic ---
def get_strategy_move(strat_name, my_hist, opp_hist, round_num, state, is_champion=False):
    """
    Logic for all strategies. 
    If is_champion is True, it uses the global/persistent history.
    If False, it uses the match-specific history.
    """
    # 1. AC
    if strat_name == "AC": return 'C'
    # 2. AD
    if strat_name == "AD": return 'D'
    # 3. Random
    if strat_name == "Random": return 'C' if random.random() < 0.5 else 'D'
    # 4. TFT
    if strat_name == "TFT": 
        if not opp_hist: return 'C'
        return opp_hist[-1]
    # 5. STFT
    if strat_name == "STFT":
        if not opp_hist: return 'D'
        return opp_hist[-1]
    # 6. ATFT
    if strat_name == "ATFT": 
        if not opp_hist: return 'C'
        return 'D' if opp_hist[-1] == 'C' else 'C'
    # 7. WSLS (Pavlov)
    if strat_name == "WSLS":
        # If it's the first move of the whole tournament
        if not my_hist: return 'C'
        # Check last payoff (from global history if champ, match history if opponent)
        m_last, o_last = my_hist[-1], opp_hist[-1]
        win_outcomes = [('C', 'C'), ('D', 'C')] # 3 or 5 points
        if (m_last, o_last) in win_outcomes:
            return m_last # Stay
        else:
            return 'D' if m_last == 'C' else 'C' # Shift
    # 8. Punisher (Grim)
    if strat_name == "Punisher":
        return 'D' if 'D' in opp_hist else 'C'
    # 9. Forgiving Punisher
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
    # 10. Pattern Detector
    if strat_name == "PD":
        if round_num < 4: return ['C', 'D', 'C', 'C'][round_num]
        return opp_hist[-1] if 'D' in opp_hist[:4] else 'D'
    # 11. Tester
    if strat_name == "Tester":
        if round_num == 0: return 'D'
        if round_num == 1: return 'C'
        return opp_hist[-1] if (len(opp_hist) > 1 and opp_hist[1] == 'D') else 'D'
    # 12. Majority
    if strat_name == "Majority":
        if not opp_hist: return 'C'
        return 'C' if opp_hist.count('C') >= opp_hist.count('D') else 'D'
    # 13. Exploit Majority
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
    choice = int(input(f"\nChoose strategy (1-{len(all_strats)}): ")) - 1
    selected_name = all_strats[choice]
except:
    selected_name = "WSLS"
    print("Invalid input. Defaulting to WSLS.")

champion = PersistentChampion(selected_name)
opponents = [s for s in all_strats] # We include all, even self-play
random.shuffle(opponents)

results = []
print(f"\n--- {champion.name} Persistent Tournament Log ---")

for match_num, opp_name in enumerate(opponents, 1):
    opp_my_hist, opp_opp_hist, opp_state = [], [], {}
    c_total, o_total = 0, 0
    
    print(f"MATCH {match_num}: {champion.name} vs {opp_name}")
    print("-" * 40)

    for r in range(ROUNDS):
        c_move = champion.move(r)
        o_move = get_strategy_move(opp_name, opp_my_hist, opp_opp_hist, r, opp_state)
        
        cs, os = PAYOFFS[(c_move, o_move)]
        c_total += cs
        o_total += os
        
        print(f"Rd {r+1} | {champion.name}: {c_move} | {opp_name}: {o_move} | Pay: ({cs},{os})")

        champion.update(c_move, o_move)
        opp_my_hist.append(o_move); opp_opp_hist.append(c_move)
    
    print(f"Match Result: {champion.name} {c_total} - {o_total} {opp_name}\n")
    results.append({"opp": opp_name, "c_score": c_total, "o_score": o_total})

# --- Plotting ---
plt.figure(figsize=(12, 6))
x = np.arange(len(opponents))
plt.bar(x - 0.2, [r['c_score'] for r in results], 0.4, label=f'Champion ({champion.name})', color='navy')
plt.bar(x + 0.2, [r['o_score'] for r in results], 0.4, label='Opponents', color='grey')
plt.xticks(x, [r['opp'] for r in results], rotation=45)
plt.title(f"Persistent Memory: {champion.name} vs Shuffled Field")
plt.ylabel("Score per Match")
plt.legend()
plt.tight_layout()
plt.show()