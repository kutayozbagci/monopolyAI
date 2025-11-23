import matplotlib.pyplot as plt


def visualize_learning(win_rates, epsilons):

    plt.figure(figsize=(10, 10))

    # Win rate plot
    plt.plot(win_rates, label='Win Rate')
    plt.xlabel('Training Session (per 50 games)')
    plt.ylabel('Win Rate')
    plt.title('AI Learning Progress')
    plt.ylim(0.3, 1.1)

    plt.savefig('learning_curve.png')
    plt.show()
