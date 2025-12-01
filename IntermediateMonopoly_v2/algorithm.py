import random
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from collections import deque

ACTIONS = ["buy", "mortgage", "unmortgage", "pass", "house"]


class DQNNet(nn.Module):
    def __init__(self, state_dim, n_actions):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(state_dim, 64), nn.ReLU(),
            nn.Linear(64, 128), nn.ReLU(),
            nn.Linear(128, 64), nn.ReLU(),
            nn.Linear(64, n_actions),
        )

    def forward(self, x):
        return self.net(x)  # Q-values for all actions


class ReplayBuffer:
    def __init__(self, capacity=100_000):
        self.buffer = deque(maxlen=capacity)

    def push(self, s, a_idx, r, s_next, done, next_valid_idxs):
        """
        Store one transition. s and s_next are converted to np.float32 arrays
        so stacking later is fast.
        """
        s = np.array(s, dtype=np.float32)
        s_next = np.array(s_next, dtype=np.float32)
        self.buffer.append((s, a_idx, r, s_next, done, next_valid_idxs))

    def sample(self, batch_size):
        batch = random.sample(self.buffer, batch_size)
        s, a, r, s_next, d, nv = zip(*batch)

        states = torch.from_numpy(np.stack(s)).float()       # (B, state_dim)
        next_states = torch.from_numpy(np.stack(s_next)).float()
        actions = torch.tensor(a, dtype=torch.long)          # (B,)
        rewards = torch.tensor(r, dtype=torch.float32)       # (B,)
        dones = torch.tensor(d, dtype=torch.float32)         # (B,)
        # nv is list of lists of valid action indices
        return states, actions, rewards, next_states, dones, nv

    def __len__(self):
        return len(self.buffer)


class DQNAgent:
    def __init__(
        self,
        state_dim=60,
        n_actions=5,
        lr=1e-3,
        gamma=0.995,
        device=None,
        epsilon_start=1.0,
        epsilon_end=0.03,
        epsilon_decay=3_000_000,   # steps
        buffer_size=100_000,
        batch_size=64,
        target_update=1_000,     # gradient steps between target syncs
        train_freq=20,            # train once every N env steps
    ):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.gamma = gamma
        self.batch_size = batch_size
        self.target_update = target_update
        self.train_freq = train_freq

        self.policy_net = DQNNet(state_dim, n_actions).to(self.device)
        self.target_net = DQNNet(state_dim, n_actions).to(self.device)
        self.target_net.load_state_dict(self.policy_net.state_dict())
        self.target_net.eval()

        self.opt = torch.optim.Adam(self.policy_net.parameters(), lr=lr)

        self.replay = ReplayBuffer(buffer_size)

        # epsilon schedule
        self.eps_start = epsilon_start
        self.eps_end = epsilon_end
        self.eps_decay = epsilon_decay
        self.eps = epsilon_start
        self.steps_done = 0       # env steps (calls to choose)
        self.learn_steps = 0      # gradient steps

        self.frozen = False  # for your FREEZE logic

    def _epsilon(self):
        if self.frozen:
            return self.eps
        frac = min(1.0, self.steps_done / self.eps_decay)
        self.eps = self.eps_start + frac * (self.eps_end - self.eps_start)
        return self.eps

    def freeze(self):
        self.frozen = True

    def unfreeze(self):
        self.frozen = False

    def save(self, path):
        torch.save({
            "policy_state": self.policy_net.state_dict(),
            "target_state": self.target_net.state_dict(),
            "optimizer_state": self.opt.state_dict(),
        }, path)

    def load(self, path):
        checkpoint = torch.load(path, map_location=self.device)
        self.policy_net.load_state_dict(checkpoint["policy_state"])
        self.target_net.load_state_dict(checkpoint["target_state"])
        self.opt.load_state_dict(checkpoint["optimizer_state"])
        self.frozen = False
        print(f"Loaded brain from {path}")

    # --------- main API you’ll call from Player ---------

    def choose(self, state_vec, valid_actions):
        """
        state_vec : np.array or list of shape (state_dim,)
        valid_actions : list of strings, subset of ACTIONS
        """
        state_t = torch.tensor(state_vec, dtype=torch.float32,
                               device=self.device).unsqueeze(0)

        with torch.no_grad():
            q_values = self.policy_net(state_t)[0]  # (A,)

        valid_idxs = [ACTIONS.index(a) for a in valid_actions]

        # mask invalid actions
        mask = torch.full_like(q_values, float("-inf"))
        mask[valid_idxs] = 0.0
        masked_q = q_values + mask

        # epsilon-greedy
        eps = self._epsilon()
        self.steps_done += 1

        if random.random() < eps:
            # random valid action
            return random.choice(valid_actions)
        else:
            a_idx = torch.argmax(masked_q).item()
            return ACTIONS[a_idx]

    def remember(self, state_vec, action_str, reward,
                 next_state_vec, done, next_valid_actions):
        """
        Store one transition in replay buffer.
        """
        if self.frozen:
            return
        a_idx = ACTIONS.index(action_str)
        next_valid_idxs = [ACTIONS.index(a) for a in next_valid_actions]
        self.replay.push(
            state_vec, a_idx, reward, next_state_vec, done, next_valid_idxs
        )

    def train_step(self):
        """
        Call this every environment step (during training).
        Does at most one gradient update, and only:
          - if not frozen
          - if enough samples in replay
          - on every `train_freq`-th env step
        """
        if self.frozen:
            return

        # only train every N env steps
        if self.steps_done % self.train_freq != 0:
            return

        if len(self.replay) < self.batch_size:
            return

        states, actions, rewards, next_states, dones, next_valid_idxs = \
            self.replay.sample(self.batch_size)

        states = states.to(self.device)
        actions = actions.to(self.device)
        rewards = rewards.to(self.device)
        next_states = next_states.to(self.device)
        dones = dones.to(self.device)

        # current Q(s,a)
        q_values_all = self.policy_net(states)        # (B, A)
        q_values = q_values_all.gather(1, actions.unsqueeze(1)).squeeze(1)  # (B,)

        # next Q(s', a') using target network with masking
        with torch.no_grad():
            next_q_all = self.target_net(next_states)   # (B, A)

            # apply action masks per sample
            for i, valid_idxs in enumerate(next_valid_idxs):
                mask = torch.full_like(next_q_all[i], float("-inf"))
                mask[valid_idxs] = 0.0
                next_q_all[i] = next_q_all[i] + mask

            next_q_max = next_q_all.max(dim=1).values   # (B,)
            next_q_max = next_q_max * (1.0 - dones)     # zero if done

            target = rewards + self.gamma * next_q_max  # (B,)

        loss = F.mse_loss(q_values, target)

        self.opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.policy_net.parameters(), 1.0)
        self.opt.step()

        self.learn_steps += 1

        # sync target network based on gradient steps
        if self.learn_steps % self.target_update == 0:
            self.target_net.load_state_dict(self.policy_net.state_dict())
