"""B4: recurrent model in the style of Tuor et al. (2017). Predicts the next window's feature vector of a user with a
diagonal Gaussian; score = negative log-likelihood. Windows without events are skipped."""
import numpy as np
import torch
from torch import nn

from fcad.frames import matrix
from sim.generator import DAY


class Net(nn.Module):
    def __init__(self, d, hidden):
        super().__init__()
        self.rnn = nn.LSTM(d, hidden, batch_first=True)
        self.out = nn.Linear(hidden, 2 * d)

    def forward(self, x):
        h, _ = self.rnn(x)
        mu, lv = self.out(h).chunk(2, -1)
        return mu, lv.clamp(-4, 4)


def score(tab, window, train_end_day, seed, hidden=64, lr=3e-3, epochs=12, batch=64):
    """Scores for every row of tab (rows may be in any order); trained on windows before train_end_day."""
    torch.manual_seed(seed)
    x = matrix(tab)
    win, u = tab.win.to_numpy(), tab.u.to_numpy()
    tr = win < train_end_day * DAY // window
    fill = np.nanmedian(x[tr], 0)
    x = np.where(np.isnan(x), fill, x)
    mu, sd = x[tr].mean(0), np.maximum(x[tr].std(0), 1e-3)
    x = ((x - mu) / sd).clip(-20, 20)
    order = np.lexsort((win, u))
    count = np.bincount(u)
    n, L = len(count), count.max()
    col = np.concatenate([np.arange(c) for c in count])
    X = torch.zeros(n, L + 1, x.shape[1])                  # column 0 = start vector, so the first window is predicted too
    real, istrain = torch.zeros(n, L, dtype=torch.bool), torch.zeros(n, L, dtype=torch.bool)
    uo = u[order]
    X[uo, col + 1] = torch.tensor(x[order], dtype=torch.float32)
    real[uo, col] = True
    istrain[uo, col] = torch.tensor(tr[order])
    net = Net(x.shape[1], hidden)
    opt = torch.optim.Adam(net.parameters(), lr)

    def nll(i, length):
        m, lv = net(X[i, :length])
        return 0.5 * ((X[i, 1:length + 1] - m) ** 2 / lv.exp() + lv).sum(-1)

    tl = int(istrain.sum(1).max())
    users = torch.tensor(np.flatnonzero(count > 0))
    g = torch.Generator().manual_seed(seed)
    for _ in range(epochs):
        for i in users[torch.randperm(len(users), generator=g)].split(batch):
            mask = istrain[i, :tl]
            loss = (nll(i, tl) * mask).sum() / mask.sum().clamp(min=1)
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
    out = torch.zeros(n, L)
    with torch.no_grad():
        for i in users.split(256):
            out[i] = nll(i, L)
    res = np.empty(len(tab))
    res[order] = out[uo, col].numpy()
    return res
