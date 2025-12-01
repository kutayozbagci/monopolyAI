import random
from player import Player

class SimplifiedMonopoly:
    def __init__(self):
        self.board = [
                -2,       # Corner 0 (GO)
                0, -4, 0, -5,  # Set 0 (Properties 1-3)
                0, -3, 0, 0,  # Set 1 (Properties 5-7)
                -2,       # Corner 9 (Jail)
                0, -4, 0, 0,  # Set 2 (Properties 9-11)
                0, -3, 0, 0,  # Set 3 (Properties 13-15)
                -2,       # Corner 18 (Free Parking)
                0, 0, -4, 0,  # Set 4 (Properties 17-19)
                0, 0, -3, 0,  # Set 5 (Properties 21-23)
                -2,       # Corner 27 (Go to Jail)
                0, 0, -4, 0,  # Set 6 (Properties 25-27)
                -5, 0, -4, 0   # Set 7 (Properties 29-31)
            ]
        
        self.player1 = Player()
        self.player2 = Player()
        self.winning_places = [0] * 36
        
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
                            self.player1.brain.rewards[-1] -= 1000
                        if self.player2.brain.rewards:
                            self.player2.brain.rewards[-1] += 1000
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
                            self.player1.brain.rewards[-1] += 1000
                        if self.player2.brain.rewards:
                            self.player2.brain.rewards[-1] -= 1000
                        self.player1.brain.finish_episode()
                        self.player2.brain.finish_episode()
                        self.store_winning_places()
                        return "player1"
                    
                self.switchBoard()
            
            winner = self.determineWinner();
            if winner == "player1":
                self.store_winning_places()
                
                if self.player1.brain.rewards:
                    self.player1.brain.rewards[-1] += 1000
                if self.player2.brain.rewards:
                    self.player2.brain.rewards[-1] -= 1000
            if winner == "player2":
                self.switchBoard()
                self.store_winning_places()

                if self.player1.brain.rewards:
                    self.player1.brain.rewards[-1] -= 1000
                if self.player2.brain.rewards:
                    self.player2.brain.rewards[-1] += 1000
            
            self.player1.brain.finish_episode()
            self.player2.brain.finish_episode()
            
            return winner
            
        else:
            for i in range(250):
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
                            self.player1.brain.rewards[-1] += 1000
                        if self.player2.brain.rewards:
                            self.player2.brain.rewards[-1] -= 1000
                        self.player1.brain.finish_episode()
                        self.player2.brain.finish_episode()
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
                            self.player1.brain.rewards[-1] -= 1000
                        if self.player2.brain.rewards:
                            self.player2.brain.rewards[-1] += 1000
                        self.player1.brain.finish_episode()
                        self.player2.brain.finish_episode()
                        self.switchBoard()
                        self.store_winning_places()
                        return "player2"
                
                self.switchBoard()
                
            self.switchBoard()
            winner = self.determineWinner();
            if winner == "player1":
                self.store_winning_places()
                
                if self.player1.brain.rewards:
                    self.player1.brain.rewards[-1] += 1000
                if self.player2.brain.rewards:
                    self.player2.brain.rewards[-1] -= 1000

            if winner == "player2":
                self.switchBoard()
                self.store_winning_places()
                
                if self.player1.brain.rewards:
                    self.player1.brain.rewards[-1] -= 1000
                if self.player2.brain.rewards:
                    self.player2.brain.rewards[-1] += 1000
                    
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
                -2,       # Corner 0 (GO)
                0, -4, 0, -5,  # Set 0 (Properties 1-3)
                0, -3, 0, 0,  # Set 1 (Properties 5-7)
                -2,       # Corner 9 (Jail)
                0, -4, 0, 0,  # Set 2 (Properties 9-11)
                0, -3, 0, 0,  # Set 3 (Properties 13-15)
                -2,       # Corner 18 (Free Parking)
                0, 0, -4, 0,  # Set 4 (Properties 17-19)
                0, 0, -3, 0,  # Set 5 (Properties 21-23)
                -2,       # Corner 27 (Go to Jail)
                0, 0, -4, 0,  # Set 6 (Properties 25-27)
                -5, 0, -4, 0   # Set 7 (Properties 29-31)
            ]
        
        self.player1.state = {
            "current_cash": 1500,
            "position": 0,
            "mortgaged_properties": [],
            "turn_count": 0,
            "property_price": 100,
            "mortgage_value": 50,
            "unmortgage_cost": 60,
            "rent_for_one_card": 15,
            "rent_for_two_card": 30,
            "rent_for_three_card": 70,
            "go_reward": 100,
            "game_over": False
        }
        
        self.player2.state = {
            "current_cash": 1500,
            "position": 0,
            "mortgaged_properties": [],
            "turn_count": 0,
            "property_price": 100,
            "mortgage_value": 50,
            "unmortgage_cost": 60,
            "rent_for_one_card": 15,
            "rent_for_two_card": 30,
            "rent_for_three_card": 70,
            "go_reward": 100,
            "game_over": False
        }
        
        
    def store_winning_places(self):
        for i in range(len(self.board)):
            if self.board[i] == 1:
                self.winning_places[i] += 1
    
        
        
