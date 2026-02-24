import random
import matplotlib.pyplot as plt
import numpy as np
from itertools import combinations_with_replacement

# --- Configuration ---
ROUNDS_PER_MATCH = 200 
FORGIVENESS_PROB = 0.1
PAYOFFS = {('C', 'C'): (3, 3), ('D', 'D'): (1, 1), ('D', 'C'): (5, 0), ('C', 'D'): (0, 5)}

# --- Strategy Logic ---
def get_move(strat_name, my_hist, opp_hist, total_round_num, state):
    """
    Logic is now 'Global'. opp_hist contains EVERY move every opponent 
    has ever made against this strategy.
    """
    if strat_name == "AC": return 'C'
    if strat_name == "AD": return 'D'
    if strat_name == "Random": return 'C' if random.random() < 0.5 else 'D'
    if strat_name == "TFT": 
        return 'C' if not opp_hist else opp_hist[-1]
    if strat_name == "STFT":
        return 'D' if not opp_hist else opp_hist[-1]
    if strat_name == "ATFT": 
        return 'C' if not opp_hist else ('D' if opp_hist[-1] == 'C' else 'C')
    if strat_name == "WSLS":
        if not my_hist: return 'C'
        m_last, o_last = my_hist[-1], opp_hist[-1]
        return m_last if (m_last, o_last) in [('C', 'C'), ('D', 'C')] else ('D' if m_last == 'C' else 'C')
    if strat_name == "Punisher":
        # If ANYONE has ever betrayed them in history, they defect forever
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
        # Uses the first 4 rounds of its ENTIRE life to decide its personality
        if total_round_num < 4: return ['C', 'D', 'C', 'C'][total_round_num]
        return opp_hist[-1] if 'D' in opp_hist[:4] else 'D'
    if strat_name == "Tester":
        if total_round_num == 0: return 'D'
        if total_round_num == 1: return 'C'
        return opp_hist[-1] if (len(opp_hist) > 1 and opp_hist[1] == 'D') else 'D'
    if strat_name == "Majority":
        if not opp_hist: return 'C'
        return 'C' if opp_hist.count('C') >= opp_hist.count('D') else 'D'
    if strat_name == "Exploit Majority":
        if not opp_hist: return 'D'
        return 'C' if opp_hist.count('D') > opp_hist.count('C') else 'D'
    return 'D'

# --- Tournament Execution ---
all_strats = ["AC", "AD", "Random", "TFT", "STFT", "ATFT", "WSLS", "Punisher", 
              "Forgiving Punisher", "PD", "Tester", "Majority", "Exploit Majority"]

# 1. Initialize persistent data for EVERY strategy
persistent_data = {name: {"my_hist": [], "opp_hist": [], "state": {}, "score": 0, "rounds_played": 0} for name in all_strats}

# 2. Create and randomize pairings
matches = list(combinations_with_replacement(all_strats, 2))
random.shuffle(matches)

print(f"{'Global Match Order':<40} | {'Match Score A':<15} | {'Match Score B':<15}")
print("-" * 80)

# 3. Run the tournament
for s1_name, s2_name in matches:
    p1 = persistent_data[s1_name]
    p2 = persistent_data[s2_name]
    
    match_score1, match_score2 = 0, 0
    
    for _ in range(ROUNDS_PER_MATCH):
        m1 = get_move(s1_name, p1["my_hist"], p1["opp_hist"], p1["rounds_played"], p1["state"])
        m2 = get_move(s2_name, p2["my_hist"], p2["opp_hist"], p2["rounds_played"], p2["state"])
        
        sc1, sc2 = PAYOFFS[(m1, m2)]
        
        # Update persistent history
        p1["my_hist"].append(m1); p1["opp_hist"].append(m2)
        p2["my_hist"].append(m2); p2["opp_hist"].append(m1)
        
        # Update global and match scores
        p1["score"] += sc1
        p2["score"] += sc2
        match_score1 += sc1
        match_score2 += sc2
        
        p1["rounds_played"] += 1
        p2["rounds_played"] += 1
    
    print(f"{s1_name + ' vs ' + s2_name:<40} | {match_score1:<15} | {match_score2:<15}")

# --- Results ---
# Sort by total cumulative score
sorted_results = dict(sorted(persistent_data.items(), key=lambda item: item[1]['score'], reverse=True))

print("\n--- PERSISTENT LEADERBOARD ---")
for rank, (name, data) in enumerate(sorted_results.items(), 1):
    print(f"{rank}. {name:<20}: {data['score']} pts")

# --- Plotting ---
plt.figure(figsize=(12, 7))
names = list(sorted_results.keys())
scores = [d['score'] for d in sorted_results.values()]
colors = plt.cm.plasma(np.linspace(0, 1, len(all_strats)))

bars = plt.bar(names, scores, color=colors)
plt.title("Tournament Results with Persistent Memory (Random Match Order)", fontsize=14)
plt.ylabel("Total Points Accumulated over Lifetime", fontsize=12)
plt.xticks(rotation=45)
plt.grid(axis='y', alpha=0.3)

for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 5, int(yval), ha='center', va='bottom')

plt.tight_layout()
plt.show()