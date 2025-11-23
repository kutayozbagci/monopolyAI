from collections import deque
from game import SimplifiedMonopoly
from visualize import visualize_learning


def run_simulations(num_simulations=500):
    game = SimplifiedMonopoly()

    recent_results = deque(maxlen=50)

    win_rates = []

    for sim in range(1, num_simulations + 1):

        result = game.run()

        if result == "player1":
            recent_results.append(1)
        else:
            recent_results.append(0)

        if sim % 50 == 0:
            if len(recent_results) == 0:
                win_rate = 0.0
            else:
                win_rate = sum(recent_results) / len(recent_results)

            win_rates.append(win_rate)
            print(f"Episode {sim}: Win Rate = {win_rate:.2%}")

    # no epsilon for policy gradient, so just pass empty
    visualize_learning(win_rates, [])

    print(f"\nFinal Win Rate: {win_rates[-1]:.2%}")

if __name__ == "__main__":
    run_simulations(num_simulations=1000)