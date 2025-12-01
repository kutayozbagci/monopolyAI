import torch
import torch.nn as nn
import torch.nn.functional as F

ACTIONS = ["buy", "mortgage", "unmortgage", "pass"]

class ActorCriticNet(nn.Module):
    def __init__(self, state_dim, n_actions):
        super().__init__()
        self.shared = nn.Sequential(
            nn.Linear(state_dim, 64), nn.ReLU(),
            nn.Linear(64, 64), nn.ReLU(),
            nn.Linear(64, 64), nn.ReLU(),
        )
        self.policy_head = nn.Linear(64, n_actions)  # logits
        self.value_head  = nn.Linear(64, 1)          # V(s)

    def forward(self, x):
        h = self.shared(x)
        logits = self.policy_head(h)
        value  = self.value_head(h).squeeze(-1)
        return logits, value

class DRLagent:
    def __init__(self, state_dim=32, n_actions=4, lr=1e-3, gamma=0.995, device=None,
                 entropy_beta=0.01):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.gamma = gamma
        self.entropy_beta = entropy_beta

        self.net = ActorCriticNet(state_dim, n_actions).to(self.device)
        self.opt = torch.optim.Adam(self.net.parameters(), lr=lr)

        # episode buffers
        self.log_probs = []
        self.values = []
        self.rewards = []
        self.frozen = False
    
    def freeze(self):
        """Stop learning and act greedily."""
        self.frozen = True
    
    def unfreeze(self):
        """Resume learning."""
        self.frozen = False
    
    def save(self, path):
        torch.save({
            "model_state": self.net.state_dict(),
            "optimizer_state": self.opt.state_dict(),
        }, path)

    def load(self, path):
        checkpoint = torch.load(path, map_location=self.device)
        self.net.load_state_dict(checkpoint["model_state"])
        self.opt.load_state_dict(checkpoint["optimizer_state"])
        self.frozen = False
        print(f"Loaded brain from {path}")


    def choose(self, state_vec, valid_actions):
        state_t = torch.tensor(state_vec, dtype=torch.float32,
                               device=self.device).unsqueeze(0)
        logits, value = self.net(state_t)        # logits: (1, A), value: (1,)
        logits = logits[0]
        value  = value[0]

        # mask invalid actions
        valid_idxs = [ACTIONS.index(a) for a in valid_actions]
        mask = torch.full_like(logits, float("-inf"))
        mask[valid_idxs] = 0.0
        masked_logits = logits + mask

        probs = F.softmax(masked_logits, dim=-1)
        
        if self.frozen:
            # GREEDY action (no sampling, no storing log_probs)
            # return random.choose(valid_actions) 
            a_idx = torch.argmax(probs).item()
            return ACTIONS[a_idx]
        
        m = torch.distributions.Categorical(probs)
        a_idx = m.sample()

        self.log_probs.append(m.log_prob(a_idx))
        self.values.append(value)

        return ACTIONS[a_idx.item()]

    def store_reward(self, r):
        if not self.frozen:
            self.rewards.append(float(r))

    def finish_episode(self):
        if self.frozen:
            self.log_probs.clear()
            self.values.clear()
            self.rewards.clear()
            return
        
        # compute discounted returns
        R = 0.0
        returns = []
        for r in reversed(self.rewards):
            R = r + self.gamma * R
            returns.append(R)
        returns.reverse()

        returns = torch.tensor(returns, dtype=torch.float32, device=self.device)
        values  = torch.stack(self.values)                  # (T,)
        logps   = torch.stack(self.log_probs)               # (T,)

        # normalize returns
        returns = (returns - returns.mean()) / (returns.std() + 1e-8)

        # advantages
        advantages = returns - values.detach()

        # policy loss (with advantage)
        policy_loss = -(logps * advantages).sum()

        # value loss (critic)
        value_loss = F.mse_loss(values, returns)

        # entropy bonus for more exploration
        # (recompute probs for entropy)
        # small hack: skip masking here, or you can recompute masked_logits per step if you stored them
        loss = policy_loss + 0.5 * value_loss

        self.opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.net.parameters(), 1.0)
        self.opt.step()

        self.log_probs.clear()
        self.values.clear()
        self.rewards.clear()
