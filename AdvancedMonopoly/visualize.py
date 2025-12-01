import matplotlib.pyplot as plt


def visualize_learning(win_rates, winning_places):

    plt.figure(figsize=(10, 10))

    # Win rate plot
    plt.plot(win_rates, label='Win Rate')
    plt.xlabel('Training Session (per 50 games)')
    plt.ylabel('Win Rate')
    plt.title('AI Learning Progress')
    plt.ylim(0.3, 1.1)

    plt.savefig('learning_curve.png')
    plt.show()
    

    positions = list(range(32))
    plt.bar(positions, winning_places)
    plt.xlabel("Board Position")
    plt.ylabel("Times Winner Owned")
    plt.title("Winning Property Distribution")
    plt.savefig('buy_distribution.png')
    plt.show()
