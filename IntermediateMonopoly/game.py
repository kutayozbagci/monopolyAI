import random
from player import Player

class SimplifiedMonopoly:
    def __init__(self):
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
        
        self.player1 = Player()
        self.player2 = Player()
        self.winning_places = [0] * 28
        
    def run(self):
        self.reset()
        if random.random() < 0.5:
            for i in range(100):
                #player1
                dice = self.rollDice();
                self.player1.move(self.board, dice)
                act = "nothing"
                steps = 0
                while act != "pass" and steps < 5:
                    act = self.player1.act(self.board, self.player2)
                    steps += 1
                    if self.player1.state["game_over"] == True:
                        if self.player1.brain.rewards:
                            self.player1.brain.rewards[-1] -= 100
                        if self.player2.brain.rewards:
                            self.player2.brain.rewards[-1] += 100
                        self.player1.brain.finish_episode()
                        self.player2.brain.finish_episode()
                        self.switchBoard()
                        self.store_winning_places()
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
                        if self.player1.brain.rewards:
                            self.player1.brain.rewards[-1] += 100
                        if self.player2.brain.rewards:
                            self.player2.brain.rewards[-1] -= 100
                        self.player1.brain.finish_episode()
                        self.player2.brain.finish_episode()
                        self.switchBoard() 
                        self.store_winning_places()
                        return "player1"
                    
                self.switchBoard()
            
            winner = self.determineWinner()
            self.switchBoard()
            if winner == "player1":
                self.store_winning_places()
                
                if self.player1.brain.rewards:
                    self.player1.brain.rewards[-1] += 100
                if self.player2.brain.rewards:
                    self.player2.brain.rewards[-1] -= 100
            if winner == "player2":
                self.switchBoard()
                self.store_winning_places()

                if self.player1.brain.rewards:
                    self.player1.brain.rewards[-1] -= 100
                if self.player2.brain.rewards:
                    self.player2.brain.rewards[-1] += 100
            
            self.player1.brain.finish_episode()
            self.player2.brain.finish_episode()
            
            return winner
            
        else:
            for i in range(100):
                #player2
                dice = self.rollDice();
                self.player2.move(self.board, dice)
                act = "nothing";
                steps = 0
                while act != "pass" and steps < 5:
                    act = self.player2.act(self.board, self.player1)
                    steps += 1
                    if self.player2.state["game_over"] == True:
                        if self.player1.brain.rewards:
                            self.player1.brain.rewards[-1] += 100
                        if self.player2.brain.rewards:
                            self.player2.brain.rewards[-1] -= 100
                        self.player1.brain.finish_episode()
                        self.player2.brain.finish_episode()
                        self.switchBoard() 
                        self.store_winning_places()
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
                        if self.player1.brain.rewards:
                            self.player1.brain.rewards[-1] -= 100
                        if self.player2.brain.rewards:
                            self.player2.brain.rewards[-1] += 100
                        self.player1.brain.finish_episode()
                        self.player2.brain.finish_episode()
                        self.switchBoard()
                        self.store_winning_places()
                        return "player2"
                
                self.switchBoard()
                
            self.switchBoard()
            winner = self.determineWinner();
            self.switchBoard()
            if winner == "player1":
                self.store_winning_places()
                
                if self.player1.brain.rewards:
                    self.player1.brain.rewards[-1] += 100
                if self.player2.brain.rewards:
                    self.player2.brain.rewards[-1] -= 100

            if winner == "player2":
                self.switchBoard()
                self.store_winning_places()
                
                if self.player1.brain.rewards:
                    self.player1.brain.rewards[-1] -= 100
                if self.player2.brain.rewards:
                    self.player2.brain.rewards[-1] += 100
                    
            self.player1.brain.finish_episode()
            self.player2.brain.finish_episode()
            
            return winner
            
    def rollDice(self):
        return random.randint(1, 6) + random.randint(1, 6)
    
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
            "go_reward": 200,
            "game_over": False
        }
        
    def store_winning_places(self):
        for i in range(len(self.board)):
            if self.board[i] == 1:
                self.winning_places[i] += 1
        
