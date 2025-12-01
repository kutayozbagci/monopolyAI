from collections import deque
from game import SimplifiedMonopoly
from visualize import visualize_learning
import os

def run_simulations(num_simulations=10000):
    game = SimplifiedMonopoly()
    
    if os.path.exists("brain_player1.pth"):
        game.player1.brain.load("brain_player1.pth")

    if os.path.exists("brain_player1.pth"):
        game.player2.brain.load("brain_player1.pth")

    recent_results = deque(maxlen=100)

    win_rates = []
    
    frozen2 = True
    frozen1 = False
    
    game.player2.brain.freeze()
    print("FREEZE PLAYER2")

    for sim in range(1, num_simulations + 1):

        result = game.run()

        if result == "player1":
            recent_results.append(1)
        else:
            recent_results.append(0)

        if sim % 100 == 0:
            if len(recent_results) == 0:
                win_rate = 0.0
            else:
                win_rate = sum(recent_results) / len(recent_results)
            win_rates.append(win_rate)
            print(f"Episode {sim}: Player1 Win Rate = {win_rate:.2%}")
            if win_rate >= 0.65 and frozen2:
                game.player1.brain.freeze()
                game.player2.brain.unfreeze()
                frozen2=False
                frozen1=True
                print("FREEZE PLAYER1")
            if win_rate <= 0.35 and frozen1:
                game.player2.brain.freeze()
                game.player1.brain.unfreeze()
                frozen1=False
                frozen2=True
                print("FREEZE PLAYER2")
                
    visualize_learning(win_rates, game.winning_places)
    game.player1.brain.save("brain_player1.pth")
    game.player2.brain.save("brain_player2.pth")
    print("Brains Saved")
    
if __name__ == "__main__":
    run_simulations(num_simulations=10000)