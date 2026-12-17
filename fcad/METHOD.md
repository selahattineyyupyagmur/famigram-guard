# FCAD, method as implemented (written before its first run)

Unit of scoring: one user and one window (1 h or 24 h) with at least one event. Input: the same window features as all
baselines, plus the event sequence. Nothing is learned from attacks except the four fusion weights, which are chosen on
*other* tuning scenarios (leave one scenario out).

Let x be the feature vector of a window (log1p for counts; timing features are undefined with fewer than 3 gaps and then skipped).

1. **Population frame.** m_pop = median and s_pop = max(1.4826 MAD, half the standard deviation) over all training windows.
2. **Self frame.** Exponentially weighted mean and variance of the user's *earlier* windows (half-life H days), mixed with the
   population estimate with the weight of K0 = 5 pseudo-windows. This covers new users.
3. **Family frame.** For every other member v of the home family, the mean m_v of the same exponentially weighted history
   (up to and including the current window). Centre = median of m_v. Spread^2 = (1.4826 MAD of m_v)^2 + median within-member variance.
   Both are **shrunk** toward the population: weight lambda = n / (n + K), n = number of members with history, K = pseudo-members.
   Large families rely on their own data, small families on the population.
4. **Deviation of a frame.** z = (x - centre) / spread. Counts, fan-out and night features count only above normal, timing
   and read/write ratio in both directions. d = mean of the three largest z values.
5. **Sequence surprise.** A one-layer GRU reads event type, target class, time gap and hour and predicts the next event type with its
   target class, and the next time-gap bucket. d_gru = mean of the five largest negative log-likelihoods in the window.
6. **Fusion.** Each d is divided by its 99th percentile on normal training windows of weeks 3-4, so 1 means "rarer than 1% of normal
   windows". Score = weighted sum, weights >= 0 with sum 1 (grid step 0.1).
7. **Explanation.** The three features with the largest weighted z over the three frames.

Defaults before tuning: H = 7 days, K = 5, GRU hidden size 32, sequence length 64, learning rate 1e-3.
Ablations: without family frame, without self frame, without population frame, without shrinkage (K = 0), frames only.
