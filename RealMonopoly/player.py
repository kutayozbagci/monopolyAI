from algorithm import DQNAgent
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
                                0,   50,   0,    50,      # 0–3
                               50,   50,   50,    0,      # 4–7
                              100,  100,  100,  100,     # 8–11
                              100,  100,   0,   150,      # 12–15
                              150,  150,  150,  150,     # 16–19
                              150,    0,  200,  200,      # 20–23
                              200,    0,  200,    0        # 24–27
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
        
        self.brain = DQNAgent()
        
        self.count = 0
        self.count_sold = 0
                
    def move(self, board, die):
        if random.random() < 0.005:
            newPosition = 7
            self.state["current_cash"] -= 50
            self.state["position"] = newPosition
            return
        
        newPosition = (self.state["position"] + die) % 28
        
        if newPosition < self.state["position"]:
            self.state["current_cash"] += self.state["go_reward"] 
            
        if newPosition == 21: # jail 
            newPosition = 7
            self.state["current_cash"] -= 50
            
        if newPosition == 2:  #  comuntiy chest
            money = random.uniform(-100, 200)
            self.state["current_cash"] += money
        
        if newPosition in [14, 26] and random.random() <= 0.3: # chance
            options = [0, 8, 17, 27]
            if newPosition == 14:
                options.append(11)
            else:
                options.append(23)
            newPosition = random.choice(options)
            
        self.state["position"] = newPosition
        
    def act(self, board, opponent):
        old_value = self.calculateValue(board)
        property_status = board[self.state["position"]]
        valid_actions = ["pass"]
        
        if property_status in [-2, 2, -3, 3, -4, 4]:
            valid_actions = ["pass", "mortgage", "unmortgage"]
            if self.can_mortgage(board) == False:
                valid_actions.remove("mortgage")
            if self.can_unmortgage() == False:
                valid_actions.remove("unmortgage")
            
        if property_status == 0:
            valid_actions = ["buy", "pass", "mortgage", "unmortgage"]
            price = self.state["property_price"][self.state["position"]]
            if self.state["current_cash"] < price:
                valid_actions.remove("buy")
            if self.can_mortgage(board) == False:
                valid_actions.remove("mortgage")
            if self.can_unmortgage() == False:
                valid_actions.remove("unmortgage")
            
        if property_status == 1:
            valid_actions = ["pass", "mortgage", "unmortgage", "house"]
            if self.can_buy_house(board) == False:
                valid_actions.remove("house")
            if self.can_mortgage(board) == False:
                valid_actions.remove("mortgage")
            if self.can_unmortgage() == False:
                valid_actions.remove("unmortgage")
            
        if property_status == -1:
            if self.state["position"] not in opponent.state["mortgaged_properties"]:
                while self.can_pay_rent(board, opponent) == False:
                    if self.can_sell_house(board) == False:
                        break
                    self.sell_house(board)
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
        elif choice == "house":
            self.buy_house()
            self.count += 1
        elif choice == "mortgage":
            self.mortgage(board)
        elif choice == "unmortgage":
            self.unmortgage(board)
        
        new_value = self.calculateValue(board)
        reward = new_value - old_value
        next_state_vec = self.encode_state(board)
        done = 0.0
        next_valid_actions = ["buy", "mortgage", "unmortgage", "pass", "house"]
        
        self.brain.remember(
            state_vec,
            choice,
            reward,
            next_state_vec,
            done,
            next_valid_actions
        )
        self.brain.train_step()

        self.state["turn_count"] += 1
        return choice
    
    def can_mortgage(self, board):
        count = 0
        for i in board:
            if i == 1:
                count+=1
        return count > len(self.state["mortgaged_properties"])   
    
    def can_unmortgage(self):
        return len(self.state["mortgaged_properties"]) > 0 and self.state["current_cash"] > 240
    
    def can_pay_rent(self, board, opponent):
        return (self.state["current_cash"] - self.calculate_rent(board, opponent)) >= 0
    
    def can_sell_house(self, board):
        for i in range(len(board)):
            if self.state["houses"][i] >= 1:
                return True
        return False
    
    def can_buy_house(self, board):
        pos = self.state["position"]
        sets = self.get_property_sets()
        price = self.state["house_price"][pos]
        if self.state["current_cash"] < price:
            return False
        if self.state["houses"][pos] >= 4:
            return False
        THEset = []
        for i in sets:
            if pos in i:
                THEset = i
                break
        count = 0
        for k in THEset:
            if board[k] == 1 and k not in self.state["mortgaged_properties"]:
                count += 1
            
        if count == 2 and pos in [1, 3, 25, 27]:
            return True
        if count == 3:
            return True
        return False
        
    def buy_house(self):
        price = self.state["house_price"][self.state["position"]]
        self.state["current_cash"] -= price
        self.state["houses"][self.state["position"]] += 1
        return price / 2
            
    def pay_rent(self, board, opponent):
        rent = self.calculate_rent(board, opponent)
        self.state["current_cash"] -= rent
        opponent.state["current_cash"] += rent
        
    def buy(self, board):
        pos = self.state["position"]
        board[pos] = 1
        price = self.state["property_price"][self.state["position"]]
        self.state["current_cash"] -= price
                
    def get_property_sets(self):
        """Returns 8 sets of 3 properties each (ignoring corners)"""
        return [
            [1, 3], [4, 5, 6],        # Around corner 0
            [8, 9, 10], [11, 12, 13],    # Around corner 7
            [15, 16, 17], [18, 19, 20],  # Around corner 14
            [22, 23, 24], [25, 27]   # Around corner 21
        ]
    
    def encode_state(self, board):
        board_vec = np.array(board, dtype=np.float32)

        extra = np.array([
            self.state["current_cash"] / 2000.0,
            self.state["position"] / 28.0,
            len(self.state["mortgaged_properties"]) / 28.0,
            self.state["turn_count"] / 100.0
        ], dtype=np.float32)
        
        houses_vec = np.array(self.state["houses"], dtype=np.float32) / 4.0
        return np.concatenate([board_vec, houses_vec, extra])
    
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
                
        price = self.state["property_price"][self.state["position"]]
        if count == 2 and self.state["position"] in [1, 3, 25, 27]:
            price *= 2
        elif count == 3:
            price *= 2 
        
        if opponent.state["houses"][pos] > 0:
            price = opponent.state["rents_4houses"][pos][opponent.state["houses"][pos]-1] 
        return price
    
    def sell_house(self, board):
        houses = []
        for i in range(len(board)):
            if self.state["houses"][i] >= 1:
                houses.append(i)
        
        ch = random.choice(houses)
            
        self.state["houses"][ch] -= 1
        price = self.state["house_price"][ch] * 0.5
        self.state["current_cash"] += price
        self.count_sold += 1
    
    def mortgage(self, board):
        sets = self.get_property_sets()
    
        unmortgaged = []
        for i in range(len(board)):
            if board[i] == 1 and i not in self.state["mortgaged_properties"]:
                unmortgaged.append(i)
    
        basic = []
        mid = []
        good = []
        
        for pos in unmortgaged:
            # find the set that contains this pos
            THEset = []
            for s in sets:
                if pos in s:
                    THEset = s
                    break
    
            count = 0
            for k in THEset:
                if board[k] == 1:
                    count += 1
    
            if count == 1:
                basic.append(pos)
            elif count == 2 and pos not in [1, 3, 25, 27]:
                mid.append(pos)
            else:
                good.append(pos)
        
        if len(basic) > 0:
            choice = random.choice(basic)
        elif len(mid) > 0:
            choice = random.choice(mid)
        else:
            choice = random.choice(good)
            
        self.state["mortgaged_properties"].append(choice);
        price = self.state["property_price"][choice] * 0.5
        self.state["current_cash"] += price
    
    def unmortgage(self, board):
        sets = self.get_property_sets()
    
        mortgaged = self.state["mortgaged_properties"]
    
        basic = []
        mid = []
        good = []
        
        for pos in mortgaged:
            # find the set that contains this pos
            THEset = []
            for s in sets:
                if pos in s:
                    THEset = s
                    break
    
            count = 0
            for k in THEset:
                if board[k] == 1:
                    count += 1
    
            if count == 1:
                basic.append(pos)
            elif count == 2 and pos not in [1, 3, 25, 27]:
                mid.append(pos)
            else:
                good.append(pos)
        
        if len(good) > 0:
            choice = random.choice(good)
        elif len(mid) > 0:
            choice = random.choice(mid)
        else:
            choice = random.choice(basic)
            
        self.state["mortgaged_properties"].remove(choice);
        price = self.state["property_price"][choice] * 0.6
        self.state["current_cash"] -= price
    
    def calculateValue(self, board):
        value = 0
        value += self.state["current_cash"]
    
        # credit mortgaged props at ~40% of value
        for i in self.state["mortgaged_properties"]:
            value += self.state["property_price"][i] * 0.4
            
        for pos in range(len(board)):
            h = self.state["houses"][pos]
            if h > 0:
                value += self.state["rents_4houses"][pos][h-1]
                value += self.state["house_price"][pos] * (h-1) * 0.7
    
        sets = self.get_property_sets()
    
        unmortgaged = []
        for i in range(len(board)):
            if board[i] == 1 and i not in self.state["mortgaged_properties"]:
                unmortgaged.append(i)
    
        for pos in unmortgaged:
            # find the set that contains this pos
            THEset = []
            for s in sets:
                if pos in s:
                    THEset = s
                    break
    
            count = 0
            for k in THEset:
                if board[k] == 1 and k not in self.state["mortgaged_properties"]:
                    count += 1
    
            base_price = self.state["property_price"][pos]
    
            if count == 1:
                value += base_price
            elif count == 2 and pos in [1, 3, 25, 27]:
                value += base_price * 2
            elif count == 2:
                value += base_price * 1.2
            elif count == 3:
                value += base_price * 2
        
        return value / 100
        