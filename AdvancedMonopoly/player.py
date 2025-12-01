from algorithm import DRLagent
import numpy as np
import random

"""
Created on Sun Nov 23 14:49:30 2025

@author: kutay
"""

class Player():
    def __init__(self):
        self.state = {
            "current_cash": 1500,
            "position": 0,
            "mortgaged_properties": [],
            "turn_count": 0,
            "property_price": [0, 60, 0, 60, 0, 100, 0, 100, 120, 0, 140, 0, 140, 160, 180, 0, 180, 200, 0, 220, 220, 0, 240, 260, 260, 0, 280, 0, 300, 300, 0, 320, 0, 350, 0, 400],
            "mortgage_value": 50,
            "unmortgage_cost": 60,
            "default_rents": [0, 2, 0, 4, 0, 6, 0, 6, 8, 0, 10, 0, 10, 12, 14, 0, 14, 16, 0, 18, 18, 0, 20, 22, 22, 0, 24, 0, 26, 26, 0, 28, 0, 35, 0, 50],
            "house costs": [
                0, 
                50, 0, 50, 0, 
                50, 0, 50, 50, 
                0,
                100, 0, 100, 100, 
                100, 0, 100, 100, 
                0,
                150, 150, 0, 150,
                150, 150, 0, 150,
                0,
                200, 200, 0, 200, 
                0, 200, 0, 200
            ],
            "house rent": [
                [0,0,0,0,0],     # 0 Go
                [10,30,90,160,250],  # 1 Brown
                [0,0,0,0,0],     # 2 
                [20,60,180,320,450], # 3 Brown
                [0,0,0,0,0],     # 4 Tax
                [30,90,270,400,550], # 5 Light Blue
                [0,0,0,0,0],     # 6 
                [30,90,270,400,550], # 7 Light Blue
                [40,100,300,450,600],# 8 Light Blue
                [0,0,0,0,0],     # 9 Jail
                [50,150,450,625,750],#10 Pink
                [0,0,0,0,0],     #11 
                [50,150,450,625,750],#12 Pink
                [60,180,500,700,900],#13 Pink
                [70,200,550,750,950],#14 Orange
                [0,0,0,0,0],     #15 
                [70,200,550,750,950],#16 Orange
                [80,220,600,800,1000],#17 Orange
                [0,0,0,0,0],     #18 Free parking
                [90,250,700,875,1050],#19 Red
                [90,250,700,875,1050],#20 Red
                [0,0,0,0,0],     #21 
                [100,300,750,925,1100],#22 Red
                [110,330,800,975,1150],#23 Yellow
                [110,330,800,975,1150],#24 Yellow
                [110,330,800,975,1150],#25 Yellow
                [0,0,0,0,0],     #26 
                [120,360,850,1025,1200],#27 Yellow
                [0,0,0,0,0],     #28 
                [130,390,900,1100,1275],#29 Green
                [130,390,900,1100,1275],#30 Green
                [0,0,0,0,0],     #31 
                [150,450,1000,1200,1400],#32 Green
                [0,0,0,0,0],     #33 
                [175,500,1100,1300,1500],#34 Dark Blue
                [0,0,0,0,0]      #35 
            ],
            "go_reward": 200,
            "game_over": False
        }
        
        
        self.brain = DRLagent()
        
    def move(self, board, die):
        newPosition = (self.state["position"] + die) % 28
        
        if newPosition < self.state["position"]:
            self.state["current_cash"] += self.state["go_reward"] 
        
        if newPosition == 27:
            newPosition = 9
            self.state["current_cash"] -= 50
        
        if newPosition in [6, 15, 25]:
            oldNew = newPosition
            all_properties = [1,3,5,7,8,10,12,13,14,16,17,19,20,22,23,24,26,28,29,31,33,35]
            newPosition = random.choice(all_properties)
            if newPosition < oldNew:
                self.state["current_cash"] += self.state["go_reward"] 
        
        if newPosition in [2, 11, 21, 30]:
            amount = random.random() * 50
            if random.random() < 0.5:
                amount = -amount
            self.state["current_cash"] += amount
        
        if newPosition in [4, 32]:
            self.state["current_cash"] -= 100
            
        self.state["position"] = newPosition
        
        
    def act(self, board, opponent):
        old_value = self.calculateValue(board)
        property_status = board[self.state["position"]]
        valid_actions = ["pass"]
        
        if property_status in [2, 3, 4, 5, -2, -3, -4, -5]:
            valid_actions = ["pass", "mortgage", "unmortgage"]
            if self.can_mortgage(board) == False:
                valid_actions.remove("mortgage")
            if self.can_unmortgage() == False:
                valid_actions.remove("unmortgage")
            
        if property_status == 0:
            valid_actions = ["buy", "pass", "mortgage", "unmortgage"]
            if self.state["current_cash"] < self.state["property_price"]:
                valid_actions.remove("buy")
            if self.can_mortgage(board) == False:
                valid_actions.remove("mortgage")
            if self.can_unmortgage() == False:
                valid_actions.remove("unmortgage")
            
        if property_status == 1:
            valid_actions = ["pass", "mortgage", "unmortgage", "house"]
            if self.can_mortgage(board) == False:
                valid_actions.remove("mortgage")
            if self.can_unmortgage() == False:
                valid_actions.remove("unmortgage")
                
        if property_status == -1:
            if self.state["position"] not in opponent.state["mortgaged_properties"]:
                while self.can_pay_rent(board, opponent) == False:
                    if self.can_mortgage(board) == False:
                        self.state["game_over"] = True
                        return "fuck"
                    self.mortgage(board)
                self.pay_rent(board, opponent)
            valid_actions = ["pass", "mortgage", "unmortgage"]
            if self.can_mortgage(board) == False:
                valid_actions.remove("mortgage")
            if self.can_unmortgage() == False:
                valid_actions.remove("unmortgage")
    
        state_vec = self.encode_state(board) 
        choice = self.brain.choose(state_vec, valid_actions)

        if choice == "buy":
            self.buy(board)
        elif choice == "mortgage":
            self.mortgage(board)
        elif choice == "unmortgage":
            self.unmortgage(board)
        elif choice == "pass":
            pass

        new_value = self.calculateValue(board)
        reward = new_value - old_value
        self.brain.store_reward(reward)
        self.state["turn_count"] += 1
        return choice
    
    def can_mortgage(self, board):
        count = 0
        for i in board:
            if i == 1:
                count+=1
        return count > len(self.state["mortgaged_properties"])    

    def can_unmortgage(self):
        return len(self.state["mortgaged_properties"]) > 0   

    def can_pay_rent(self, board, opponent):
        return (self.state["current_cash"] - self.calculate_rent(board, opponent)) > 0
        
    def calculate_rent(self, board, opponent):
        pos = self.state["position"]
        sets = self.get_property_sets()
        THEset = []
        for i in sets:
            if pos in i:
                THEset = i
                break
        count = 0
        for k in THEset:
            if board[k] == -1 and k not in opponent.state["mortgaged_properties"]:
                count += 1
        
        if count == 1:
            return self.state["rent_for_one_card"]
        if count == 2:
            return self.state["rent_for_two_card"]
        if count == 3:
            return self.state["rent_for_three_card"]
        
    def pay_rent(self, board, opponent):
        rent = self.calculate_rent(board, opponent)
        self.state["current_cash"] -= rent
        opponent.state["current_cash"] += rent
        
    def buy(self, board):
        pos = self.state["position"]
        board[pos] = 1
        self.state["current_cash"] -= self.state["property_price"]
    
    def mortgage(self, board):
        for i in range(len(board)):
            if board[i] == 1 and i not in self.state["mortgaged_properties"]:
                self.state["mortgaged_properties"].append(i);
                self.state["current_cash"] += self.state["mortgage_value"]
                break
    
    def unmortgage(self, board):
        for i in range(len(board)):
            if board[i] == 1 and i in self.state["mortgaged_properties"]:
                self.state["mortgaged_properties"].remove(i);
                self.state["current_cash"] -= self.state["unmortgage_cost"]
                break
                
    def get_property_sets(self):
        """Returns 8 sets of 3 properties each (ignoring corners)"""
        return [
            [1, 3], [5, 7, 8],        # Around corner 0
            [10, 12, 13], [14, 16, 17],    # Around corner 7
            [19, 20, 22], [23, 24, 26],  # Around corner 14
            [28, 29, 31], [33, 35]   # Around corner 21
        ]
    
    def encode_state(self, board):
        board_vec = np.array(board, dtype=np.float32)

        extra = np.array([
            self.state["current_cash"] / 2000.0,
            self.state["position"] / 32.0,
            len(self.state["mortgaged_properties"]) / 36.0,
            self.state["turn_count"] / 100.0
        ], dtype=np.float32)

        return np.concatenate([board_vec, extra])
    
    def calculateValue(self, board):
        value = 0
        value += self.state["current_cash"]
        value += len(self.state["mortgaged_properties"]) * 25
        
        sets = self.get_property_sets()
        
        unmortgaged = []
        for i in range(len(board)):
            if board[i] == 1 and i not in self.state["mortgaged_properties"]:
                unmortgaged.append(i)
        
        for pos in unmortgaged:
            THEset = []
            for i in sets:
                if pos in i:
                    THEset = i
                    break
            count = 0
            for k in THEset:
                if board[k] == 1:
                    count += 1
            if count == 1:
                value += 75
            if count == 2:
                value += 150
            if count == 3:
                value += 300
            
        return value
    
            
    def can_house():
        
        
    def has_houses():
    
    def sell_house():