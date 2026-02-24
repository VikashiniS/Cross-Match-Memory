import random
import matplotlib.pyplot as plt
import numpy as np

# --- Configuration ---
ROUNDS = 200
FORGIVENESS_PROB = 0.1
PAYOFFS = {('C', 'C'): (3, 3), ('D', 'D'): (1, 1), ('D', 'C'): (5, 0), ('C', 'D'): (0, 5)}

# --- Strategy Logic Wrapper ---
class StrategyLibrary:
    @staticmethod
    def get_move(strat_name, my_hist, opp_hist, round_num, state):
        # 1. AC
        if strat_name == "AC": return 'C'
        # 2. AD
        if strat_name == "AD": return 'D'
        # 3. Random
        if strat_name == "Random": return 'C' if random.random() < 0.5 else 'D'
        # 4. TFT
        if strat_name == "TFT": return 'C' if not opp_hist else opp_hist[-1]
        # 5. STFT
        if strat_name == "STFT": return 'D' if not opp_hist else opp_hist[-1]
        # 6. ATFT
        if strat_name == "ATFT": 
            if not opp_hist: return 'C'
            return 'D' if opp_hist[-1] == 'C' else 'C'
        # 7. WSLS
        if strat_name == "WSLS":
            if round_num < 2: return 'C'
            def get_p(m, o):
                if (m,o) == ('C','C'): return 3
                if (m,o) == ('D','D'): return 1
                if (m,o) == ('D','C'): return 5
                return 0
            p1, p2 = get_p(my_hist[-1], opp_hist[-1]), get_p(my_hist[-2], opp_hist[-2])
            return my_hist[-1] if p1 >= p2 else ('D' if my_hist[-1] == 'C' else 'C')
        # 8. Punisher (Grim)
        if strat_name == "Punisher": return 'D' if 'D' in opp_hist else 'C'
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
        # 10. Pattern Detector (PD)
        if strat_name == "PD":
            if round_num < 4: return ['C', 'D', 'C', 'C'][round_num]
            return opp_hist[-1] if 'D' in opp_hist[:4] else 'D'
        # 11. Tester
        if strat_name == "Tester":
            if round_num == 0: return 'D'
            if round_num == 1: return 'C'
            return opp_hist[-1] if opp_hist[1] == 'D' else 'D'
        # 12. Majority
        if strat_name == "Majority":
            if not opp_hist: return 'C'
            return 'C' if opp_hist.count('C') >= opp_hist.count('D') else 'D'
        # 13. Exploit Majority
        if strat_name == "Exploit Majority":
            if not opp_hist: return 'D'
            return 'C' if opp_hist.count('D') > opp_hist.count('C') else 'D'
        return 'D'

# --- Main Application ---
def run_interactive_tournament():
    all_strats = ["AC", "AD", "Random", "TFT", "STFT", "ATFT", 
                  "WSLS", "Punisher", "Forgiving Punisher", "PD", "Tester", 
                  "Majority", "Exploit Majority"]
    
    print("\n--- Available Strategies ---")
    for i, s in enumerate(all_strats, 1):
        print(f"{i}. {s}")
    
    try:
        choice = int(input(f"\nSelect the Champion strategy number (1-{len(all_strats)}): ")) - 1
        champion_name = all_strats[choice]
    except (ValueError, IndexError):
        print("Invalid choice. Defaulting to TFT.")
        champion_name = "TFT"

    # --- RANDOMIZATION STEP ---
    # Create a copy of the list to shuffle, so we don't mess up the original menu order
    opponents = list(all_strats)
    random.shuffle(opponents)

    results = []
    print(f"\n--- Result: {champion_name} vs All (Random Order) ---")
    print(f"{'Opponent':<20} | {champion_name:<10} | {'Opp':<6} | {'Margin'}")
    print("-" * 60)

    for opp_name in opponents:
        c_my_hist, c_opp_hist, c_state = [], [], {}
        o_my_hist, o_opp_hist, o_state = [], [], {}
        c_total, o_total = 0, 0
        
        for r in range(ROUNDS):
            c_move = StrategyLibrary.get_move(champion_name, c_my_hist, c_opp_hist, r, c_state)
            o_move = StrategyLibrary.get_move(opp_name, o_my_hist, o_opp_hist, r, o_state)
            
            c_s, o_s = PAYOFFS[(c_move, o_move)]
            c_total += c_s
            o_total += o_s
            
            c_my_hist.append(c_move); c_opp_hist.append(o_move)
            o_my_hist.append(o_move); o_opp_hist.append(c_move)
        
        results.append({"opp": opp_name, "champ": c_total, "other": o_total})
        print(f"{opp_name:<20} | {c_total:<10} | {o_total:<6} | {c_total - o_total:+}")

    # --- Plotting ---
    plt.figure(figsize=(15, 7))
    x = np.arange(len(all_strats))
    width = 0.35

    b1 = plt.bar(x - width/2, [r['champ'] for r in results], width, label=f'{champion_name} Score', color='#2ca02c')
    b2 = plt.bar(x + width/2, [r['other'] for r in results], width, label='Opponent Score', color='#d62728')

    plt.bar_label(b1, padding=3, fontweight='bold', fontsize=8)
    plt.bar_label(b2, padding=3, fontweight='bold', fontsize=8)

    # CRITICAL UPDATE: Use the randomized names from 'results' for the x-axis labels
    # otherwise the labels will not match the bars.
    plt.xticks(x, [r['opp'] for r in results], rotation=45, ha='right')
    
    plt.ylabel('Total Score')
    plt.title(f'Performance Analysis: {champion_name} against the Field (Randomized Order)')
    plt.legend()
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    run_interactive_tournament()