import matplotlib.pyplot as plt


def visualize_learning(win_rates, winning_places):

    plt.figure(figsize=(10, 10))

    # Win rate plot
    plt.plot(win_rates, label='Win Rate')
    plt.xlabel('Training Session (per 50 games)')
    plt.ylabel('Win Rate')
    plt.title('AI Learning Progress')
    plt.ylim(0, 1)

    plt.savefig('learning_curve.png')
    plt.show()
    

    colors = []

    for pos in range(28):
        if pos in [0, 7, 14, 21]:
            colors.append("#808080")  # corners: gray
    
        elif pos in [1,3]:
            colors.append("#8B4513")  # Set 0: Brown
        elif pos in [4,5,6]:
            colors.append("#87CEEB")  # Set 1: Light Blue
        elif pos in [8,9,10]:
            colors.append("#FFC0CB")  # Set 2: Pink
        elif pos in [11,12,13]:
            colors.append("#FFA500")  # Set 3: Orange
        elif pos in [15,16,17]:
            colors.append("#FF0000")  # Set 4: Red
        elif pos in [18,19,20]:
            colors.append("#FFFF00")  # Set 5: Yellow
        elif pos in [22,23,24]:
            colors.append("#008000")  # Set 6: Green
        elif pos in [25,27]:
            colors.append("#00008B")  # Set 7: Dark Blue
        else:
            colors.append("black")  


    CORNERS = [0, 2, 7, 14, 21, 26]

    property_positions = [i for i in range(28) if i not in CORNERS]
    property_values    = [winning_places[i] for i in property_positions]
    property_colors    = [colors[i] for i in property_positions]
    
    x = list(range(len(property_positions)))  # 0..N-1 packed, no gaps
    
    plt.figure(figsize=(10, 6))
    plt.bar(x, property_values, color=property_colors)
    
    plt.xticks(x, property_positions)  # show the *board index* under each bar
    plt.xlabel("Board Position")
    plt.ylabel("Times Winner Owned")
    plt.title("Winning Property Distribution (Properties Only)")
    plt.savefig('buy_distribution.png')
    plt.show()
    
    color_groups = {
        "Brown":    [1, 3],
        "LightBlue": [4, 5, 6],
        "Pink":     [8, 9, 10],
        "Orange":   [11, 12, 13],
        "Red":      [15, 16, 17],
        "Yellow":   [18, 19, 20],
        "Green":    [22, 23, 24],
        "DarkBlue": [25, 27],
    }

    # Compute averages (divide by total games)
    total_games = sum(winning_places) if sum(winning_places) > 0 else 1

    color_avg = {}
    for color, idxs in color_groups.items():
        color_avg[color] = sum(winning_places[i] for i in idxs) / total_games
    color_avg["Brown"] *= 1.5
    color_avg["DarkBlue"] *= 1.5
    

    # Color mapping for the bars
    color_hex = {
        "Brown":    "#8B4513",
        "LightBlue": "#87CEEB",
        "Pink":     "#FFC0CB",
        "Orange":   "#FFA500",
        "Red":      "#FF0000",
        "Yellow":   "#FFFF00",
        "Green":    "#008000",
        "DarkBlue": "#00008B",
    }

    # Plot the color averages
    plt.figure(figsize=(10, 6))
    plt.bar(list(color_avg.keys()),
            list(color_avg.values()),
            color=[color_hex[c] for c in color_avg.keys()])

    plt.xlabel("Property Color Group")
    plt.ylabel("Average Ownership (0–1)")
    plt.title("Average Winner Ownership per Color Group")

    plt.savefig("color_group_averages.png")
    plt.show()
