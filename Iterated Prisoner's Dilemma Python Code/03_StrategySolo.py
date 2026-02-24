import random
import matplotlib.pyplot as plt
import numpy as np

# --- Configuration ---
ROUNDS = 5 # Reduced to 10 for readability in the console, change back to 200 if needed
FORGIVENESS_PROB = 0.1
PAYOFFS = {('C', 'C'): (3, 3), ('D', 'D'): (1, 1), ('D', 'C'): (5, 0), ('C', 'D'): (0, 5)}

# --- Strategy Logic Wrapper ---
class StrategyLibrary:
    @staticmethod
    def get_move(strat_name, my_hist, opp_hist, round_num, state):
        if strat_name == "AC": return 'C'
        if strat_name == "AD": return 'D'
        if strat_name == "Random": return 'C' if random.random() < 0.5 else 'D'
        if strat_name == "TFT": return 'C' if not opp_hist else opp_hist[-1]
        if strat_name == "STFT": return 'D' if not opp_hist else opp_hist[-1]
        if strat_name == "ATFT": 
            if not opp_hist: return 'C'
            return 'D' if opp_hist[-1] == 'C' else 'C'
        if strat_name == "WSLS":
            if round_num < 2: return 'C'
            def get_p(m, o):
                if (m,o) == ('C','C'): return 3
                if (m,o) == ('D','D'): return 1
                if (m,o) == ('D','C'): return 5
                return 0
            p1, p2 = get_p(my_hist[-1], opp_hist[-1]), get_p(my_hist[-2], opp_hist[-2])
            return my_hist[-1] if p1 >= p2 else ('D' if my_hist[-1] == 'C' else 'C')
        if strat_name == "Punisher": return 'D' if 'D' in opp_hist else 'C'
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

    results = []

    for opp_name in all_strats:
        c_my_hist, c_opp_hist, c_state = [], [], {}
        o_my_hist, o_opp_hist, o_state = [], [], {}
        c_total, o_total = 0, 0
        
        print(f"\n>>> MATCH: {champion_name} vs {opp_name} <<<")
        print(f"{'Round':<6} | {champion_name:<5} | {opp_name:<5} | {'Payoff'}")
        print("-" * 35)

        for r in range(ROUNDS):
            c_move = StrategyLibrary.get_move(champion_name, c_my_hist, c_opp_hist, r, c_state)
            o_move = StrategyLibrary.get_move(opp_name, o_my_hist, o_opp_hist, r, o_state)
            
            c_s, o_s = PAYOFFS[(c_move, o_move)]
            c_total += c_s
            o_total += o_s
            
            print(f"#{r+1:<4} | {c_move:<5} | {o_move:<5} | ({c_s}, {o_s})")
            
            c_my_hist.append(c_move); c_opp_hist.append(o_move)
            o_my_hist.append(o_move); o_opp_hist.append(c_move)
        
        print(f"FINAL SCORE: {champion_name}: {c_total} | {opp_name}: {o_total}")
        results.append({"opp": opp_name, "champ": c_total, "other": o_total})

    # --- Plotting ---
    plt.figure(figsize=(15, 7))
    x = np.arange(len(all_strats))
    width = 0.35

    b1 = plt.bar(x - width/2, [r['champ'] for r in results], width, label=f'{champion_name} Total', color='#2ca02c')
    b2 = plt.bar(x + width/2, [r['other'] for r in results], width, label='Opponent Total', color='#d62728')

    plt.bar_label(b1, padding=3, fontweight='bold', fontsize=9)
    plt.bar_label(b2, padding=3, fontsize=9)

    plt.xticks(x, all_strats, rotation=45, ha='right')
    plt.ylabel('Total Score')
    plt.title(f'Performance Analysis: {champion_name} vs All Strategies')
    plt.legend()
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    run_interactive_tournament()