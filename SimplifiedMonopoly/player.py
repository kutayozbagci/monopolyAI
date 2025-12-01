from algorithm import DRLagent
import numpy as np

"""
Created on Sun Nov 23 14:49:30 2025

@author: kutay
"""

class Player():
    def __init__(self):
        self.state = {
            "current_cash": 800,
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
        
        self.brain = DRLagent()
                
    def move(self, board, die):
        newPosition = (self.state["position"] + die) % 28
        
        if newPosition < self.state["position"]:
            self.state["current_cash"] += self.state["go_reward"] 
        
        if newPosition == 21:
            newPosition = 7
            self.state["current_cash"] -= 50
            
        self.state["position"] = newPosition
        
        
    def act(self, board, opponent):
        old_value = self.calculateValue(board)
        property_status = board[self.state["position"]]
        valid_actions = ["pass"]
        
        if property_status == -2 or property_status == 2:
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
            valid_actions = ["pass", "mortgage", "unmortgage"]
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
            [1, 2, 3], [4, 5, 6],        # Around corner 0
            [8, 9, 10], [11, 12, 13],    # Around corner 7
            [15, 16, 17], [18, 19, 20],  # Around corner 14
            [22, 23, 24], [25, 26, 27]   # Around corner 21
        ]
    
    def encode_state(self, board):
        board_vec = np.array(board, dtype=np.float32)

        extra = np.array([
            self.state["current_cash"] / 2000.0,
            self.state["position"] / 28.0,
            len(self.state["mortgaged_properties"]) / 28.0,
            self.state["turn_count"] / 500.0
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
    