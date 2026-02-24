import random
import matplotlib.pyplot as plt
import numpy as np
from itertools import combinations_with_replacement

# --- Configuration ---
ROUNDS_PER_MATCH = 200
FORGIVENESS_PROB = 0.1
# NEW LOGIC: 1.0 = Total Decay (No Memory), 0.0 = Full Persistence
LAMBDA = .3

PAYOFFS = {
    ('C', 'C'): (3, 3),
    ('D', 'D'): (1, 1),
    ('D', 'C'): (5, 0),
    ('C', 'D'): (0, 5)
}

# --- Match-Aware Weighted Memory (Corrected for Decay Coefficient) ---
def weighted_count_by_match(hist, lam, rounds_per_match):
    """
    Current match = full weight.
    Previous matches = decayed by (1 - lambda)^rounds_per_match.
    """
    if not hist:
        return 0, 0
    
    # Identify moves in the CURRENT ongoing match
    recent_count = len(hist) % rounds_per_match
    if recent_count == 0 and len(hist) > 0: recent_count = rounds_per_match
    
    recent_c = hist[-recent_count:].count('C')
    recent_d = recent_count - recent_c
    
    # Apply decay to ALL moves prior to the current match
    if len(hist) > recent_count:
        old_hist = hist[:-recent_count]
        # Mathematical Correction: (1 - lambda) is the retention rate
        decay_factor = (1 - lam) ** rounds_per_match
        
        old_c = old_hist.count('C') * decay_factor
        old_d = old_hist.count('D') * decay_factor
        return recent_c + old_c, recent_d + old_d
    
    return recent_c, recent_d

# --- Strategy Logic ---
def get_move(strat_name, my_hist, opp_hist, total_round_num, state):
    if strat_name == "AC": return 'C'
    if strat_name == "AD": return 'D'
    if strat_name == "Random": return 'C' if random.random() < 0.5 else 'D'
    
    if strat_name == "TFT": 
        return 'C' if not opp_hist else opp_hist[-1]
    if strat_name == "STFT":
        return 'D' if not opp_hist else opp_hist[-1]
    
    # DECAY-BASED STRATEGIES
    if strat_name in ["Punisher", "Majority", "Exploit Majority", "Pattern Detector"]:
        c_w, d_w = weighted_count_by_match(opp_hist, LAMBDA, ROUNDS_PER_MATCH)
        
        if strat_name == "Punisher":
            return 'D' if d_w > 0.5 else 'C' # Triggered if defection "mass" persists
        if strat_name == "Majority":
            return 'C' if c_w >= d_w else 'D'
        if strat_name == "Exploit Majority":
            return 'C' if d_w > c_w else 'D'
        if strat_name == "Pattern Detector":
            if total_round_num < 4: return ['C', 'D', 'C', 'C'][total_round_num]
            return 'D' if d_w > 0.1 else opp_hist[-1]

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
            
    return 'D' # Default

# --- Tournament Execution ---
all_strats = ["AC", "AD", "Random", "TFT", "STFT", "Punisher", 
              "Forgiving Punisher", "Pattern Detector", "Majority", "Exploit Majority"]

persistent_data = {name: {"my_hist": [], "opp_hist": [], "state": {}, "score": 0, "rounds_played": 0} for name in all_strats}
matches = list(combinations_with_replacement(all_strats, 2))
random.shuffle(matches)

for s1_name, s2_name in matches:
    p1, p2 = persistent_data[s1_name], persistent_data[s2_name]
    for _ in range(ROUNDS_PER_MATCH):
        m1 = get_move(s1_name, p1["my_hist"], p1["opp_hist"], p1["rounds_played"], p1["state"])
        m2 = get_move(s2_name, p2["my_hist"], p2["opp_hist"], p2["rounds_played"], p2["state"])
        p1["score"] += PAYOFFS[(m1, m2)][0]; p2["score"] += PAYOFFS[(m1, m2)][1]
        p1["my_hist"].append(m1); p1["opp_hist"].append(m2); p1["rounds_played"] += 1
        p2["my_hist"].append(m2); p2["opp_hist"].append(m1); p2["rounds_played"] += 1

# --- Results & Plotting ---
sorted_results = dict(sorted(persistent_data.items(), key=lambda item: item[1]['score'], reverse=True))
plt.style.use('seaborn-v0_8')
fig, ax = plt.subplots(figsize=(12, 6))
names, scores = list(sorted_results.keys()), [d['score'] for d in sorted_results.values()]
ax.barh(names, scores, color=plt.cm.viridis(np.linspace(0, 1, len(names))))
ax.set_title(f'Tournament Results: Decay Coefficient $\lambda={LAMBDA}$')
ax.invert_yaxis()
plt.tight_layout()
plt.show()