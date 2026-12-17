"""Next-event models: the GRU encoder of FCAD and DeepLog (B3). One implementation, different inputs and scores."""
import numpy as np
import torch
from torch import nn

from sim.generator import DAY
from sim.schema import TARGETS, TYPES

N_KEYS = len(TYPES) * len(TARGETS)                        # log key = event type with target class
GAPS = np.array([1, 5, 15, 60, 300, 1800, 14400])          # seconds; 8 buckets


class Stream:
    """Events of every user in time order as padded arrays."""

    def __init__(self, ev, n_users):
        ev = ev.sort_values(["u", "t"], kind="stable")
        self.u, t = ev.u.to_numpy(), ev.t.to_numpy()
        self.t, self.index = t, ev.index.to_numpy()
        key = ev.type.to_numpy() * len(TARGETS) + ev.target.to_numpy()
        first = np.r_[True, self.u[1:] != self.u[:-1]]
        gap = np.where(first, 1e5, np.diff(t, prepend=t[0]))
        bucket = np.searchsorted(GAPS, gap)
        hour = (t % DAY) / DAY * 2 * np.pi
        self.count = np.bincount(self.u, minlength=n_users)
        self.start = np.r_[0, np.cumsum(self.count)[:-1]]
        self.key, self.bucket = torch.tensor(key), torch.tensor(bucket)
        self.num = torch.tensor(np.c_[np.log1p(gap) / 10, np.sin(hour), np.cos(hour)], dtype=torch.float32)


class NextEvent(nn.Module):
    def __init__(self, hidden=32, layers=1, cell="gru", context=True):
        super().__init__()
        self.context = context
        self.emb = nn.Embedding(N_KEYS, 16)
        self.rnn = {"gru": nn.GRU, "lstm": nn.LSTM}[cell](16 + (3 if context else 0), hidden, layers, batch_first=True)
        self.key = nn.Linear(hidden, N_KEYS)
        self.gap = nn.Linear(hidden, len(GAPS) + 1) if context else None

    def forward(self, key, num, state=None):
        x = self.emb(key)
        if self.context:
            x = torch.cat([x, num], -1)
        h, state = self.rnn(x, state)
        return h, state


def train(stream, seed, hidden=32, layers=1, cell="gru", context=True, length=64, lr=1e-3, batch=128, epochs=3):
    torch.manual_seed(seed)
    m = NextEvent(hidden, layers, cell, context)
    opt = torch.optim.Adam(m.parameters(), lr)
    pos = np.concatenate([s + np.arange(0, c - length, length) for s, c in zip(stream.start, stream.count) if c > length])
    pos = torch.tensor(pos)
    off = torch.arange(length + 1)
    ce = nn.functional.cross_entropy
    g = torch.Generator().manual_seed(seed)
    for _ in range(epochs):
        for b in pos[torch.randperm(len(pos), generator=g)].split(batch):
            i = b[:, None] + off
            h, _ = m(stream.key[i[:, :-1]], stream.num[i[:, :-1]])
            y = i[:, 1:]
            loss = ce(m.key(h).flatten(0, 1), stream.key[y].flatten())
            if context:
                loss = loss + ce(m.gap(h).flatten(0, 1), stream.bucket[y].flatten())
            opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(m.parameters(), 1.0)
            opt.step()
    return m.eval()


@torch.no_grad()
def surprise(m, stream, step=64):
    """Per event: negative log-likelihood and rank of the true key, with the hidden state carried through each user's stream."""
    nll, rank = torch.zeros(len(stream.key)), torch.zeros(len(stream.key), dtype=torch.long)
    users = np.argsort(-stream.count, kind="stable")
    users = users[stream.count[users] > 1]
    state, off = None, torch.arange(step + 1)
    count, start = torch.tensor(stream.count[users]), torch.tensor(stream.start[users])
    for a in range(0, int(count[0]) - 1, step):
        n = int((count - 1 > a).sum())
        if state is not None:
            state = tuple(s[:, :n].contiguous() for s in state) if isinstance(state, tuple) else state[:, :n].contiguous()
        i = start[:n, None] + a + off
        real = (a + off[1:])[None] < count[:n, None]
        i = torch.minimum(i, (start + count - 1)[:n, None])
        h, state = m(stream.key[i[:, :-1]], stream.num[i[:, :-1]], state)
        y = i[:, 1:]
        lp = m.key(h).log_softmax(-1)
        own = lp.gather(-1, stream.key[y][..., None])
        v = -own[..., 0]
        if m.context:
            v = v - m.gap(h).log_softmax(-1).gather(-1, stream.bucket[y][..., None])[..., 0]
        nll[y[real]] = v[real]
        rank[y[real]] = (lp > own).sum(-1)[real]
    return nll.numpy(), rank.numpy()


def per_window(tab, stream, values, window, how):
    """Aggregates event values to the rows of tab. how = 'top5' (mean of the five largest) or 'sum'."""
    win = np.floor(stream.t / window).astype(np.int64)
    big = int(max(win.max(), tab.win.max())) + 1
    code = stream.u.astype(np.int64) * big + win
    rows = tab.u.to_numpy().astype(np.int64) * big + tab.win.to_numpy()
    order = np.lexsort((-values, code))
    c, v = code[order], values[order].astype(float)
    start = np.flatnonzero(np.r_[True, c[1:] != c[:-1]])
    place = np.arange(len(c)) - np.repeat(start, np.diff(np.r_[start, len(c)]))
    keep = place < 5 if how == "top5" else np.ones(len(c), bool)
    g = np.searchsorted(c[start], c[keep])
    tot = np.bincount(g, v[keep], len(start))
    if how == "top5":
        tot = tot / np.bincount(g, minlength=len(start))
    at = np.searchsorted(c[start], rows)
    assert (c[start][at] == rows).all()
    return tot[at]
