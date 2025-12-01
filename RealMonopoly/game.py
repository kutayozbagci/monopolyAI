import random
from player import Player

class SimplifiedMonopoly:
    def __init__(self):
        self.board = [
                -2,     # Corner 0 (GO)
                0, -4, 0,  # Set 0 (Properties 1-3)
                0, 0, 0,  # Set 1 (Properties 4-6)
                -2,     # Corner 7 (Jail)
                0, 0, 0,  # Set 2 (Properties 8-10)
                0, 0, 0,  # Set 3 (Properties 11-13)
                -3,     # Corner 14 (Free Parking)
                0, 0, 0,  # Set 4 (Properties 15-17)
                0, 0, 0,  # Set 5 (Properties 18-20)
                -2,     # Corner 21 (Go to Jail)
                0, 0, 0,  # Set 6 (Properties 22-24)
                0, -3, 0   # Set 7 (Properties 25-27)
            ]
        
        self.player1 = Player()
        self.player2 = Player()
        self.winning_places = [0] * 28
        
    def run(self):
        self.reset()
        if random.random() < 0.5:
            for i in range(150):
                #player1
                dice = self.rollDice();
                self.player1.move(self.board, dice)
                act = "nothing"
                steps = 0
                while act != "pass" and steps < 5:
                    act = self.player1.act(self.board, self.player2)
                    steps += 1
                    if self.player1.state["game_over"] == True:
                        self.switchBoard()
                        self.store_winning_places()
                        self.add_terminal_experience("player2")
                        return "player2"
                
                self.switchBoard()
                
                #player2
                dice = self.rollDice();
                self.player2.move(self.board, dice)
                act = "nothing";
                steps = 0
                while act != "pass" and steps < 5:
                    act = self.player2.act(self.board, self.player1)
                    steps += 1
                    if self.player2.state["game_over"] == True:
                        self.switchBoard() 
                        self.store_winning_places()
                        self.add_terminal_experience("player1")
                        return "player1"
                    
                self.switchBoard()
            
            winner = self.determineWinner()
            self.switchBoard()
            if winner == "player1":
                self.store_winning_places()
                self.add_terminal_experience("player1")
                
            if winner == "player2":
                self.switchBoard()
                self.store_winning_places()
                self.add_terminal_experience("player2")
            return winner
            
        else:
            for i in range(150):
                #player2
                dice = self.rollDice();
                self.player2.move(self.board, dice)
                act = "nothing";
                steps = 0
                while act != "pass" and steps < 5:
                    act = self.player2.act(self.board, self.player1)
                    steps += 1
                    if self.player2.state["game_over"] == True:
                        self.switchBoard() 
                        self.store_winning_places()
                        self.add_terminal_experience("player1")
                        return "player1"
                    
                self.switchBoard()
                
                #player1
                dice = self.rollDice();
                self.player1.move(self.board, dice)
                act = "nothing";
                steps = 0
                while act != "pass" and steps < 5:
                    act = self.player1.act(self.board, self.player2)
                    steps += 1
                    if self.player1.state["game_over"] == True:
                        self.switchBoard()
                        self.store_winning_places()
                        self.add_terminal_experience("player2")
                        return "player2"
                
                self.switchBoard()
                
            self.switchBoard()
            winner = self.determineWinner();
            self.switchBoard()
            if winner == "player1":
                self.store_winning_places()
                self.add_terminal_experience("player1")


            if winner == "player2":
                self.switchBoard()
                self.store_winning_places()
                self.add_terminal_experience("player2")

            return winner
            
    def rollDice(self):
        return random.randint(1, 4) + random.randint(1, 4)
    
    def switchBoard(self):
        self.board = [-x for x in self.board]
    
    def determineWinner(self):
        value1 = self.player1.calculateValue(self.board)
        self.switchBoard()
        value2 = self.player2.calculateValue(self.board)
        if value1 > value2:
            return "player1"
        else:
            return "player2"
    
    def reset(self):
        self.board = [
                -2,     # Corner 0 (GO)
                0, -2, 0,  # Set 0 (Properties 1-3)
                0, 0, 0,  # Set 1 (Properties 4-6)
                -2,     # Corner 7 (Jail)
                0, 0, 0,  # Set 2 (Properties 8-10)
                0, 0, 0,  # Set 3 (Properties 11-13)
                -2,     # Corner 14 (Free Parking)
                0, 0, 0,  # Set 4 (Properties 15-17)
                0, 0, 0,  # Set 5 (Properties 18-20)
                -2,     # Corner 21 (Go to Jail)
                0, 0, 0,  # Set 6 (Properties 22-24)
                0, -2, 0   # Set 7 (Properties 25-27)
            ]
        
        self.player1.state = {
            "current_cash": 1500,
            "position": 0,
            "mortgaged_properties": [],
            "turn_count": 0,
            "property_price": [0, 
                               60, 0, 60,
                               100, 100, 120, 
                               0,
                               140, 140, 160,
                               180, 180, 200,
                               0, 
                               220, 220, 240, 
                               260, 260, 280,
                               0, 
                               300, 300, 320,
                               350, 0, 400
                               ],
            "house_price": [
                                0,   50,   0,   50,      # 0–3
                               50,   50,   50,   0,      # 4–7
                              100,  100,  100,  100,     # 8–11
                              100,  100,   0,  150,      # 12–15
                              150,  150,  150,  150,     # 16–19
                              150,   0,  200,  200,      # 20–23
                              200,   0,  200,   0        # 24–27
                              ],
            "rents_4houses": [
                            [0, 0, 0, 0],          # 0 GO
                            [10, 30, 90, 160],     # 1 Brown
                            [0, 0, 0, 0],          # 2
                            [20, 60, 180, 320],    # 3 Brown
                            [30, 90, 270, 400],    # 4 Light Blue
                            [30, 90, 270, 400],    # 5 Light Blue
                            [40, 100, 300, 450],   # 6 Light Blue
                            [0, 0, 0, 0],          # 7 Jail
                            [50, 150, 450, 625],   # 8 Pink
                            [50, 150, 450, 625],   # 9 Pink
                            [60, 180, 500, 700],   # 10 Pink
                            [70, 200, 550, 750],   # 11 Orange
                            [70, 200, 550, 750],   # 12 Orange
                            [80, 220, 600, 800],   # 13 Orange
                            [0, 0, 0, 0],          # 14 Free Parking
                            [90, 250, 700, 875],   # 15 Red
                            [90, 250, 700, 875],   # 16 Red
                            [100, 300, 750, 925],  # 17 Red
                            [110, 330, 800, 975],  # 18 Yellow
                            [110, 330, 800, 975],  # 19 Yellow
                            [120, 360, 850, 1025], # 20 Yellow
                            [0, 0, 0, 0],          # 21 Go to Jail
                            [130, 390, 900, 1100], # 22 Green
                            [130, 390, 900, 1100], # 23 Green
                            [150, 450, 1000, 1200],# 24 Green
                            [175, 500, 1100, 1300],# 25 Dark Blue
                            [0, 0, 0, 0],          # 26
                            [200, 600, 1400, 1700] # 27 Dark Blue
                        ],
            "houses": [0] * 28,
            "go_reward": 200,
            "game_over": False
        }
        
        
        self.player2.state = {
            "current_cash": 1500,
            "position": 0,
            "mortgaged_properties": [],
            "turn_count": 0,
            "property_price": [0, 
                               60, 0, 60,
                               100, 100, 120, 
                               0,
                               140, 140, 160,
                               180, 180, 200,
                               0, 
                               220, 220, 240, 
                               260, 260, 280,
                               0, 
                               300, 300, 320,
                               350, 0, 400
                               ],
            "house_price": [
                                0,   50,   0,   50,      # 0–3
                               50,   50,   50,   0,      # 4–7
                              100,  100,  100,  100,     # 8–11
                              100,  100,   0,  150,      # 12–15
                              150,  150,  150,  150,     # 16–19
                              150,   0,  200,  200,      # 20–23
                              200,   0,  200,   0        # 24–27
                              ],
            "rents_4houses": [
                            [0, 0, 0, 0],          # 0 GO
                            [10, 30, 90, 160],     # 1 Brown
                            [0, 0, 0, 0],          # 2
                            [20, 60, 180, 320],    # 3 Brown
                            [30, 90, 270, 400],    # 4 Light Blue
                            [30, 90, 270, 400],    # 5 Light Blue
                            [40, 100, 300, 450],   # 6 Light Blue
                            [0, 0, 0, 0],          # 7 Jail
                            [50, 150, 450, 625],   # 8 Pink
                            [50, 150, 450, 625],   # 9 Pink
                            [60, 180, 500, 700],   # 10 Pink
                            [70, 200, 550, 750],   # 11 Orange
                            [70, 200, 550, 750],   # 12 Orange
                            [80, 220, 600, 800],   # 13 Orange
                            [0, 0, 0, 0],          # 14 Free Parking
                            [90, 250, 700, 875],   # 15 Red
                            [90, 250, 700, 875],   # 16 Red
                            [100, 300, 750, 925],  # 17 Red
                            [110, 330, 800, 975],  # 18 Yellow
                            [110, 330, 800, 975],  # 19 Yellow
                            [120, 360, 850, 1025], # 20 Yellow
                            [0, 0, 0, 0],          # 21 Go to Jail
                            [130, 390, 900, 1100], # 22 Green
                            [130, 390, 900, 1100], # 23 Green
                            [150, 450, 1000, 1200],# 24 Green
                            [175, 500, 1100, 1300],# 25 Dark Blue
                            [0, 0, 0, 0],          # 26
                            [200, 600, 1400, 1700] # 27 Dark Blue
                        ],
            "houses": [0] * 28,
            "go_reward": 200,
            "game_over": False
        }
        
    def store_winning_places(self):
        for i in range(len(self.board)):
            if self.board[i] == 1:
                self.winning_places[i] += 1

    def add_terminal_experience(self, winner_str):
        """
        Add one terminal transition for winner and loser.
        Uses a dummy 'pass' action; done=1.0 so next_q term is zero.
        """
        winner = self.player1 if winner_str == "player1" else self.player2
        loser  = self.player1 if winner_str == "player2" else self.player2
        
        win_reward=250.0
        lose_reward=-250.0

        # board is currently in perspective of the player whose turn just finished
        # so for that player we can use self.board directly
        board_for_winner = self.board # same positions but winner’s perspective
        board_for_loser = [-x for x in self.board]

        s_win = winner.encode_state(board_for_winner)
        s_lose = loser.encode_state(board_for_loser)

        done = 1.0
        all_actions = ["buy", "mortgage", "unmortgage", "pass", "house"]  # ["buy", "mortgage", "unmortgage", "pass", "house"]

        # winner: positive terminal reward
        winner.brain.remember(
            s_win,
            "pass",          # dummy action
            win_reward,
            s_win,           # next_state (ignored because done=1)
            done,
            all_actions
        )

        # loser: negative terminal reward
        loser.brain.remember(
            s_lose,
            "pass",
            lose_reward,
            s_lose,
            done,
            all_actions
        )

        
