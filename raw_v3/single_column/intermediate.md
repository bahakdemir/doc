## SLIDING-WINDOW DETECTION OF HIDDEN REGIMES UNDER STOCHASTIC SWITCHING

A. PAMBUKYAN AND H. NERSISYAN

Abstract. A sliding-window average is a simple estimator of the current state of a hidden regime-switching process, such as a hidden Markov model. A longer window averages out more noise but is more likely to contain a switch, and the question is what such a switch costs. We analyse the decoder that assigns the average of the last $m$ observations to the nearest regime mean. For two regimes with conditionally independent, stochastically ordered observations, a switch inside the window, averaged uniformly over its positions and directions, causes an error with probability exactly $1/2.$ Consequently, for every stationary switching law, the error is at most ¯ $P(m)$ + ¯ $s$($m$ - 1)/2, where ¯ $P(m)$ is the stationary-weighted single-regime error and ¯ $s$ the switch rate. Under Markov switching, time reversal shows that a window whose oldest and current regimes differ is misclassified with probability exactly $1/2,$ however many switches it contains, and the bound is attained up to a factor pm-1 min . For Gaussian noise with common variance, minimizing the bound gives an explicit window length which, in units of $\sigma^{2}/$∆2 , depends only on the expected number of switches in that time. As switching probabilities vanish proportionally, the optimal error is ¯ $s$ log(1/¯ $s$)/(2I) (1 + o(1)), with $I$ the single-regime Chernoff exponent. In the Gaussian case this is twice the Bayes error. For symmetric switching, exponentially weighted moving averages reduce this factor to at most 2 log $2≈1.39,$ and two-block weights adapted to the switch rate attain the Bayes rate. For three or more regimes, long-window switch costs are set by the geometry of the regime means. For Markov-modulated random walks with $±1$ steps on a reflecting lattice, a position-aware decoder learns as fast as without walls under holding boundaries, while steps at bouncing boundaries carry none.

## 1. Introduction

Many processes alternate between a few regimes that are not observed directly. An unobserved regime $(E_{t})$ with finitely many values determines the law of each observation $Y_{t},$ and when $(E_{t})$ is a Markov chain the pair is a hidden Markov model. Asset returns alternate between bull and bear markets [16, 2], animals between foraging and travelling [21], tracked molecules between diffusive states [25], and queues between periods of high and low load [26]. Often the current regime has to be estimated from noisy observations. The Bayes filter does this optimally, but it requires the transition matrix and the full law of the observations [7]. In practice simpler estimators, such as a sliding window or a discounted average of recent observations, can be useful, as in sliding-window and discounted bandit algorithms [14, 13] and in rolling-window regime detection [28]. They, however, require choosing how much of the past to use. Once its length is fixed, a window decoder uses only the regime means. A longer window averages out more noise but is more likely to contain a switch, and bounding the two effects separately (Proposition 3.1) treats every window that contains a switch as an error. Such a bound determines neither the optimal window nor its error. What is less obvious is how much a switch inside the window actually costs.

A window whose $k$ most recent observations come from the current regime and whose other m - $k$ come from the previous one has the same composition as the mirrored window, in which the two regimes exchange roles, and the decoder errs on complementary events in the two. Averaged uniformly over its m - 1 possible positions and both directions, a switch inside the window therefore causes an error with probability exactly one half, whatever the emission laws. This is a probabilistic counterpart, in the presence of noise, of the lag of (m - 1)/2 steps of a moving average. Under Markov switching, time reversal gives an exact conditional statement. Any decoder unchanged by reversing the window misclassifies a window whose oldest and current regimes differ with probability one half, however many switches it contains. The asymptotics of the Bayes filter are due to Khasminskii and Zeitouni [18], and the baseline bound is standard. To our knowledge, the exact cost of a switch and its consequences, summarized below, have not been stated before.

Date: November 26, 2026.

2020 Mathematics Subject Classification. Primary 60J10, 62M05; Secondary 60E15, 60G35, 60G50, 62M20.

Key words and phrases. Hidden Markov models, regime switching, regime detection, Markov additive processes, sliding windows, moving averages, exponentially weighted moving averages, window length selection, Bayesian filtering, large deviations.

arXiv:2611.34905v1 [math.PR] 25 Nov 2026

1

The question arose for Markov-modulated random walks (MMRWs), in which a hidden finite-state Markov chain $(E_{t}),$ the environment, selects at each step the transition kernel of an observed walk $(X_{t}).$ Without reflection, such a walk is a Markov additive process [3] and a hidden Markov model observed through its increments [7]. Pambukyan, Saudagar and Kumar [24] established ergodicity of finite MMRWs on a reflecting lattice and observed that standard supervised learners recover the regime from short windows of increments. Sections 3 and 4 apply to any regime-switching process with conditionally independent observations. The reflected MMRW, in which the law of an increment also depends on the position of the walk, is treated as an application in Section 5.

1.1. Main results. A useful dimensionless parameter is the expected number of switches per resolution time κ = ¯ $s$σ2/∆2 , where ¯ $s$ is the probability of a switch at a given step and $\sigma^{2}/$∆2 is the number of observations needed to separate the regime means.

Two regimes (Section 3). Suppose that, given the regime path, the observations are independent and their two laws are stochastically ordered. Then the error probability of the uniform window of length $m$ is at most

$$
A ( m ) = \bar { P } ( m ) + \bar { s } \, \frac { m - 1 } { 2 } ,
$$

where ¯ $P(m)=$ ∑$_{i}\pi_{i}P^{(i)}(m)$ is the stationary-weighted single-regime error, P (i) (m) being the error of a window that lies entirely in regime $i.$ The bound holds for every stationary switching law. Under Markov switching the error is also at least pm-1 min $A$(m), where $p_{min}$ is the smallest diagonal entry of the transition matrix, and both bounds hold without any ordering of the emission laws. The factor pm-1 min tends to one at the optimal window as switches become rare (Theorem 3.2). Minimizing $A$ gives a near-optimal window, explicit for Gaussian noise with common variance. As all switching probabilities tend to zero at a fixed ratio, and under exponential-moment conditions on the emission laws, the optimal error is

$$
P ^ { * } = \frac { \bar { s } \log ( 1 / \bar { s } ) } { 2 I } \left ( 1 + o ( 1 ) \right ) ,
$$

where $I$ is the Chernoff exponent of a window without switches (Corollary 3.3). For Gaussian noise with common variance $P^{⋆}=4\kappa$ log(1/$\kappa$)(1 + o(1)), twice the error of the Bayes filter [18]. The factor two is due to uniform weighting. Exponential weights reduce it to at most 2 log $2≈$ 1.39 (Proposition 3.4), weights whose shape changes with $\kappa$ attain the Bayes rate in the limit (Proposition 3.5), and for nearly noiseless $±1$ steps the factor tends to one. For an agent who acts on the decoded regime, these factors are also ratios of avoidable regret (Remark 3.7).

More than two regimes (Section 4). A window that contains a switch may now be assigned to a third regime. Defining the cost of a switch as the error averaged over its position in the window, the error is bounded by the single-regime error plus the expected total cost of the switches in the window, up to the probability of two or more switches (Theorem 4.1). Asymptotically, a switch between adjacent regimes costs $1/2,$ and a switch from $µ_{j}$ to $µ_{i}$ costs 1 - $h_{ij}$/|$µ_{i}$ - $µ_{j}$|, where $h_{ij}$ is the half-gap of $µ_{i}$ on the side of $µ_{j}$ (Proposition 4.2). The window must be long enough to separate the closest regimes, whereas the Bayes filter detects a large jump faster than a small one, so the ratio of the two errors grows with the size of the jumps. For Gaussian noise with common variance and equally spaced means, a switch across $d$ gaps costs the window 2d(2d - 1) times what it costs the filter.

Application to the reflected walk (Section 5). Near a reflecting boundary the law of an increment depends on the position of the walk, and visits to the boundary can reduce the accuracy of a window of raw increments. A decoder that weights each increment by its starting position is governed by an information clock, which advances at each step by the signal-to-noise ratio of that step (Proposition 5.2). For $±1$ steps and holding boundaries, every step has the same signal-to-noise ratio as in the interior, because a blocked step is observed as a zero increment. Under bouncing boundaries the steps at a boundary carry none.

Section 6 checks the results against exact computation and simulation. Proofs and additional experiments are in the appendices.

1.2. Related work. Filtering of hidden Markov chains. Khasminskii and Zeitouni [18] obtained the asymptotic error of the Bayes filter for rare switches and any irreducible chain (see also [8]). Their upper bound uses simple filters that sum log-likelihood ratios over windows of length of order log(1/$\varepsilon$)/KL and need the emission laws but not the transition rates. We quantify what is lost by using only the regime means. Adaptive social learning, in which agents discount past log-likelihoods geometrically, attains the order $\varepsilon$ log(1/$\varepsilon$) of the Bayes error under rare transitions [17]. For a single agent, two symmetric regimes and Gaussian noise with common variance it reduces to exponential weights, and Proposition 3.4 gives its constant for adaptation times of order at most the mean sojourn, which include those used there. This constant exceeds that of the Bayes filter by a factor 2 log 2. For two hidden states, Abraham, Gassiat and Naulet [1] prove matching minimax bounds for parameter estimation, and Gassiat, Kaddouri and Naulet [15] relate the risk of clustering the hidden states to the Bayes risk of classifying them. Both concern the unsupervised problem, in which the emission laws are unknown. Here the regime means are given, and the object of study is the decoder.

2

A. PAMBUKYAN AND H. NERSISYAN

Window methods. Moving averages and weighted sums are classical tools for detecting a change in quality control [20, 5], with detection delay and false alarms as criteria. In the Window-Limited CUSUM of Xie, Moustakides and Xie [29], a sliding window estimates the unknown post-change parameter inside a test for a single change, and its length is chosen for first-order optimality as the average run length tends to infinity. Moving sums also estimate multiple change points, including random ones generated by hidden Markov and regime-switching models [12] and switches in the drift of multivariate processes [19]. The bandwidth balances detection power against resolution for change points with a minimum spacing, and the criteria are consistency and localization. Schwier, Brooks and Griffin [27] bound the window needed to distinguish switching Markov models, trading the false positives of short windows against the delay of long ones. In non-stationary bandits, sliding windows and discounting are tuned to the number of changes [14], and Boot and Pick [6] weight observations optimally for forecasting under Markov switching. In this paper the regime means are known and switches recur, the window is the decoder itself, and the criterion is the stationary probability of misclassifying the current regime, windows with several switches included. Under Markov switching with Gaussian noise of common variance, the continuous window rule, in units of $\sigma^{2}/$∆2 , is determined by $\kappa.$ Sheikh and Bhat [28] detect a predictive regime from a rolling window, with a bound that counts every switch in the window and a window length logarithmic in the switching frequency. Under the assumptions of Theorem 3.2, the switching term is half as large, and the optimal window and its asymptotic constant are explicit.

Decision-making under hidden regimes. Regime recovery is a component of decision-making in hiddenmode Markov decision processes [9], regime-switching bandits [31] and portfolio trading under regime switching [10].

## 2. Model and Decoders

The latent environment is a time-homogeneous Markov chain $(E_{t})_{t\ge0}$ on $\mathcal{E}:={1,...,K}$ with transition matrix $Q$ and stationary distribution $\pi.$ Unless stated otherwise, $Q$ is irreducible and aperiodic. The regime $Et$ governs the law of a real observation $Y_{t}.$ In the motivating example, the MMRW, the observations are the increments

$$
Y _ { t } \colon = X _ { t } - X _ { t - 1 }
$$

of a walk $(X_{t})_{t\ge0}$ on the lattice $\mathcal{S}:={0,1,...,M}$ with reflecting boundaries, in which the regime $E_{t}$ selects the kernel of the step from Xt-1 to $X_{t}.$ The joint process $(X_{t},E_{t})$ is then a finite-state Markov chain on $\mathcal{S}\times\mathcal{E},$ ergodic under mild conditions [24]. Sections 3 and 4 use only the structure below and apply to any regime-switching process of this form, and Section 5 returns to the walk.

## 2.1. Regime-conditioned observations. Each regime i has a mean µi ∈ R, and

$$
Y _ { t } = \mu _ { E _ { t } } + \xi _ { t } . \tag{1}
$$

Assumption 2.1 (Autonomous regimes and sub-Gaussian residuals).

- (i) The environment is autonomous: for every $t\ge0$ and $j\in\mathcal{E},$ P(Et+1 = j | E0, . . . , Et, Y1, . . . , Yt) = $Q_{Etj}.$

- (ii) With Ht := σ(E1, . . . , Et, Y1, . . . , Yt-1), for every $t\ge1$ and $\lambda\in$ R,

$$
\mathbb { E } [ \xi _ { t } \, | \, \mathcal { H } _ { t } ] = 0 , \quad \mathbb { E } [ e ^ { \lambda \xi _ { t } } \, | \, \mathcal { H } _ { t } ] \leq \exp \left ( \frac { \sigma ^ { 2 } \lambda ^ { 2 } } { 2 } \right ) \quad a . s .
$$

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

3

Part (ii) makes $(\xi_{t})$ a conditionally σ2 -sub-Gaussian martingale-difference sequence, so the residuals may depend on past observations and on the regime path so far. It holds when the residuals are independent given the regimes with a σ2 -sub-Gaussian law depending only on the current regime, as in the observation models of Section 6. The separation between regimes is

$$
\Delta \colon = \min _ { i \neq j } | \mu _ { i } - \mu _ { j } | > 0 . \tag{2}
$$

2.2. Persistence and switches per resolution time. Local persistence is measured by $p_{min}:=$ mini Qii and, in stationarity, by the switch rate

$$
\bar { s } \colon = \mathbb { P } _ { \pi } ( E _ { t + 1 } \neq E _ { t } ) = \sum _ { i \in \mathcal { E } } \pi _ { i } ( 1 - Q _ { i i } ) . \tag{3}
$$

A stationary chain is regarded as defined for all $t\in$ Z, which is possible by Kolmogorov's extension theorem. This matters only for events that reach before time 0, such as the age of the current regime exceeding $t.$

An average of $m$ residuals is sub-Gaussian with variance proxy $\sigma^{2}/m,$ so its standard deviation is at most $\sigma/$$√$$m,$ which equals the separation ∆ when $m=\sigma^{2}/$∆2 . We call $\sigma^{2}/$∆2 the resolution time and

$$
\kappa \colon = \bar { s } \, \frac { \sigma ^ { 2 } } { \Delta ^ { 2 } } \tag{4}
$$

the expected number of switches per resolution time.

2.3. Window decoders. Given a window length $m\ge1,$ the window average and the nearest-mean decoder are

$$
\bar { Y } _ { t , m } \coloneqq \frac { 1 } { m } \sum _ { s = t - m + 1 } ^ { t } Y _ { s } , \quad \widehat { E } _ { t } \in \arg \min _ { i \in \mathcal { E } } | \bar { Y } _ { t , m } - \mu _ { i } | , \tag{5}
$$

with ties broken at random. For two regimes, labelled so that $µ_{1}<µ_{2},$ we also use general linear statistics. Let $\mathcal{T}$ be a finite set of times, $w$ = (ws)s∈$\mathcal{T}$ nonnegative weights with ∑$_{s}w_{s}=1,$ and $\theta:=(µ_{1}+µ_{2})/2.$ The linear decoder with weights $w$ is

$$
S _ { t } \colon = \sum _ { s \in \mathcal { T } } w _ { s } Y _ { s } , \quad \widehat { E } _ { t } \colon = \begin{cases} 2 , & S _ { t } > \theta , \\ 1 , & S _ { t } < \theta , \end{cases} \tag{6}
$$

with ties broken by a fair coin. It contains the trailing uniform window T = {t - m + 1, . . . , t}, ws = 1/m, which is (5) for two regimes, exponential weights wt-j ∝ $\beta^{j},$ and, offline, the centred window T = {t - $h,...,t+h}.$

The event that the window contains no switch is

$$
N o S w i t c h _ { t , m } \colon = \{ E _ { t - m + 1 } = \cdots = E _ { t } \} . \tag{7}
$$

Remark 2.2 (Known regime means). Sections 3-5 treat µ (and, for window design, σ and the switching probabilities) as known, which isolates the recovery mechanism. Section 3.3 shows that errors in the estimated switch rate cost the window rule little. How much of one trajectory is needed to estimate these quantities is a separate question, which we do not treat here.

Table 1 lists the assumptions of each result.

## 3. Two Regimes: The Half-Window Law

For two regimes, the error of a window decoder obeys a simple law that, under Markov switching, is asymptotically sharp at the optimal window. We begin with the usual bound.

3.1. A baseline bound. By the Markov property, a window that starts in regime $i$ contains no switch with probability Q m-1 ii ≥ p m-1 min , so that under stationarity

$$
\mathbb { P } ( N o S w i t c h _ { t , m } ^ { c } ) = 1 - \sum _ { i \in \mathcal { E } } \pi _ { i } Q _ { i i } ^ { m - 1 } , \tag{8}
$$

which equals 1 - pm-1 for the symmetric two-state chain $Q(p).$

4

A. PAMBUKYAN AND H. NERSISYAN

[tables/table_001.txt]

Proposition 3.1 (Baseline bound). Under Assumption 2.1, for every $t\gem\ge1$,

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq 2 \exp \left ( - \frac { m \Delta ^ { 2 } } { 8 \sigma ^ { 2 } } \right ) + \mathbb { P } ( N o S w i t c h _ { t , m } ^ { c } ) \leq 2 \exp \left ( - \frac { m \Delta ^ { 2 } } { 8 \sigma ^ { 2 } } \right ) + 1 - p _ { \min } ^ { m - 1 } . \tag{9}
$$

The bound holds for any number of regimes, and its proof, a Chernoff bound for the martingale of residuals, is in Appendix A.1. For two regimes only one tail of the residual sum leads to an error, and conditioning on the regime path as in Lemma A.1 shows that the factor 2 can be dropped:

$$
g _ { 2 } ( m ) \coloneqq \exp \left ( - \frac { m \Delta ^ { 2 } } { 8 \sigma ^ { 2 } } \right ) + 1 - p _ { \min } ^ { m - 1 } . \tag{10}
$$

The first term bounds the error of a window without switches, and the second bounds the conditional error of a window that contains a switch by one. For two regimes, a switch averaged uniformly over its positions and both directions causes an error with probability one half.

3.2. The half-window law. From now on in this section $K=2,µ_{1}<µ_{2}$ and $\theta:=(µ_{1}+µ_{2})/2.$ Write $\tau_{t}:=$ sup{k ≥ 1 : Et-k+1 = · · · = Et} ∈ {1, 2, . . .} ∪ {∞} for the age of the current regime and ¯Φ := 1 - Φ for the standard normal tail. When the observations are independent given the regimes, the half-window effect holds with equality when averaged uniformly over the positions and directions of a switch, whatever the emission laws.

Theorem 3.2 (Half-window law). Let $(E_{t})$ be a stationary process on two regimes, with $\pi_{i}:=$ P(Et = $i$) and switch rate ¯ $s:=$ P(Et+1 ̸= Et). Suppose that, given the whole regime path, the observations are independent with $Y_{s}∼F_{Es}$ , where $F_{1}$ and $F_{2}$ have means $µ_{1}<µ_{2}$. For the trailing uniform window of length $m\let$, with ties broken by a fair coin, let $P^{(i)}(m)$ be the error on a window that lies entirely in regime $i$, ¯ $P(m):=$ $\pi_{1}P^{(1)}(m)+\pi_{2}P^{(2)}(m)$, and

$$
A ( m ) \colon = \bar { P } ( m ) + \bar { s } \, \frac { m - 1 } { 2 } . \tag{11}
$$

- (i) If $F_{1}$ is stochastically smaller than $F_{2}$, then P( ̂ Et ̸= Et) ≤ A(m).

- (ii) If $(E_{t})$ is a Markov chain with transition matrix $Q$, and λ := Q11 + Q22 - 1, then

$$
\mathbb { P } ( \hat { E } _ { t } \neq E _ { t } , \ E _ { t - m + 1 } \neq E _ { t } ) = \frac { 1 } { 2 } \, \mathbb { P } ( E _ { t - m + 1 } \neq E _ { t } ) = \pi _ { 1 } \pi _ { 2 } ( 1 - \lambda ^ { m - 1 } ) ,
$$

and consequently

$$
p _ { \min } ^ { m - 1 } A ( m ) \leq \sum _ { i } \pi _ { i } Q _ { i i } ^ { m - 1 } P ^ { ( i ) } ( m ) + \pi _ { 1 } \pi _ { 2 } \left ( 1 - \lambda ^ { m - 1 } \right ) \leq \mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq A ( m ) ,
$$

without any ordering of $F_{1}$ and $F_{2}$.

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

5

Proof. For $0\lek\lem$ and $i\in{1,2},$ let $\psi_{i}(k)$ be the error probability when regime $i$ is current, k of the $m$ observations come from regime $i$ and $m$ - k from the other regime, so that $\psi_{i}(m)=P^{(i)}(m).$ Two properties of $\psi_{1}$ and $\psi_{2}$ drive the proof.

Monotonicity. Under the stochastic-ordering assumption of part (i), if regime 1 is current, the decoder errs with probability E[1{S > mθ} + 12 1{$S=$ mθ}], where $S=$ ∑$_{s}Ys$ is stochastically increasing in the number of observations from $F_{2},$ and symmetrically for regime 2. Hence $\psi_{1}$ and $\psi_{2}$ are nonincreasing.

Pairing. A window in which regime 1 is current with composition ($k$, m - $k$) and a window in which regime 2 is current with composition (m - $k$, $k$) contain the same laws, namely $k$ draws from $F_{1}$ and m - $k$ from $F_{2}.$ The sum $S$ has the same law in both, and the decoder errs on complementary events, so

$$
\psi _ { 1 } ( k ) + \psi _ { 2 } ( m - k ) = \mathbb { P } ( S > m \theta ) + \mathbb { P } ( S < m \theta ) + \mathbb { P } ( S = m \theta ) = 1 , \quad \text {hence} \quad \sum _ { k = 1 } ^ { m - 1 } \left ( \psi _ { 1 } ( k ) + \psi _ { 2 } ( k ) \right ) = m - 1 .
$$

Upper bound. On ${\tau_{t}\gem,E_{t}=i}$ the error is $P^{(i)}(m),$ and this event has probability at most $\pi_{i}.$ On ${\tau_{t}=k,E_{t}=i}$ with $k<m,$ at least $k$ observations come from regime $i,$ so by monotonicity the conditional error is at most $\psi_{i}(k).$ This event requires a switch into regime $i$ at time t - $k$ + 1, and by stationarity

$$
\mathbb { P } ( E _ { s - 1 } = 2 , \ E _ { s } = 1 ) - \mathbb { P } ( E _ { s - 1 } = 1 , \ E _ { s } = 2 ) = \mathbb { P } ( E _ { s } = 1 ) - \mathbb { P } ( E _ { s - 1 } = 1 ) = 0 ,
$$

so a switch into either regime has probability ¯ $s/2$ at any time. Hence

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq \sum _ { i } \pi _ { i } P ^ { ( i ) } ( m ) + \frac { \bar { s } } { 2 } \sum _ { k = 1 } ^ { m - 1 } \left ( \psi _ { 1 } ( k ) + \psi _ { 2 } ( k ) \right ) = A ( m ) .
$$

Lower bound. A stationary two-state Markov chain is reversible, since $\pi_{1}Q_{12}=\pi_{2}Q_{21}.$ The observations are independent given the regime path, with laws that depend only on the current regime, so the window ((Es, Ys))t-m<s≤t has the same law as its time reversal. The reversal preserves $S,$ and hence the decision, and exchanges Et-m+1 and $E_{t}.$ Therefore

$$
\mathbb { P } ( \stackrel { \prime } { E } _ { t } \neq E _ { t } , \ E _ { t - m + 1 } \neq E _ { t } ) = \mathbb { P } ( \stackrel { \prime } { E } _ { t } \neq E _ { t - m + 1 } , \ E _ { t - m + 1 } \neq E _ { t } ) .
$$

On {Et-m+1 ̸= Et} exactly one of the two events occurs, so both probabilities equal 1 2 P(Et-m+1 ̸= Et) = π1(Qm-1 )12 = π1π2(1 - λm-1 ), which is (12). The window lies entirely in regime $i$ with probability πiQm-1 ii , and its error is then $P^{(i)}(m),$ which gives the first inequality. For the second, the events $\mathcal{A}_{k,i}:={E_{t}=$ $i$, τt = k, Et-m+1 = · · · = Et-k}, 1 ≤ k ≤ m - 1, on which the window contains exactly one switch, are disjoint subsets of {Et-m+1 ̸= Et}, and with j ̸= $i$

$$
\mathbb { P } ( \mathcal { A } _ { k , i } ) = \pi _ { j } Q _ { j j } ^ { m - k - 1 } Q _ { j i } Q _ { i i } ^ { k - 1 } \geq \frac { \bar { s } } { 2 } \, p _ { \min } ^ { m - 2 } .
$$

Hence π1π2(1 - λm-1 ) ≥ 12 ∑k,i P(Ak,i) ≥ ¯ s2 (m - 1)pm-2 min , and πiQm-1 ii ≥ πipm-1 min .

Upper bound under Markov switching. Let $N$ be the number of switches in the window, so that $Et$-m+1 ̸= $Et$ if and only if $N$ is odd, and EN = ¯ s(m - 1). Windows without switches contribute ∑i πiQ m-1 ii P (i) (m) ≤ ¯ $P(m).$ An error together with an odd number of switches has probability 12 P($N$ odd) by (12), and an error together with a positive even number has probability at most P($N\ge2$, $N$ even). Since $N\ge1$ when $N$ is odd and $N\ge2$ when $N$ is positive and even,

$$
& \mathbb { P } ( \bar { E } _ { t } \neq E _ { t } ) \leq \bar { P } ( m ) + \frac { 1 } { 2 } \mathbb { P } ( N \text { odd} ) + \mathbb { P } ( N \geq 2 , \ N \text { even} ) \leq \bar { P } ( m ) + \frac { 1 } { 2 } \mathbb { E } N = A ( m ) . \\ & \text {there monotonicity nor the pairring} .
$$

This uses neither monotonicity nor the pairing.

The law needs neither symmetric switching nor mirror-image noise. Under Markov switching it needs no ordering of the emission laws either, and part (i) needs no Markov property and holds for regimes whose sojourns are not geometric, such as bull and bear markets whose ending probabilities depend on their age [22], which a hidden Markov filter misspecifies (Experiment I). Gaussian residuals with a common variance and $±1$ observations, for which $P^{(i)}(m)$ is a binomial tail, satisfy the assumptions. The factor pm-1 min ≥ 1 - (1 - pmin)(m - 1) is close to one near the optimum, because optimal windows are much shorter than a typical sojourn, and tends to one there as switches become rare, so $A$ is asymptotically exact at the optimum.

The proof of (ii) uses only that reversing the window leaves the decision unchanged, so (12) holds for every such decoder, for example any function of the empirical distribution of the window. Given that the oldest and current regimes differ, such a statistic carries no information about which of the two is current. Part (ii) does not use the stochastic order, and part (i) uses it only to show that $\psi_{1}$ and $\psi_{2}$ are nonincreasing. Monotonicity also holds for Gaussian residuals with unequal standard deviations σ1 ̸= σ2, which are not ordered (Appendix $A$.1), so the law holds with $P^{(i)}(m)=$ ¯Φ($√$$m$ ∆$/(2\sigma_{i})).$ Away from the optimum the two sides of the law separate. The bound $A$ treats a window with several switches as if its last switch were the only one, while the lower bound of (ii) tends to $\pi_{1}\pi_{2}$ for long windows. For the symmetric chain, Corollary $A$.4 gives bounds that remain informative at every window length (shaded band in Figure 1).

6

A. PAMBUKYAN AND H. NERSISYAN

[figures/fig_001.png]

Figure 1. Gaussian residuals, ∆ = σ = 1, p = 0.99 (κ = 0.01). The law A(m) is minimized at mA = 14 (filled marker), the optimal window, and g2 at m = 22.

5

10

15

20

25

30

35

40

45

50

55

60

0

$0.2$

$0.4$

$0.6$

Window length $m$

Error probability bounds of Corollary A.4

$g_{2}(m),$ Proposition 3.1

$A(m),$ Theorem 3.2 exact error

## 3.3. The optimal window.

Corollary 3.3 (Window rule and sharp asymptotics). Under the assumptions of Theorem 3.2(ii), let $P^{⋆}:=$ infm≥1 P( ̂ Et ̸= Et), and let $m_{A}$ minimize $A$, which exists because $A(m)→\infty$ when ¯ $s>0$.

- (i) The window $m_{A}$ is near-optimal: if $p_{min}>0$, its error is at most p-($m$-1) min times the error of the window of length $m$, for every $m\ge1$. In particular, if the infimum P ⋆ is attained at $m^{⋆}$ , the error of $m_{A}$ is at most P ⋆ /p $m^{⋆}$-1 min .

- (ii) For Gaussian residuals with common variance $\sigma^{2}$ , the minimizer over real $m>0$ of ¯Φ($√$$m$ ∆$/(2\sigma))+$ ¯ $sm/2$ is

$$
m _ { \kappa } = \frac { 4 \sigma ^ { 2 } } { \Delta ^ { 2 } } \, z _ { \kappa } ^ { 2 } , \quad \frac { \varphi ( z _ { \kappa } ) } { z _ { \kappa } } = 4 \kappa , \tag{13}
$$

$s\sigma^{2}/$∆2 .

with $\phi$ the standard normal density and κ = ¯ (iii) Let

$$
I _ { 1 } \colon = \sup _ { \lambda \geq 0 } \{ \lambda \theta - \log \mathbb { E } _ { F _ { 1 } } e ^ { \lambda Y } \} , \quad I _ { 2 } \colon = \sup _ { \lambda \geq 0 } \{ - \lambda \theta - \log \mathbb { E } _ { F _ { 2 } } e ^ { - \lambda Y } \}
$$

be the Chernoff exponents of $P^{(1)}$ and $P^{(2)}$ , and $I:=$ min{I1, I2}. Assume that $F_{1}$ and $F_{2}$ have finite exponential moments near zero and that $\theta$ lies in the interior of the convex hull of the support of each, so that $0<I<\infty$. Let the switching probabilities tend to zero with a fixed ratio and fixed emission laws. Then, for small enough switching probabilities, the infimum $P^{⋆}$ is attained at some $m^{⋆}$ , and

$$
P ^ { * } = \frac { \bar { s } \log ( 1 / \bar { s } ) } { 2 I } \left ( 1 + o ( 1 ) \right ) , \quad m ^ { * } , \ m _ { A } = \frac { \log ( 1 / \bar { s } ) } { I } \left ( 1 + o ( 1 ) \right ) .
$$

For Gaussian residuals with common variance, $I=$ ∆$^{2}/(8\sigma^{2})$, so $P^{⋆}$ $=4\kappa$ log(1/κ)(1 + o(1)) and $m^{⋆},m_{A},m_{\kappa}=(8\sigma^{2}/$∆2 ) log(1/κ)(1 + o(1)).

Measured in resolution times, the rule (13) depends only on $\kappa,$ which explains the collapse of the optimal windows and errors in Figure 2. Part (iii) is proved in Appendix A.1. Windows much longer than a sojourn are not optimal when switches are rare, since by Theorem 3.2(ii) their error is at least π1π2(1 - λm-1 ). Windows of length O(1/¯ s) are compared by bounding their errors from below at once (Lemma A.5).

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

7

Choosing the window from data. The rule needs $p,$ ∆ and $\sigma,$ which in practice are estimated from a training trajectory with known regimes, as in [24]. Assume that the training trajectory visits both regimes and contains at least one switch. Estimating $p$ by ̂ $p$ := 1 - $N$/(T - 1), where $N$ is the number of switches in the training trajectory, and $µ_{i},\sigma$ by regime-wise sample means and the pooled residual standard deviation, gives the plug-in rule

$$
\widehat { m } \coloneqq \arg \min _ { m } \left \{ \bar { \Phi } ( \sqrt { m } \, ( \widehat { \mu } _ { 2 } - \widehat { \mu } _ { 1 } ) / ( 2 \widehat { \sigma } ) ) + ( 1 - \widehat { p } ) \, \frac { m - 1 } { 2 } \right \} . \tag{14}
$$

For the symmetric chain $N$ is binomial, so the relative error of 1 - ̂ p is of order $N$ -1/2 as the expected number of switches T ¯ s grows, so its accuracy is set by the number of switches rather than by the trajectory length. The error curve is flat near its minimum, so a misestimated $\kappa$ costs little. In Experiment I, using $\kappa/2$ or $2\kappa$ in the rule (13) raises the error by at most 10% and 24% when $\kappa\le0.03.$ Underestimating $\kappa$ lengthens the window and is the safer error.

3.4. Comparison with the Bayes filter. As the switching probabilities tend to zero with a fixed ratio, the error of the Bayes filter is

$$
P _ { B a y e s } = \frac { \bar { s } } { 2 } \left ( \frac { 1 } { K L ( F _ { 2 } \, \| \, F _ { 1 } ) } + \frac { 1 } { K L ( F _ { 1 } \, \| \, F _ { 2 } ) } \right ) \log ( 1 / \bar { s } ) \left ( 1 + o ( 1 ) \right ) , \tag{15}
$$

by the two-state case of Theorem 1 of Khasminskii and Zeitouni [18], for mutually absolutely continuous emission laws whose log-likelihood ratio has a finite moment of order larger than two. Comparing with Corollary 3.3(iii), the optimal uniform window loses the factor

$$
\frac { P ^ { * } } { P _ { Bayes } } \ \longrightarrow \ \frac { 1 } { I \left ( 1 / K L ( F _ { 2 } \left \| F _ { 1 } \right ) + 1 / K L ( F _ { 1 } \left \| F _ { 2 } \right ) ) } , \tag{16}
$$

which is at least one because the filter is optimal, and equals KL/(2I) for mirror-image laws. For Gaussian residuals with common variance KL = ∆$^{2}/(2\sigma^{2})$ and $I=$ ∆$^{2}/(8\sigma^{2}),$ so $P_{Bayes}=2\kappa$ log(1/κ)(1 + o(1)) and uniform windows lose a factor two asymptotically. For $±1$ observations with mirror-image means $∓$∆$/2$ and q := (1 - ∆$/2)/2$ the factor is

$$
\frac { ( 1 - 2 q ) \log \frac { 1 - q } { q } } { \log \frac { 1 } { 4 q ( 1 - q ) } } ,
$$

which is close to two for small ∆ $(1.94$ at ∆ $=0.8)$ and decreases to one as ∆ $→2.$ For Gaussian residuals the factor two comes from the shape of the window, as the next proposition shows.

Proposition 3.4 (Window shape). Let $g:[0,\infty)→[0,\infty)$ be nonincreasing with ∫ $g=1$. Let $u_{g}$ satisfy ∫ $u_{g}$ 0 $g=1$/2, and set

$$
c _ { g } \colon = u _ { g } \int _ { 0 } ^ { \infty } g ^ { 2 } .
$$

For $L\ge1$, let $P_{L}:=$ lim supt→∞ P( ̂ Et ̸= Et) be the error of the decoder with trailing weights wt-j ∝ g(j/L), $0\lej<t$, on the stationary symmetric chain under Assumption 2.1. As $p→1$ with ∆$/\sigma$ fixed,

$$
\inf _ { L \geq 1 } P _ { L } \leq 8 c _ { g } \, \kappa \log ( 1 / \kappa ) \left ( 1 + o ( 1 ) \right ) ,
$$

and for independent $N(0,\sigma^{2})$ residuals the infimum over $1\le$ $L\le$ $C$/(1 - p), for any fixed $C$, equals $8c_{g}\kappa$ log(1/κ) (1 + o(1)). Moreover $c_{g}\ge1/4$ for every $g$, uniform windows ($g=$ 1[0,1)) have $c_{g}=1/2$, and exponential weights ($g$(u) = e-u ) have $c_{g}=_{2}^{1}$ log 2.

The constant $8c_{g}$ is 4 for uniform windows and 4 log 2 for exponential weights, against 2 for the Bayes filter (15). Uniform windows therefore lose a factor 2. Exponential weights lose at most a factor 2 log $2≈1.39,$ and exactly this factor among scales $L$ of order at most 1/(1 - p), the mean sojourn time. Longer scales are not excluded by the proof, although we expect them to be worse. A switch is detected once the recent part of the window carries half of the weight, which takes $u_{g}L$ steps, while the noise is controlled by $∥w∥^{2}≈v_{g}/L$ with $v_{g}:=$ ∫ $g^{2}.$ Under uniform weights the older half of the window adds noise without helping to detect the switch, and exponential weights reduce this loss. The bound $c_{g}\ge1/4,$ from the Cauchy-Schwarz inequality, matches the Bayes rate but is attained by no fixed shape, since equality would require $g$ to vanish beyond $u_{g}.$ The proposition holds for each fixed $g,$ and its $o(1)$ term depends on $g.$ Approaching $1/4$ requires a shape that changes with $\kappa.$ At practical $\kappa$ the differences are smaller than the limits (Experiment I).

8

A. PAMBUKYAN AND H. NERSISYAN

Allowing the shape to depend on $\kappa$ attains the Bayes rate in the limit. A recent block detects a switch once it carries half of the weight, and an older block spread thinly over a longer stretch adds little noise. The length of the older block balances that noise against the slowly growing margin after a switch.

Proposition 3.5 (Two-block windows). For the stationary symmetric chain under Assumption 2.1, let $ℓ:=$ log(1/κ), $r:=(4ℓ/\pi)^{1/4}$ with $\pi=3.14...$, $a:=⌈2(1+1/r)ℓ\sigma^{2}/$∆$^{2}⌉$ and $b:=⌈ra⌉$, and give the weight $1/(2a)$ to each of the $a$ most recent observations and $1/(2b)$ to each of the $b$ before them. For $t\gea+b$, as $p→1$ with ∆$/\sigma$ fixed,

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq 2 \kappa \log ( 1 / \kappa ) \left ( 1 + 2 \left ( \frac { \pi } { 4 \log ( 1 / \kappa ) } \right ) ^ { 1 / 4 } + O ( ( \log ( 1 / \kappa ) ) ^ { - 1 / 2 } ) \right ) .
$$

For independent $N(0,\sigma^{2})$ residuals this is the Bayes rate (15) to first order.

The bound exceeds the leading term $2\kappa$ log(1/κ) of the Bayes error by a relative amount of order (log(1/κ))-1/4 . Since (15) gives the Bayes error only to first order, this is not a rate relative to the Bayes error itself, and it decays slowly, so the proposition describes the limit rather than practical switching rates. The proof in Appendix A.1 also gives an explicit bound for every $\kappa\in(0,1).$

When the decision can wait, the window can be centred on $t.$ A switch then causes an error only if it falls near the centre, and the switching cost drops from order $m$ to order $√$$m.$

Proposition 3.6 (Centred windows). For the stationary symmetric chain under Assumption 2.1 and the centred uniform window {t - h, . . . , t + h}, $m=2h+1$, $t>h$,

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq e ^ { - m \Delta ^ { 2 } / ( 8 \sigma ^ { 2 } ) } + 2 ( 1 - p ) \left ( 1 + \frac { \sigma } { \Delta } \sqrt { \frac { \pi m } { 2 } } \right ) + \frac { ( 1 - p ) ^ { 2 } ( m - 1 ) ^ { 2 } } { 2 } .
$$

With $m$ the smallest odd integer at least $(8\sigma^{2}/$∆2 ) log(1/κ), the right-hand side is 4√$\pi\kappa$√log(1/κ) (1+o(1)) as $p→1$.

Propositions 3.4-3.6 are proved in Appendix A.1.

Remark 3.7 (Regret). Window decoders are often used to act, as in moving-average trading rules. Suppose an agent chooses one of two actions from Y1, . . . , Yt-1, action $i$ is optimal in regime $i,$ and the other action costs one unit more, as when holding an asset long or short whose price is an MMRW with drifts $∓$∆$/2.$ The action defines a decoder ̂ $E_{t}$-1. For the symmetric chain with $p$ > 1/2, $E_{t}$ = $E_{t}$-1 with probability $p$ independently of the past observations, so the expected per-step regret against an agent who knows $E_{t}$ is

$$
\mathbb { P } ( \dot { E } _ { t - 1 } \neq E _ { t } ) = ( 1 - p ) + ( 2 p - 1 ) \, \mathbb { P } ( \dot { E } _ { t - 1 } \neq E _ { t - 1 } ) .
$$

The avoidable part of the regret is therefore proportional to the decoding error, and the factors of this section apply to it. For Gaussian residuals with common variance a moving-average rule has asymptotically twice the avoidable regret of an agent who acts on the Bayes filter, and an exponentially weighted rule at most 2 log 2 times as much. For an asymmetric chain the regret is affine in the two kinds of error separately rather than in their sum.

## 4. More Than Two Regimes: Switch Costs

With $K$ regimes, a window that contains a switch can be assigned to a third regime. As the switch moves through the window, the mean of the window average travels from the old regime mean to the new one and crosses the decision regions of the regimes in between. Theorem 4.1 extends the half-window law by assigning a cost to each switch.

4.1. The switch-cost law. As in Theorem 3.2, the observations are independent given the regime path, with $Y_{s}∼F_{Es},$ and the decoder depends on the window only through the sum of its observations, with ties broken at random, as (5) does. For $i$ ̸= $j$ and 1 ≤ $k$ ≤ m - 1, let $e_{ji}(k)$ be its error when regime $i$ is current, the $k$ most recent observations come from regime $i$ and the other m - $k$ from regime $j,$ and let $\chi_{ij}(k)$ be the probability that it returns neither $i$ nor $j$ for this composition of the window. The cost of a switch from $j$ to $i$ and the rate of such switches are

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

9

$$
c _ { j i } ( m ) \colon = \frac { 1 } { m - 1 } \sum _ { k = 1 } ^ { m - 1 } e _ { j i } ( k ) , \quad \bar { s } _ { j i } \colon = \mathbb { P } ( E _ { s - 1 } = j , \ E _ { s } = i ) ,
$$

so that ¯ $s=$ ∑i̸=j ¯ sji, and ¯ $s_{ji}=\pi_{j}Q_{ji}$ for a Markov chain. With $P^{(i)}(m)$ and ¯ $P(m)$ as in Theorem 3.2, let

$$
A _ { K } ( m ) \colon = \bar { P } ( m ) + ( m - 1 ) \sum _ { i \neq j } \bar { s } _ { j i } \, c _ { j i } ( m ) . \tag{17}
$$

For $m=1$ the sums are empty, and we set $c_{ji}(1):=0$ and $\chi_{ij}(1):=0,$ so that AK(1) = ¯ P (1).

Theorem 4.1 (Switch-cost law). Let $(E_{t})$ be a stationary process on $K$ regimes, and let $N_{t,m}$ be the number of switches in the trailing window of length $m\let$.

- (i) P( ̂ Et ̸= Et) ≤ AK(m) + P(Nt,m ≥ 2).

- (ii) If $(E_{t})$ is a Markov chain, then P( ̂ Et ̸= Et) ≥ p m-1 min AK(m) and P(Nt,m ≥ 2) ≤ (m-1 2 )(1 - pmin) ¯ s.

- (iii) For $m\ge2$ and i ̸= j, $c_{ji}(m)+c_{ij}(m)=1+\chi_{ij}(m)$, where $\chi_{ij}(m):=$ 1 m-1 ∑m-1 k=1 χij(k). Consequently, if ¯ sij = ¯ sji for every pair, as for a reversible chain,

$$
A _ { K } ( m ) = \bar { P } ( m ) + \bar { s } \, \frac { m - 1 } { 2 } + ( m - 1 ) \sum _ { i < j } \bar { s } _ { i j } \, \chi _ { i j } ( m ) .
$$

Proof. ($i$) Split according to the number of switches in the window. If there is none and $E_{t}=i,$ the error is $P^{(i)}(m),$ and this event has probability at most $\pi_{i}.$ If there is exactly one, regime $j$ occupies the first m - k positions of the window and regime $i$ the last $k,$ for some $j$ ̸= $i$ and 1 ≤ k ≤ m - 1. The error is then $e_{ji}(k),$ and the event requires a switch from $j$ to $i$ at time t - k + 1, which has probability ¯ $s_{ji}$ by stationarity. Bounding the error by one when there are two or more switches,

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq \sum _ { i } \pi _ { i } P ^ { ( i ) } ( m ) + \sum _ { i \neq j } \bar { s } _ { j i } \sum _ { k = 1 } ^ { m - 1 } e _ { j i } ( k ) + \mathbb { P } ( N _ { t , m } \geq 2 ) = A _ { K } ( m ) + \mathbb { P } ( N _ { t , m } \geq 2 ) .
$$

- (ii) For a Markov chain, the two kinds of windows of (i) have probabilities

$$
\pi _ { i } Q _ { i i } ^ { m - 1 } \geq \pi _ { i } \, p _ { \min } ^ { m - 1 } \quad \text {and} \quad \pi _ { j } Q _ { j j } ^ { m - k - 1 } Q _ { j i } Q _ { i i } ^ { k - 1 } \geq \bar { s } _ { j i } \, p _ { \min } ^ { m - 2 } ,
$$

and dropping the windows with two or more switches gives the lower bound. Given the path up to a transition, the transition is a switch with probability at most 1 - pmin. Two given transitions of the window are therefore both switches with probability at most ¯ s(1 - pmin), and there are (m-1 2 ) pairs.

- (iii) A window with $k$ observations from regime $i$ and m - $k$ from regime $j$ gives the same law of the sum, and hence of the decoder's output $D,$ whether $i$ is current after a switch from $j,$ or $j$ is current after a switch from $i$ at the mirrored position. The decoder errs in the first case if D ̸= $i$ and in the second if D ̸= $j,$ so

$$
e _ { j i } ( k ) + e _ { i j } ( m - k ) = \mathbb { P } ( D \neq i ) + \mathbb { P } ( D \neq j ) = 1 + \chi _ { i j } ( k ) .
$$

Summing over $k$ gives the identity. If ¯ sij = ¯ sji, summing over pairs and using ∑i<j ¯ sij = ¯ s/2 gives the last formula. □

For two regimes, χ12 ≡ 0 and ¯ s12 = ¯ s21 = ¯ s/2 for every stationary process, so $A_{2}=A$ and the halfwindow law is the case of a single pair of regimes. Theorem 3.2(i) also removes the term P(Nt,m ≥ 2), by monotonicity. With more regimes this argument fails, because the observations before the last switch may come from a regime farther away than the previous one. The term is of second order in ¯ $sm$ when the switching probabilities are of comparable size.

4. Switch costs and the regime means. Let $µ_{1}<\cdot\cdot\cdot<µ_{K},$ let $R_{i}$ be the decision region of regime $i$ under (5), the interval around $µ_{i}$ bounded by the midpoints between $µ_{i}$ and its neighbours, and for $i$ ̸= j let $hij$ be the distance from $µ_{i}$ to the end point of $R_{i}$ facing $µ_{j}.$

10

A. PAMBUKYAN AND H. NERSISYAN

Proposition 4.2 (Geometry of a switch). Let the emission laws have means $µ_{1}<\cdot\cdot\cdot<µ_{K}$ and finite variances, and consider the decoder (5). As $m→\infty$, for every pair i ̸= j,

$$
c _ { j i } ( m ) \rightarrow c _ { j i } \colon = 1 - \frac { h _ { i j } } { | \mu _ { i } - \mu _ { j } | } , \quad \chi _ { i j } ( m ) \rightarrow 1 - \frac { h _ { i j } + h _ { j i } } { | \mu _ { i } - \mu _ { j } | } .
$$

Hence $c_{ji}\ge1/2$, with equality if and only if no mean lies between $µ_{i}$ and $µ_{j}$. For Gaussian residuals with common variance,

$$
\sum _ { k = 1 } ^ { m - 1 } e _ { j i } ( k ) = m \, c _ { j i } - \frac { 1 } { 2 } + \epsilon _ { m } ,
$$

where $\epsilon_{m}→0$ faster than any power of $m$.

The proof is in Appendix A.2. A switch between neighbouring regimes costs half a window, as with two regimes, and a switch over intermediate regimes costs more, since for a fraction 1 - (hij + hji)/|µi - µj| of its positions the window average lies in their decision regions, where it is wrong for both the old and the new regime. With equally spaced means, a jump across $d$ gaps costs 1 - 1/(2d) of a window. Weighting the costs by the switch rates gives the mean cost of a switch,

$$
\bar { c } \colon = \frac { 1 } { \bar { s } } \sum _ { i \neq j } \bar { s } _ { j i } \, c _ { j i } \in [ \frac { 1 } { 2 } , 1 ) \, ,
$$

and for Gaussian residuals the proposition gives AK(m) = ¯ P (m) + ¯ c ¯ s m - ¯ s/2 + ¯ $s\epsilon^{′}_{m},$ with $\epsilon^{′}_{m}→0$ faster than any power of $m.$ Up to the remainder ¯ $s\epsilon^{′}_{m},$ which can depend on the individual rates ¯ $s_{ji},$ the law depends on the switching only through π, ¯ s and ¯ $c.$

The cost depends on the direction of a switch when the gaps differ, since $h_{ij}$ is measured on the side of arrival, so the error of a window can change when a non-reversible environment is reversed in time (Experiment II). The same argument applies to vector observations and the nearest-mean decoder, whose regions are Voronoi cells. Then $c_{ji}$ is the fraction of the segment from $µ_{j}$ to $µ_{i}$ that lies outside the cell of $µ_{i},$ which equals $1/2$ exactly when no other mean lies in the open ball with diameter $[µ_{j},µ_{i}].$

## 4.3. The optimal window and comparison with the Bayes filter.

Corollary 4.3 (Window rule for $K$ regimes). Let $(E_{t})$ be a stationary Markov chain, let the observations be as in Proposition 4.2, let $P^{⋆}$ and $m^{⋆}$ be as in Corollary 3.3, and let $m_{AK}$ minimize $A_{K}$.

- (i) If pmin > 0 and the infimum $P^{⋆}$ is attained at $m^{⋆}$ , the error of the window $m_{AK}$ is at most $P^{⋆}$ /p $m^{⋆}$-1 min + ($m_{AK}$ -1 2 )(1 - pmin) ¯ s.

- (ii) Let $Q=$ Id $+\varepsilon$Γ for a fixed irreducible generator Γ, and let the emission laws be fixed, with finite exponential moments near zero. Let $I$ be the smallest Chernoff exponent of the single-regime errors, over the regimes and the end points of their decision regions, and assume that every end point of $R_{i}$ lies in the interior of the convex hull of the support of $F_{i}$, so that $0<I<\infty$. As $\varepsilon→0$, the infimum $P^{⋆}$ is eventually attained, and

$$
P ^ { * } = \frac { \bar { c } \, \bar { s } \log ( 1 / \bar { s } ) } { I } \left ( 1 + o ( 1 ) \right ) , \quad m ^ { * } , \, m _ { A _ { K } } = \frac { \log ( 1 / \bar { s } ) } { I } \left ( 1 + o ( 1 ) \right ) .
$$

For Gaussian residuals with common variance, $I=$ ∆$^{2}/(8\sigma^{2})$, with ∆ the smallest gap between the means as in (2), and P ⋆ = 8¯ c κ log(1/κ) (1 + o(1)).

For two regimes ¯ $c=1/2,$ and the corollary reduces to Corollary 3.3(iii). Its proof is in Appendix A.2. The stationary law $\pi$ and the mean cost ¯ $c$ do not depend on $\varepsilon,$ ¯ s and 1-pmin are both proportional to $\varepsilon,$ and the costs $c_{ji}(m)$ depend only on $m$ and the emission laws, so their convergence in Proposition 4.2 is uniform in $\varepsilon.$ This uniformity allows the proof to compare all windows of length $O(1/\varepsilon)$ at once (Lemma A.5), and Lemma A.6 excludes longer windows.

For the Bayes filter, Theorem 1 of Khasminskii and Zeitouni [18] covers any irreducible aperiodic chain with transition probabilities $\varepsilon$Γij, i ̸= j, including chains that forbid some transitions, under the conditions on the emission laws stated after (15), which Gaussian residuals satisfy:

$$
P _ { \text {Bayes} } = \sum _ { i \neq j } \frac { \bar { s } _ { j i } } { \text {KL} ( F _ { i } \, \| \, F _ { j } ) } \, \log ( 1 / \bar { s } ) \, ( 1 + o ( 1 ) ) . \tag{18}
$$

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

11

Thus a switch from $j$ to $i$ costs the filter log(1/¯ s)/KL(Fi ∥ Fj) erroneous steps, against $c_{ji}$ log(1/¯ s)/I for the optimal window. For Gaussian residuals with common variance and equally spaced consecutive means with gap ∆, a switch across $d$ gaps contributes

$$
\left ( 1 - \frac { 1 } { 2 d } \right ) \frac { 8 \sigma ^ { 2 } } { \Delta ^ { 2 } } \, \log ( 1 / \bar { s } ) \quad \text {and} \quad \frac { 2 \sigma ^ { 2 } } { d ^ { 2 } \Delta ^ { 2 } } \, \log ( 1 / \bar { s } )
$$

erroneous steps to the window and to the filter, a ratio of 2d(2d-1), which is two between neighbours, as for two regimes, and twelve for a jump over one regime. The overall ratio of $P^{⋆}$ to (18) is the average of these per-switch ratios weighted by the filter's costs, so it depends on the mix of switches. After a large jump the window average passes through the decision regions of the intermediate regimes, whereas the filter detects the jump quickly.

## 5. Application: The Reflected Walk

In the reflected MMRW itself, the conditional drift of an increment depends on the position, because near a wall a step towards the wall is blocked. We consider nearest-neighbour kernels with

$$
P _ { x , x + 1 } ^ { ( e ) } = u _ { e } , \quad P _ { x , x - 1 } ^ { ( e ) } = d _ { e } \quad ( 0 < x < M ) ,
$$

the remaining mass on staying put, and two kinds of walls. At holding walls a blocked step leaves the walk in place: P (e) 0,1 = ue and P (e) M,M-1 = de, with the remaining mass on staying put. At bouncing walls the walk always moves away: P (e) 0,1 = P (e) M,M-1 = 1. The regimes are indexed so that $E_{t}$ governs the step from Xt-1 to $X_{t},$ and the environment is autonomous: P($E_{t}$+1 = j | E0:t, X0:t) = QEtj. Write

$$
d ( x , e ) \colon = \mathbb { E } [ Y _ { t } \ | \ X _ { t - 1 } = x , \ E _ { t } = e ] , \quad \mathcal { G } _ { s } \colon = \sigma ( X _ { 0 } , \dots , X _ { s - 1 } , E _ { 1 } , \dots , E _ { s } ) , \quad \eta _ { s } \colon = Y _ { s } - d ( X _ { s - 1 } , E _ { s } ) ,
$$

so that d(x, e) = ue - de =: µe in the interior and E[$\eta_{s}$ | Gs] = 0, where $\eta_{s}$ is Gs+1-measurable.

5.1. Raw increments. Visits to a wall can reduce the accuracy of the decoder (5) applied to the raw increments.

Proposition 5.1 (Raw increments). Let $H_{t,m}$ be the event that some step in the window starts at 0 or $M$. For the decoder (5) applied to Ys = Xs - Xs-1 with the interior drifts $µ_{e}$, for every $t\gem\ge1$,

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq 2 \exp \left ( - \frac { m \Delta ^ { 2 } } { 8 } \right ) + \mathbb { P } ( N o S w i t ch c h _ { t , m } ^ { c } ) + \mathbb { P } ( H _ { t , m } ) . \tag{19}
$$

The proof is that of Proposition 3.1, with Hoeffding's lemma in place of the sub-Gaussian assumption (Appendix A.3). The boundary term cannot be avoided with raw increments. Since ¯ Yt,m = (Xt - Xt-m)/m and 0 ≤ Xs ≤ M, | ¯ Yt,m| ≤ M/m whatever the regimes, so long windows of raw increments cannot separate the drifts of a small lattice. In Experiment III the bound (19) never falls below $0.55.$

5.2. Position-aware decoding and the information clock. We now restrict to $K=2.$ The decoder can reduce this loss by using the position of the walk. Let ∆$x$ := d($x$, 2) - d($x$, 1), assumed nonnegative for every $x$ and positive in the interior, let $v_{x}$ be a sub-Gaussian variance proxy for $Y_{t}$ given Xt-1 = $x$ (a quarter of the squared length of its range), and define the per-step signal-to-noise ratio snrx := ∆2x /$v_{x}$, with snrx := 0 when $v_{x}=0.$ The position-aware statistic weights and centres each increment according to its starting position,

$$
V _ { t } \coloneqq \sum _ { s = t - m + 1 } ^ { t } \omega _ { X _ { s - 1 } } \left ( Y _ { s } - \frac { d ( X _ { s - 1 } , 1 ) + d ( X _ { s - 1 } , 2 ) } { 2 } \right ) , \quad \omega _ { x } \coloneqq \frac { \Delta _ { x } } { v _ { x } } \ ( \omega _ { x } \colon = 0 \text { if } v _ { x } = 0 ) , \tag{20}
$$

and the decoder chooses regime 2 if $V_{t}>0$ and regime 1 if $V_{t}<0,$ with ties broken by a fair coin. Steps that cannot distinguish the regimes receive no weight. Unlike the decoder on raw increments, this decoder requires the position-dependent drifts $d(x,e)$ and noise proxies $v_{x},$ but still neither the transition matrix nor the full law of the increments. The information the window carries is measured by the information clock

$$
\mathcal { I } _ { t , m } \colon = t\sum _ { s = t - m + 1 } ^ { t } s n r _ { X _ { s - 1 } } ,
$$

which advances by snrx for each step that starts at $x.$

12

A. PAMBUKYAN AND H. NERSISYAN

Proposition 5.2 (Position-aware decoding). For every $t\gem\ge1$ and every $\iota>0$,

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq e ^ { - \imath / 8 } + \mathbb { P } ( \mathcal { I } _ { t , m } < \iota ) + \mathbb { P } ( N o \text {Switch} ^ { c } _ { t , m } ) . \tag{21}
$$

In particular, if snrx ≥ snrmin > 0 for every $x$, then P( ̂ Et ̸= Et) ≤ e-m snrmin/8 + P(NoSwitchct,m).

Proof. Fix the regime path Et-m+1 = · · · = Et = 1, the case of regime 2 being symmetric. On this path each summand of $V_{t}$ equals ωs(ηs - ∆Xs-1 /2), with ωs := ωXs-1 measurable with respect to $\mathcal{G}_{s}.$ By Hoeffding's lemma, with $\lambda=1/2,$

$$
\mathbb { E } \left [ e ^ { \lambda \omega _ { s } ( \eta _ { s } - \Delta _ { X _ { s - 1 } } / 2 ) } \, | \, \mathcal { G } _ { s } \right ] \leq \exp \left ( - \frac { \sin r _ { X _ { s - 1 } } } { 4 } + \frac { \sin r _ { X _ { s - 1 } } } { 8 } \right ) = e ^ { - \sin r _ { X _ { s - 1 } } / 8 } .
$$

Since snrXs-1 is also Gs-measurable, conditioning successively as in Lemma A.1 and using the autonomy of the environment shows that

$$
Z _ { r } \coloneqq 1 \{ E _ { t - m + 1 \colon r } = 1 \} \exp \left ( r\sum _ { s = t - m + 1 } ^ { r } \left [ \lambda \omega _ { s } \left ( \eta _ { s } - \frac { \Delta _ { X _ { s - 1 } } } { 2 } \right ) + \frac { \text {snr} _ { X _ { s - 1 } } } { 8 } \right ] \right ) , \quad t - m + 1 \leq r \leq t ,
$$

satisfies E[Zr] ≤ P(Et-m+1:r = 1). On the event {Et-m+1:t = 1, Vt ≥ 0, It,m ≥ ι} we have $Z_{t}\gee^{\iota/8},$ so this event has probability at most e-ι/8P(Et-m+1:t = 1). Summing over the two regimes and adding P(It,m < ι) and P(NoSwitchct,m) gives (21). For the second claim, take $\iota=m$ snrmin. □

We consider two boundary mechanisms. With holding walls and $±1$ attempted steps, ue = (1 + µe)$/2$ = 1 - de. In the interior ∆x = ∆ and $v_{x}=1.$ At 0 the increment is 0 or 1, with ∆0 = ∆$/2$ and $v_{0}=1/4,$ and likewise at $M.$ Hence snrx = ∆2 everywhere, and the walls change neither the signal-to-noise ratio of a step nor $\kappa.$ For µ1 = -µ2 the summand of (20) is ∆$Ys$ in the interior and 2∆$(Y_{s}∓^{1}_{2})$ at 0 and $M,$ which in each case is ∆ times the attempted step, so the decoder is the free-walk decoder applied to the attempted steps, in which a blocked step is visible as a zero increment.

With bouncing walls the increment at a wall is the same under both regimes, snr0 = snrM = 0, and the clock advances only in the interior, so $\mathcal{I}_{t,m}$ is ∆2 times the number of interior steps in the window.

## 6. Numerical Experiments

The experiments test each result against exact computation where one is available.1 The stationary error of the uniform window is computed exactly by a forward recursion over the regime and the composition of the window, and the boundary probabilities of the reflected walk exactly from the joint chain $(X_{t},E_{t}).$ The stationary error of the Bayes filter for two regimes is approximated numerically. Its predicted log-odds is a Markov chain on a bounded interval, whose kernel we discretize on 3000 cells. Doubling the number of cells changes the error by at most $0.006$% in every configuration. Simulations cover the decoders and switching laws without a closed form.

Monte Carlo error and tuning. Each simulated error averages the error rates of R independent stationary trajectories. Its standard error is the standard deviation of these rates divided by √$R,$ which accounts for the dependence within a trajectory, and ratios carry delta-method standard errors. Standard errors are given in parentheses or bounded once for a group of values. Tuning parameters, the effective length of exponential weights and the half-width of a centred window, are chosen by grid search on separate trajectories, and the errors are estimated on fresh ones. The uniform window is evaluated at the exact optimum or at the rules of Sections 3 and 4, and needs no tuning.

6.1. Simulation models. Unless stated otherwise the regime chain is the symmetric two-state chain

$$
Q ( p ) = \begin{pmatrix} p & 1 - p \\ 1 - p & p \end{pmatrix} ,
$$

started in stationarity, so that ¯ s = 1 - p and κ = (1 - p)σ2/∆2 . The regime means are µ1 = -∆$/2$ and $µ_{2}=$ ∆$/2,$ and there are three observation models.

- (a) ±1 observations. $Y_{t}\in$ {-1, +1}, independent given the regimes, with P(Yt = +1 | Et = i) = $(1+µ_{i})/2.$ The residuals take values in an interval of length two, so $\sigma=1$ by Hoeffding's lemma.

1The code that generates every figure, table and number in this section is archived as version 1.0.0 [23] and maintained at https://github.com/arinapambukyan/sliding-window-regime-detection.

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

13

- (b) Gaussian residuals. $Y_{t}=µ_{Et}+\sigma_{Et}Z_{t}$ with $Z_{t}$ independent standard normal, and $\sigma_{1}=\sigma_{2}=\sigma$ unless stated otherwise.

- (c) The reflected walk. $X_{t}=$ min{max{Xt-1 + Zt, 0}, $M$}, with attempted steps Zt ∈ ${$-1, +1} drawn as in (a). This is the walk of Section 5 with $u_{e}=(1+µ_{e})/2$ and holding walls. With bouncing walls the walk moves from 0 to 1 and from $M$ to $M$ - 1.

Models (a) and (b) satisfy the assumptions of Theorems 3.2 and 4.1, and with unequal noise levels the half-window law still holds (Section 3).

6. Experiment I: two regimes. Gaussian residuals. We compute the exact error of the trailing uniform window for every window length in 28 symmetric configurations, with $\kappa$ between 10-4 and 10-1 and four signal-to-noise ratios ∆$/\sigma,$ together with the numerically approximated error of the Bayes filter. The same grid is repeated for asymmetric chains with $Q_{21}=3Q_{12}$ and the same switch rate, and two further configurations have unequal noise levels. At ∆ $=\sigma=1$ and four values of $\kappa,$ exponential weights, centred windows and the forward-backward smoother are simulated on 40 trajectories of length 250000, with tuning parameters chosen on 10 separate trajectories. All standard errors are at most $0.0003.$

[figures/fig_002.png]

10¡4

10¡3

10¡2

10¡1

∙ = ¹

$s¾^{2}=$¢2

10¡2

10¡1

100

Error probability

Optimal error

¢$=¾=0:25$

¢$=¾=0:5$

¢$=¾=1$

¢$=¾=2$

uniform window, optimal

Bayes filter min

4∙log(1=∙)

2∙log(1=∙)

10¡4

10¡3

10¡2

10¡1

∙ = ¹

$s¾^{2}=$¢2

0

20

40

60

$m$ ¢$^{2}_{2}¾=$

Optimal window

optimal window $m^{⋆}$ minimiser of $g_{2}$

rule 4z 2

$∙$

8log(1=∙)

u © ¹©$(^{p}u=2)+∙u=2$ª

Figure 2. Experiment I, Gaussian residuals. Optimal error (left) and optimal window in resolution times (right) against κ, with one marker shape for each ∆/σ.

Measured in resolution times, the optimal window and its error are essentially functions of $\kappa$ alone (Figure 2). At $\kappa$ = 10-3 the optimal error is between $0.0172$ and $0.0176$ for ∆$/\sigma\le1$ and $0.0158$ for ∆$/\sigma=2,$ where windows are only a few observations long, and the optimal window is 28-29 resolution times for all four. Both bounds of the half-window law hold in every configuration, including asymmetric switching and unequal noise levels, and at the optimum the factor pm-1 min between them is above 1-2.9% whenever $\kappa$ ≤ 10-3 . At equal $\kappa\le0.03,$ asymmetric switching changes the optimal error by at most $3.2$% and the optimal window by at most 12%. The minimizer $m_{A}$ of the law is within $1.4$% of the optimal error for $\kappa\le0.03,$ against 10-18% for the minimizer of g2. The asymptotics of Corollary 3.3(iii) are approached slowly, as usual for log(1/$\kappa$) rates. At $\kappa$ = 10-4 the optimal error is $0.66$-$0.72$ times $4\kappa$ log(1/$\kappa$), and the filter error is $0.94$ times $2\kappa$ log(1/$\kappa$).

Figure 3 compares window shapes. For $\kappa$ between 10-3 and $0.03,$ exponential weights are within $1.03$-$1.11$ times the error of the Bayes filter (standard errors at most $0.01)$ and uniform windows within $1.15$-$1.38$ times. Both ratios grow towards the limits 2 log 2 and 2 of Proposition 3.4 as $\kappa$ decreases. Offline, the centred window reduces the error of the trailing window by a factor between $1.6$ and $3.0,$ and the Bayes smoother by a further factor between $1.3$ and $2.0.$

14

A. PAMBUKYAN AND H. NERSISYAN

[figures/fig_003.png]

Figure 3. Experiment I, ∆ = σ = 1. Left: best uniform window and best exponential weights relative to the Bayes filter. Right: offline decoding.

10¡3

10¡2

$∙($¢$=¾=1)$

1.00

1.25

1.50

1.75

2.00

Ratio to Bayes filter

2

2log 2

Causal decoders

10¡3

10¡2

$∙($¢$=¾=1)$

10¡2

10¡1

Error probability

Offline decoding

trailing uniform window exponential weights

Bayes filter centred uniform window

Bayes smoother

Non-Markov regimes. We test Theorem 3.2(i) with Gaussian residuals, ∆ $=\sigma=1$ and sojourns of mean 100 drawn from three laws, namely geometric sojourns (the Markov case), regular sojourns, each a sum of four geometric variables, and bursty sojourns, each drawn from an equal mixture of geometric variables with means 10 and 190. On 40 trajectories of length 250000 we compare the uniform window, with the rule $m_{A}=14$ that depends only on the switch rate, the hidden Markov filter with the matching switch rate, and exponential weights tuned on separate trajectories with Markov regimes.

[figures/fig_004.png]

Figure 4. Experiment I, ∆ = σ = 1, with sojourns of mean 100 drawn from three laws.

20

40

60

Window length $m$

0.00

0.05

0.10

0.15

0.20

0.25

0.30

Error probability

Geometric sojourns (Markov)

20

40

60

Window length $m$

Regular sojourns

20

40

60

Window length $m$

Bursty sojourns

uniform window (simulated)

$A(m)$

rule $m_{A}$

hidden Markov filter

exponential weights

The bound holds for all three laws, up to simulation error (Figure 4, standard errors at most $0.0007),$ and is nearly attained for regular sojourns, for which a window rarely contains two switches. At $m_{A}$ the uniform window errs $0.087,0.092$ and $0.073$ for geometric, regular and bursty sojourns, below $A(m_{A})=0.096$ in each case. For bursty sojourns the best window, 19, is longer than $m_{A}.$ The filter remains better by a factor between $1.18$ and 1.28 (standard errors at most $0.002),$ but only the window keeps a guarantee without a model of the sojourns.

Appendix B shows the error as a function of the age of the current regime, which isolates the half-window effect, and repeats the analysis for $±1$ observations.

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

15

6.3. Experiment II: more than two regimes. We compute the exact error of the uniform window for three regimes with means -1, 0 and 1 and $\sigma=1,$ so that ∆ = 1, by a backward recursion over the current regime and the composition of the window. Three chains have the stationary law $(^{1}_{3},^{1}_{3},^{1}_{3})$ and the same switch rate, namely a birth-death chain, which switches only between neighbours, a chain that switches to each of the other two regimes with equal probability, so that a third of the switches jump over the middle regime, and the cycle $1→2→3→1,$ which is not reversible and has the same proportion of jumps. The mean cost of a switch is ¯ $c=1/2$ for the first chain and $7/12$ for the other two. We take $\kappa$ between 10-4 and $0.03,$ and simulate the Bayes filter on 40 trajectories of length 250000.

[figures/fig_005.png]

Figure 5. Experiment II, means -1, 0, 1 and σ = 1. Left: error at κ = 0.01. Middle: cost of a switch (Proposition 4.2). Right: ratio of the optimal window error to the Bayes filter error, with the limits of Corollary 4.3.

10 20 30 40 50

Window length $m$

0.05

0.10

0.15

0.20

0.25

0.30

Error probability

Error, ∙=0:01

neighbours uniform switching

$A_{K}(m)$

20

40

60

80

Window length $m$

0.50

0.60

0.70

0.75

$mc(_{ij}$)

Cost of a switch

into an end regime into the middle over the middle expansion

10¡3

10¡2

∙ = ¹

$s¾^{2}=$¢2

1

2

3

4

Ratio to Bayes filter

2

$28=9$

Window and Bayes filter

neighbours uniform switching cycle limits

Both bounds of the switch-cost law hold in all 18 configurations, and the costs are close to their limits at practical windows (Figure 5). At the optimal window they lie between $0.500$ and $0.507$ for switches between neighbours and between $0.755$ and $0.771$ for jumps, and the expansion of Proposition 4.2 is off by at most 1.1 · 10-3 at $m=40.$

At $\kappa=0.01$ the optimal error is $0.095$ with switches between neighbours and $0.107$ with uniform switching, 13% more at the same switch rate, whereas the two-regime law $A(m),$ which depends on the chain only through ¯ $s,$ is the same for both. Jumps raise the error, but the minimizers of $A_{K}$ and of $A$ are within $0.5$% and $0.4$% of the optimal error in every configuration. At κ = 10-4 the optimal error is $0.72$-$0.73$ times 8¯ c κ log(1/κ), as slow an approach as for two regimes.

At κ = 10-3 the window errs $0.0182$ with switches between neighbours and $0.0207$ with uniform switching, the filter $0.0133$ and $0.0111,$ so the ratio of the window error to the filter error rises from $1.37$ to $1.87,$ and to $2.14$ for the cycle (standard errors at most $0.02),$ whose filter also knows which regime comes next. The simulated filter errors are $0.94$-$1.07$ times the asymptotic formula (18) (standard errors at most $0.01),$ including the birth-death chain and the cycle, which forbid some transitions. With unequally spaced means -1, 0 and 2, reversing the direction of the cycle changes the optimal error at $\kappa=0.01$ from $0.0890$ to $0.0837,$ a factor of $1.063,$ against the asymptotic factor $1.10$ given by the mean costs.

6.4. Experiment III: the reflected walk. We simulate model (c) with $(p,$ ∆$)=(0.97,1.2)$ on lattices of size $M$ between 20 and 160, with holding and with bouncing walls, from the stationary law of $(X_{t},E_{t}),$ on 60 trajectories of length 30000 (standard errors at most $0.0017),$ and compare the decoder on raw increments with the position-aware decoder (20).

With raw increments and holding walls (Figure 6), at $m=5$ the error is $0.147$ for $M=160$ and $0.288$ for $M=20,$ against $0.108$ for the free walk, and the optimal windows, 13, 7, 7 and 7 for increasing $M,$ are longer than the 5 of the free walk. The walk spends between 9% and 41% of the time at a wall, and a window of length 5 meets one with probability between $0.13$ and $0.58.$ The error of the position-aware decoder equals that of the free walk to within $0.002$ at every lattice size and window length, as Section 5 predicts.

16

A. PAMBUKYAN AND H. NERSISYAN

[figures/fig_006.png]

Figure 6. Experiment III, (p, ∆) = (0.97, 1.2). Error with holding (left) and bouncing (middle) walls, and the probability that a window meets a wall (right).

20 40 60 80 100

Window length $m$

0.0

0.1

0.2

0.3

0.4

0.5

Error probability

Holding walls

20 40 60 80 100

Window length $m$

Bouncing walls

20 40 60 80 100

Window length $m$

0.0

0.2

0.4

0.6

0.8

1.0

ℙ(Ht; m)

Wall-encounter probability

$M=20$

$M=40$

$M=80$

$M=160$

raw increments position-aware decoder

free walk simulated

With bouncing walls, between 4% $(M=160)$ and 21% $(M=20)$ of the steps start at a wall and carry no information. The raw-increment decoder loses accuracy as with holding walls, with a best error of $0.276$ for $M=20.$ The best error of the position-aware decoder is $0.111$ for $M=20$ and $0.109$ for $M=160,$ against $0.108.$ Thinning every window by the fraction of wall steps would predict $0.133$ for $M=20.$ The smaller loss is not explained by Proposition 5.2, and we leave it open.

## 7. Discussion

The results quantify the loss incurred by using a window decoder instead of the Bayes filter. A window uses only the regime means, and its length follows from the noise level and the switch rate. For two regimes the half-window bound holds for every stationary switching law, so it remains applicable when the sojourn distribution is unknown, as for bull and bear markets [22]. Under rare Markov switching and Gaussian noise with common variance, the comparison with the Bayes filter, which needs the full model, is sharp, and the uniform window loses asymptotically a factor two.

The same comparison applies to agents that act on the decoded regime, since their avoidable regret is proportional to the decoding error (Remark 3.7). Linear recurrent memories perform well in partially observable reinforcement learning [30]. For two symmetric regimes with rare switches and Gaussian noise with common variance the results measure what such a memory gives up against the belief state, asymptotically at most a factor 2 log 2 for exponential weights, and Proposition 3.5 shows that a linear memory whose weights depend on the switch rate attains the Bayes error to first order.

A single window cannot adapt to small and large switches at once. The simple filters of Khasminskii and Zeitouni [18] close this gap asymptotically with a coarse test followed by likelihood tests over windows whose lengths depend on the pair of regimes. For Gaussian residuals with a common variance these tests reduce to window sums. This suggests that a decoder that combines windows of several lengths, with no more information than the window rule, may attain the Bayes rate, and a non-asymptotic analysis of such a decoder is open. For two regimes a single linear decoder already attains it to first order (Proposition 3.5), with a bound that exceeds the leading term of the Bayes error by a relative amount of order (log(1/κ))-1/4 . We do not know whether a faster rate is possible.

For two regimes, the lower bound in Theorem 3.2 relies on the Markov property, and Experiment I shows that this matters. Under bursty sojourns with the same switch rate, windows frequently contain several switches, the error is substantially smaller than $A(m),$ and the optimal window is longer than $m_{A}.$ Which features of the switching law, beyond the switch rate, determine the error? A sharp answer would require the joint distribution of the switches within a window.

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

17

The window rule requires the regime means, the noise level and the switch rate. How long a single trajectory must be to estimate them, including from labels obtained in hindsight, is a separate question. Without labels, the means must be estimated by clustering, the expectation-maximization algorithm or spectral methods, and the learnability thresholds of [1] become relevant.

When the regimes differ in diffusivity rather than in drift, as in single-particle tracking [25], the decoder must be based on a feature such as the squared increments. For centred Gaussian increments with variances $\sigma_{i}^{2},$ the squared increments are scaled $\chi^{2}_{1}$ variables, which are stochastically ordered and have exponential moments near zero, so Theorem 3.2 and Corollary 3.3(iii) apply to a uniform window of squared increments. For other increment laws these two properties must be checked. The margin bounds would require subexponential residuals, and how best to combine drift and diffusivity features is open.

For the reflected walk with bouncing walls, the position-aware decoder loses much less than the fraction of uninformative wall steps suggests (Experiment III), and we cannot yet explain why. The distribution of the information clock would control one term of Proposition 5.2, but it would not by itself explain the classification error. Finally, when the actions determine what is observed, as in regime-switching bandits [31], exploration interacts with recovery, and the regret identity of Remark 3.7 no longer applies directly.

18

A. PAMBUKYAN AND H. NERSISYAN

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

19

## A.1. Proofs for Section 3.

Proof of Proposition 3.1. Let $S_{t,m}:=$ ∑ts=t-$m$+1 ξs. On NoSwitcht,$m$, ¯ Yt,$m$ - $µ_{Et}$ = St,$m$/$m$, and if $|S_{t,m}|<$ $m$∆$/2,$ then $µ_{Et}$ is the unique nearest mean, since for j ̸= Et

$$
| \bar { Y } _ { t , m } - \mu _ { j } | \geq | \mu _ { j } - \mu _ { E _ { t } } | - | S _ { t , m } | / m > \Delta / 2 .
$$

$$
\mathbb { P } ( \hat { E } _ { t } \neq E _ { t } ) \leq \mathbb { P } ( | S _ { t , m } | \geq m \Delta / 2 ) + \mathbb { P } ( N o S w i t c h _ { ct , m } ^ { c } ) .
$$

For $s<t,\xi_{s}$ is Ht-measurable, so conditioning successively on Ht, Ht-1, . . . and using Assumption 2.1(ii) gives E[eλSt,m ] ≤ emσ2 λ2 /2 for every $\lambda\in$ R, the argument behind the Azuma-Hoeffding inequality [4]. The Chernoff bound on both tails gives P(|St,m| ≥ m∆/2) ≤ 2e-m∆2 /(8σ2 ) , and (8) completes the proof. □

The margin of a window. The proofs of Propositions 3.4 and 3.6 use a bound for general linear decoders under martingale-difference residuals. Let $K=2,$ and consider the linear decoder (6) with weights $w$ on a finite index set $\mathcal{T},$ which may contain times after $t.$ The weight carried by the current regime and the resulting margin are

$$
W _ { t } \colon = \sum _ { s \in \mathcal { T } } w _ { s } 1 \{ E _ { s } = E _ { t } \} , \quad \frac { \Delta } { 2 } \left ( 2 W _ { t } - 1 \right ) . \tag{23}
$$

The margin is the distance from $\theta$ to the conditional mean of $S_{t}$ given the regimes, signed so that it is positive when the decoder is correct on average.

Lemma A.1 (Moment generating function along a regime path). Let Assumption 2.1 hold, let $1\lea\leb$, let $e=(e_{a},...,e_{b})$ be a regime path, and let $c_{s}\in$ R for $s\in\mathcal{T}⊂{a,...,b}$. Then

$$
\mathbb { E } \left [ 1 \{ E _ { a \colon b } = e \} \exp \left ( \sum _ { s \in \mathcal { T } } c _ { s } \xi _ { s } \right ) \right ] \leq \exp \left ( \frac { \sigma ^ { 2 } } { 2 } \sum _ { s \in \mathcal { T } } c _ { s } ^ { 2 } \right ) \mathbb { P } ( E _ { a \colon b } = e ) .
$$

Proof. Put $c_{s}:=0$ for $s\in/$ $\mathcal{T}$ and $Z_{r}:=$ 1{Ea:r = ea:r} exp(∑rs=a csξs) for $a\le$ $r\le$ $b.$ The variable Zr-1 is measurable with respect to Fr-1 := σ(E1, . . . , $E_{r}$-1, Y1, . . . , Yr-1) ⊂ Hr, and $E_{r}$ is Hr-measurable. Assumption 2.1(ii) and then (i) give

$$
\mathbb { E } [ Z _ { r } ] \leq e ^ { \sigma ^ { 2 } c _ { r } ^ { 2 } / 2 } \, \mathbb { E } \left [ Z _ { r - 1 } 1 \{ E _ { r } = e _ { r } \} \right ] = e ^ { \sigma ^ { 2 } c _ { r } ^ { 2 } / 2 } \, Q _ { e _ { r - 1 } e _ { r } } \, \mathbb { E } [ Z _ { r - 1 } ] ,
$$

because E[1{Er = er} | Fr-1] = QEr-1er and Er-1 = er-1 wherever Zr-1 ̸= 0. Since E[Za] ≤ eσ2 c2a /2P(Ea = $e_{a}),$ induction gives the claim. □

Theorem A.2 (Margin bound). Under Assumption 2.1, the linear decoder (6) satisfies, counting ties as errors,

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq \mathbb { E } \left [ \exp \left ( - \frac { \Delta ^ { 2 } \left ( 2 W _ { t } - 1 \right ) _ { + } ^ { 2 } } { 8 \sigma ^ { 2 } \| w \| ^ { 2 } } \right ) \right ] , \quad \| w \| ^ { 2 } \colon = \sum _ { s \in \mathcal { T } } w _ { s } ^ { 2 } .
$$

Proof. Let $[a,b]$ be the smallest interval containing $\mathcal{T}∪{t}$ and fix a regime path $e$ on it, with margin M($e$) = ∆2 (2W ($e$) - 1). Write $\epsilon:=1$ if $e_{t}=1$ and $\epsilon$ := -1 if $e_{t}=2.$ Since µ$e_{s}$ - θ = ±∆$/2$ according to whether $e_{s}$ is regime 2 or 1, on ${E_{a:b}=e}$ the decoder errs if and only if $\epsilon$ ∑$_{s\in\mathcal{T}}w_{s}\xi_{s}\geM(e).$ For $\lambda\ge0,$ Markov's inequality and Lemma A.1 give

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } , \ E _ { a \colon b } = e ) \leq e ^ { - \lambda M ( e ) + \lambda ^ { 2 } \sigma ^ { 2 } \| w \| ^ { 2 } / 2 } \, \mathbb { P } ( E _ { a \colon b } = e ) .
$$

$$
T a k e \ \lambda = M ( e ) _ { + } / ( \sigma ^ { 2 } \| w \| ^ { 2 } ) \text { and sum over } e .
$$

For the trailing uniform window, Wt ≥ min{τt, m}/m, so the bound depends only on how long ago the last switch occurred. For a stationary two-state chain the age has a simple law. A switch into regime $i$ at a given time has probability πjQji = πiQij = ¯ s/2, j ̸= $i$, so that

$$
\mathbb { P } ( \tau _ { t } = k , \ E _ { t } = i ) = \frac { \bar { s } } { 2 } \, Q _ { i i } ^ { k - 1 } , \quad iik \geq 1 . \tag{25}
$$

## Appendix A. Proofs

Hence Corollary A.3 (Half-window bound). Under Assumption 2.1, for a stationary two-state chain and the trailing uniform window of length $m\let$,

20

A. PAMBUKYAN AND H. NERSISYAN

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) & \leq \mathbb { P } ( \tau _ { t } \geq m ) \, e ^ { - m \Delta ^ { 2 } / ( 8 \sigma ^ { 2 } ) } + \frac { \bar { \frac { m } { 2 } } - 1 } { 2 } \sum _ { k = 1 } ^ { m - 1 } \left ( Q _ { 1 1 } ^ { k - 1 } + Q _ { 2 2 } ^ { k - 1 } \right ) \exp \left ( - \frac { \Delta ^ { 2 } \left ( 2 k - m \right ) ^ { 2 } _ { + } } { 8 \sigma ^ { 2 } m } \right ) \\ & \leq e ^ { - m \Delta ^ { 2 } / ( 8 \sigma ^ { 2 } ) } + \bar { s } \left ( \frac { m } { 2 } + 1 + \frac { \sigma } { \Delta } \sqrt { \frac { \pi m } { 2 } } \right ) . \tag{26}
$$

Proof. Insert $W_{t}\ge$ min{τt, m}/m and $∥w∥^{2}=1/m$ into (24) and use (25). For the second line, bound Qk-1 ii by one. The $⌊m/2⌋$ terms with $2k\lem$ are at most one, and the remaining terms, indexed by j = 2k -m ≥ 1 in steps of two, sum to at most

$$
1 + \frac { 1 } { 2 } \int _ { 0 } ^ { \infty } e ^ { - x ^ { 2 } \Delta ^ { 2 } / ( 8 \sigma ^ { 2 } m ) } \, d x = 1 + \frac { \sigma } { \Delta } \sqrt { \frac { \pi m } { 2 } } .
$$

The switching term of $g_{2}$ is 1 - pm-1 min ≈ (1 - pmin) m, whereas here it is about ¯ $sm/2.$ Under martingaledifference residuals, a switch thus causes an error essentially only when it lies in the most recent half of the window, which Figure 7 shows directly. Under independence, Theorem 3.2 makes the average cost of a switch exactly one half.

Unequal noise levels. Gaussian residuals with standard deviations σ1 ̸= σ2 are not stochastically ordered, but $\psi_{1}$ and $\psi_{2}$ are still nonincreasing, which is all the proof of Theorem 3.2 uses. With $k$ observations from the current regime $1,\psi_{1}(k)=$ ¯Φ$(f(k))$ with $f(k):=$ ∆($k$ - m/2)/($k$σ2 1 + (m - $k$)σ2 2 )1/2 , whose derivative has the sign of $k$(σ2 1 - σ2 2 )/2 + m(σ2 1 + 3σ2 2 )/4. This is affine in $k$ and positive at $k=0$ and $k=m,$ hence on $[0,m],$ and symmetrically for $\psi_{2}.$

Corollary A.4 (Sharper bounds for the symmetric chain). In the setting of Theorem 3.2(i), with $F_{1}$ stochastically smaller than $F_{2}$, let $(E_{t})$ be the symmetric chain $Q(p)$ and r := ⌈m/2⌉ - 1. Then

$$
\bar { P } ( m ) + ( m - 1 ) ( 1 - p ) p ^ { m - 2 } \left ( \frac { 1 } { 2 } - \bar { P } ( m ) \right ) \leq \mathbb { P } ( \hat { E } _ { t } \neq E _ { t } ) \leq p ^ { m - 1 } \bar { P } ( m ) + 1 - p ^ { r } + 1 \{ m \ e v e n \} \, \frac { 1 } { 2 } \left ( 1 - p \right ) p ^ { m / 2 - 1 } .
$$

The upper bound is at most the single-regime error plus the probability 1 - pr that the last switch lies in the more recent half of the window, with half weight for a switch exactly in the middle, and it never exceeds one. The lower bound is at least the single-regime error whenever ¯ $P(m)\le_{2}^{1}.$

Proof of Corollary A.4. For the symmetric chain, P(τt = k, Et = i) = 12 (1 - p)pk-1 for $k\ge1,$ and P(τt ≥ m, Et = i) = 12 pm-1 . The argument of Theorem 3.2(i) therefore gives

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq p ^ { m - 1 } \bar { P } ( m ) + \frac { 1 - p } { 2 } \sum _ { k = 1 } ^ { m - 1 } p ^ { k - 1 } ( \psi _ { 1 } ( k ) + \psi _ { 2 } ( k ) ) .
$$

For $k<m/2,$ pairing gives ψ2(m - k) = 1 - ψ1(k), so

$$
p ^ { k - 1 } \psi _ { 1 } ( k ) + p ^ { m - k - 1 } \psi _ { 2 } ( m - k ) \leq p ^ { k - 1 } \left ( \psi _ { 1 } ( k ) + \psi _ { 2 } ( m - k ) \right ) = p ^ { k - 1 } ,
$$

and likewise with the regimes exchanged. For even $m$ the term $k=m/2$ contributes pm/2-1 ($\psi_{1}(m/2)+$ $\psi_{2}(m/2)$) = pm/2-1 . Summing over the $r$ values $k<m/2,$

$$
\frac { 1 - p } { 2 } \sum _ { k = 1 } ^ { m - 1 } p ^ { k - 1 } \left ( \psi _ { 1 } ( k ) + \psi _ { 2 } ( k ) \right ) \leq ( 1 - p ) \sum _ { k = 1 } ^ { r } p ^ { k - 1 } + 1 \{ m \text { even} \} \, \frac { 1 - p } { 2 } \, p ^ { m / 2 - 1 } ,
$$

which is the upper bound. For the lower bound, keep the events $\mathcal{A}_{k,i}$ of the proof of Theorem 3.2(ii), which have probability 1 2 (1 - p)pm-2 and error $\psi_{i}(k).$ On the rest of ${\tau_{t}=k,E_{t}=i},$ which has probability 12 (1 - p)(pk-1 - pm-2 ), the error is at least $\psi_{i}(m)=P^{(i)}(m)$ by monotonicity. Since ∑k<m(1 - p)pk-1 = 1 - pm-1 ,

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \geq \bar { P } ( m ) - ( m - 1 ) ( 1 - p ) p ^ { m - 2 } \bar { P } ( m ) + \frac { ( 1 - p ) p ^ { m - 2 } } { 2 } \sum _ { k = 1 } ^ { m - 1 } ( \psi _ { 1 } ( k ) + \psi _ { 2 } ( k ) ) ,
$$

and the pairing identity gives the lower bound.

□

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

21

Comparing all windows. The sharp asymptotics of Corollary 3.3, Proposition 3.4 and Corollary 4.3 rest on one lemma, which bounds the error of every competing window from below at once. What makes the comparison uniform is that the lower bound (iii) holds for every window length, with functions $F$ and $r$ that do not depend on the switching probabilities.

Lemma A.5 (Comparing all windows). Let $s→$ 0, write $ℓ$ := log(1/$s$), and for each $s$ let $P_{s}\ge$ 0 be a function on a set $\mathcal{M}_{s}⊂$ $[1,C/s]$ of window lengths, with $C$ fixed. Let $a,b,I>0$ be constants and $F,r$ functions on $[1,\infty)$, not depending on $s$, such that

- (i) for every $\delta>0$ there is $c_{\delta}>0$ with F (m) ≥ cδe-m(I+δ) for all $m\ge1$,

- (ii) $r\ge0$, and $r(m)→1$ as $m→\infty$,

(iii) for all $m\in\mathcal{M}_{s}$,

$$
P _ { s } ( m ) \geq ( 1 - a s ) ^ { m } \left \lceil F ( m ) + b \, s \left ( m - 1 \right ) r ( m ) \right \rceil - \epsilon _ { s } ,
$$

where $\epsilon_{s}=o(sℓ)$ does not depend on $m$.

Then infm∈$\mathcal{M}_{s}$ Ps(m) ≥ (bsℓ/I)(1 - o(1)). If moreover $m_{s}\in$ $\mathcal{M}_{s}$ and $P_{s}(m_{s})\le$ $(bsℓ/I)(1+o(1))$, then $m_{s}=(ℓ/I)(1+o(1))$.

Proof. Fix $\eta\in(0,1/2),$ put $\delta:=\etaI/2,$ and let $s$ be small. We use (1 - as)m ≥ 1 - asm and, for $as\le1/2,$ (1 - as)m ≥ e-2asm. Split $\mathcal{M}_{s}$ into three ranges.

$$
( a ) \ m \leq ( 1 - \eta ) \ell / I . \text { Then } ( 1 - a s ) ^ { m } \geq 1 - a s \ell / I \geq 1 / 2 , \text { and since } ( 1 - \eta ) ( 1 + \eta / 2 ) \leq 1 - \eta / 2 ,
$$

$$
P _ { s } ( m ) \geq \frac { 1 } { 2 } c _ { \delta } \, s ^ { ( 1 - \eta ) ( 1 + \eta / 2 ) } - \epsilon _ { s } \geq \frac { 1 } { 2 } c _ { \delta } \, s ^ { 1 - \eta / 2 } - \epsilon _ { s } .
$$

- (b) (1 - η)ℓ/I < m ≤ 1/(asℓ). Then (1 - as)m ≥ 1 - 1/ℓ. Since $r$ does not depend on $s$ and $r(m)→1,$ $r$ ≥ 1 - η on [(1 - η)ℓ/I, ∞) for small $s,$ and

$$
P _ { s } ( m ) \geq \left ( 1 - \frac { 1 } { \ell } \right ) ( 1 - \eta ) \, b \, s \, ( m - 1 ) - \epsilon _ { s } \geq ( 1 - \eta ) ^ { 2 } \, \frac { b s \ell } { I } \, ( 1 - o ( 1 ) ) .
$$

- (c) 1/(asℓ) < m ≤ C/s. Then (1 - as)m ≥ e-2aC and, for small $s,r(m)\ge1/2,$ so

$$
P _ { s } ( m ) \geq e ^ { - 2 a C } \, \frac { b } { 2 } \left ( \frac { 1 } { a \ell } - s \right ) - \epsilon _ { s } .
$$

Each bound holds uniformly over its range, and the bounds in (a) and (c), divided by $sℓ,$ tend to infinity. Hence infMs Ps ≥ (1 - $\eta$)2 (bsℓ/I)(1 - o(1)), and $\eta$ is arbitrary. For the second claim, (a) and (c) show that $ms$ lies in range (b) for small $s,$ so $ms$ > (1 - $\eta$)ℓ/I, and by (iii)

$$
\left ( 1 - \frac { 1 } { \ell } \right ) r ( m _ { s } ) \, b \, s \left ( m _ { s } - 1 \right ) - \epsilon _ { s } \leq P _ { s } ( m _ { s } ) \leq \frac { b s \ell } { I } \left ( 1 + o ( 1 ) \right ) .
$$

Since $m_{s}→\infty,r(m_{s})→1,$ so $m_{s}\le(ℓ/I)(1+o(1)),$ and $\eta$ is arbitrary. □

Long windows. Lemma A.5 compares windows of length at most $C/s.$ For two regimes, longer windows are excluded by the identity (12). For more regimes the chain need not be reversible, and a rotation of sojourns replaces the time reversal.

Lemma A.6 (Long windows). Let $(E_{t})$ be a stationary Markov chain with transition matrix $Q$, let the observations be independent given the regime path with $Y_{s}∼F_{Es}$ , and apply the decoder (5) to the trailing window of length $m\let$. Let

$$
\rho \colon = \min \left \{ 1 , \ \frac { \pi _ { b } Q _ { c a } } { \pi _ { a } Q _ { a b } } \ \colon \ a \neq b , \ c \neq a , \ Q _ { a b } > 0 , \ Q _ { c a } > 0 \right \} .
$$

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \geq \frac { \rho } { 1 + \rho } \, \mathbb { P } ( E _ { t - m + 1 } \neq E _ { t } , \ Q _ { E _ { t } E _ { t - m + 1 } } > 0 ) .
$$

Then

For two regimes $\rho=1$, and the bound reduces to the switching term 12 P(Et-m+1 ̸= Et) of Theorem 3.2(ii).

Proof. Given the regime path $e$ of the window, the window sum has a law that depends only on the composition $n(e)$ of the window, the number of its observations from each regime, so the decoder returns regime $r$ with a probability $g_{r}(n(e)).$ Writing P(n) and P($n,$ $r$) for the probabilities that the window has composition $n,$ and in addition that $E_{t}=r,$

22

A. PAMBUKYAN AND H. NERSISYAN

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) = \sum _ { n } \left [ \mathbb { P } ( n ) - \sum _ { r } g _ { r } ( n ) \, \mathbb { P } ( n , r ) \right ] \geq \sum _ { n } \left [ \mathbb { P } ( n ) - \max _ { r } \mathbb { P } ( n , r ) \right ] .
$$

Write a path as a sequence of sojourns in regimes $r_{1},...,r_{J}$ with lengths $ℓ_{1},...,ℓ_{J},$ oldest first, so that

$$
\mathbb { P } ( e ) = \pi _ { r _ { 1 } } \prod _ { j = 1 } ^ { j } Q _ { r _ { j } r _ { j } } ^ { \ell _ { j } - 1 } \prod _ { j = 1 } ^ { j - 1 } Q _ { r _ { j } r _ { j + 1 } } ,
$$

and let $B$ be the set of paths with rJ ̸= r1 and $Q_{rJr1}>0.$ Moving the oldest sojourn to the end maps $e\inB$ to the path $e^{′}$ with sojourns $(r_{2},ℓ_{2}),...,(r_{J},ℓ_{J}),(r_{1},ℓ_{1}).$ The map is injective, $e^{′}$ has the same composition as $e$ and current regime r1 ̸= rJ , and

$$
\frac { \mathbb { P } ( e ^ { \prime } ) } { \mathbb { P } ( e ) } = \frac { \pi _ { r _ { 2 } } Q _ { r _ { J } r _ { 1 } } } { \pi _ { r _ { 1 } } Q _ { r _ { 1 } r _ { 2 } } } \geq \rho .
$$

Fix $n$ and let $r^{⋆}$ maximize P($n$, r). The map sends the paths of $B$ with composition $n$ and current regime $r^{⋆}$ to paths with composition $n$ and another current regime, so P($n$) - P($n$, $r^{⋆}$ ) ≥ ρ P($B,$ $n$, $r^{⋆}$ ), and trivially P($n$) - P($n$, $r^{⋆}$ ) ≥ P($B,$ $n$) - P($B,$ $n$, $r^{⋆}$ ). Multiplying the second inequality by $\rho\le$ 1 and adding gives P($n$) - P($n$, $r^{⋆}$ ) ≥ ρ P($B,$ $n$)/(1 + ρ), and summing over $n$ proves the bound. For two regimes $r_{2}=r_{J}$ on $B,$ so the ratio is $\pi_{r2}Q_{r2r1}/(\pi_{r1}Q_{r1r2})=1,$ and P(Et-m+1 ̸= Et) = 2π1π2(1 - λm-1 ). □

Proof of Corollary 3.3. (i) Let $p_{min}>0,$ and write $P(m)$ for the error of the window of length $m.$ For every $m\ge$ 1, the two bounds of Theorem 3.2(ii) and the minimality of $m_{A}$ give $P(m_{A})\le$ A($m_{A}$) ≤ $A(m)\le$ $P(m)$/p m-1 min . If the infimum $P^{⋆}$ is attained at $m^{⋆},$ taking $m=m^{⋆}$ gives the bound $P^{⋆}$ /p m⋆-1 min .

- (ii) Setting the derivative to zero gives $\phi(z)$∆2/(4σ2 z) = ¯ s with $z=$ $√$$m$ ∆$/(2\sigma).$

- (iii) Write ε := 1 - pmin, ℓ := log(1/¯ s), and $P(m)$ for the error of the window of length $m.$ Since the switching probabilities have a fixed ratio, π and a := ε/¯ s are constants, and $a\ge1$ because ¯ $s\le\varepsilon.$

Long windows. For small ε, 0 ≤ λ = 1 - Q12 - Q21 ≤ 1 - ε, so Theorem 3.2(ii) gives $P(m)\ge\pi_{1}\pi_{2}$ (1 - (1 - ε)m-1 ) ≥ π1π2(1 - e-1 ) whenever m - 1 ≥ 1/ε. By the upper bound below, P ⋆ $→0,$ so for small ¯ $s$ the optimum lies among the windows of length at most 2/ε ≤ 2/¯ $s$, and it suffices to apply Lemma A.5 with $s$ := ¯ $s$ to these windows.

Single-regime errors. By Chernoff's bound, P (i) (m) ≤ e-mIi . The lower bound in Cram´er's theorem [11, Theorem 2.2.3], applied to the open half-line beyond $\theta,$ and the continuity of the rate function at $\theta,$ an interior point of its domain, give lim infm m-1 log P (i) (m) ≥ -Ii. Since $P^{(i)}(m)>0$ for every $m,$ for every $\delta>0$ there is $c_{\delta}>0$ with P (i) (m) ≥ cδe-m(Ii+δ) for all $m.$ Hence, with $\pi_{min}:=$ mini πi,

$$
\pi _ { \min } \, c _ { \delta } \, e ^ { - m ( I + \delta ) } \leq \bar { P } ( m ) \leq e ^ { - m I } .
$$

Upper bound. For $m_{0}:=⌈ℓ/I⌉,$ which is at most $2/\varepsilon$ for small ¯ $s,$ ¯ P (m0) ≤ ¯ $s,$ so the upper bound of Theorem 3.2(ii) gives

$$
P ^ { * } \leq P ( m _ { 0 } ) \leq A ( m _ { 0 } ) \leq \bar { s } + \frac { \bar { s } \, \ell } { 2 I } = \frac { \bar { s } \, \ell } { 2 I } \left ( 1 + o ( 1 ) \right ) .
$$

Lower bound. By Theorem 3.2(ii), for every $m,$

$$
P ( m ) \geq p _ { \min } ^ { m - 1 } A ( m ) \geq ( 1 - a \bar { s } ) ^ { m } \left [ \bar { P } ( m ) + \frac { \bar { s } } { 2 } \left ( m - 1 \right ) \right ] ,
$$

which is condition (iii) of the lemma with F := ¯ P , b := 1/2, r ≡ 1 and $\epsilon_{s}:=0.$ The lemma gives $P^{⋆}$ ≥ (¯ sℓ/(2I))(1 - o(1)) and, with the upper bound, m⋆ $=(ℓ/I)(1+o(1)).$ The function $A$ satisfies the same condition and $A(m_{A})\leA(m_{0}).$ Since $A$(m) ≥ ¯ s(m - 1)/2, also mA ≤ 1 + 2A(m0)/¯ s = O(ℓ), and the lemma gives $m_{A}=(ℓ/I)(1+o(1)).$

Gaussian residuals. Here Ii = (θ - µi)2 /(2σ2 ) = ∆$^{2}/(8\sigma^{2}),$ and both $ℓ$ and $z_{\kappa}^{2}/2$ equal log(1/κ)(1 + $o(1)).$ □

Proof of Proposition 3.4. By Cauchy-Schwarz, 1 4 = (∫ $u_{g}$ 0 $g$)2 ≤ $u_{g}$ ∫ $u_{g}$ 0 g2 ≤ $c_{g}.$ Let $G(u):=$ ∫ $_{0}^{u}g$ and $v_{g}:=$ ∫ $g^{2},$ which is finite because $g\leg(0).$ Since $g$ is nonincreasing and ∫ ∞ $u_{g}$ $g$ = 1/2, $g$ is positive on $[0,u_{g}]$ and on a right neighbourhood of $u_{g}.$

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

23

Weights. By stationarity and reversibility, Et, Et-1, . . . , E1 are the first $t$ states of a stationary symmetric chain. Theorem A.2 bounds the error at time $t,$ and for Gaussian residuals the formula used below gives it, as the expectation of a bounded continuous function of these states and of the weights $g(j/L)/$ ∑$_{k<t}g(k/L),$ $0\lej<t.$ These converge as $t→\infty,$ so by dominated convergence $P_{L}$ obeys the same bound, and the same formula, with the weights

$$
w _ { t - j } ^ { ( L ) } \colon = \frac { g ( j / L ) } { \sum _ { k \geq 0 } g ( k / L ) } , \quad j \geq 0 ,
$$

on a regime path extended to the infinite past. Write $G_{L}(x):=$ ∑0≤j<x w(L) t-j . Since $g$ is nonincreasing, comparing sums with integrals gives $L\le$ ∑$_{k\ge0}g(k/L)\le$ $L+g(0)$ and $LG(u)\le$ ∑$_{0\lej<uL}g(j/L)\le$ $LG(u)+g(0),$ and likewise for $g^{2}.$ Hence, for all $u\ge0$ and $L\ge1,$

$$
| G _ { L } ( u L ) - G ( u ) | \leq \frac { g ( 0 ) } { L } , \quad \frac { v _ { g } } { ( 1 + g ( 0 ) / L ) ^ { 2 } } \leq L \| w ^ { ( L ) } \| ^ { 2 } \leq v _ { g } + \frac { g ( 0 ) ^ { 2 } } { L } . \tag{28}
$$

Upper bound. Since the $\tau_{t}$ most recent observations come from the current regime, Wt ≥ GL($\tau_{t}$). Fix $\delta\in(0,1/4)$ and let

$$
\eta \colon = 2 G ( u _ { g } + \delta ) - 1 > 0 , \quad u _ { \infty } \colon = \inf \{ u \colon 2 G ( u ) - 1 \geq 1 - \delta \} .
$$

By (28), for $L\ge4g(0)/$ min{η, δ}, 2GL(k)-1 ≥ η/2 for $k>(u_{g}+\delta)L$ and 2GL(k)-1 ≥ 1-2δ for $k>u_{\infty}L.$ Split (24) according to $\tau_{t}\le(u_{g}+\delta)L,(u_{g}+\delta)L<\tau_{t}\leu_{\infty}L$ and $\tau_{t}>u_{\infty}L,$ and use P(τt = k) ≤ 1 - p for the symmetric chain. With $\alpha_{L}:=$ ∆$^{2}/(8\sigma^{2}∥w^{(L)}∥^{2}),$

$$
P _ { L } \leq ( 1 - p ) ( u _ { g } + \delta ) L + ( 1 - p ) \, u _ { \infty } L \, e ^ { - \eta ^ { 2 } \alpha _ { L } / 4 } + e ^ { - ( 1 - 2 \delta ) ^ { 2 } \alpha _ { L } } .
$$

Take L := 8(1+δ)2 (1-2δ)-2 vg(σ2/∆2 ) log(1/κ). For small $\kappa,L∥w^{(L)}∥^{2}\le(1+\delta)v_{g}$ by (28), so (1-2δ)2αL ≥ $(1+\delta)$ log(1/κ) and $\alpha_{L}\ge$ log(1/κ). The last two terms are then at most (1 - p)u∞L κη2 /4 + κ1+δ = $o(\kappa$ log(1/κ)), and the first is 8(ug + δ)(1 + δ)2 (1 - 2δ)-2 vg κ log(1/κ). Let $\delta→0.$

Lower bound. Let the residuals be independent $N(0,\sigma^{2})$ variables, independent of the regimes. Given the regime path, St is normal with variance $\sigma^{2}∥w∥^{2},$ and the decoder errs with probability ¯Φ(∆(2Wt - $1)/(2\sigma∥w∥)$), which is at least ¯Φ(∆$/(2\sigma∥w∥))$ on every path. Fix $\delta\in(0,$ min{1, ug}). Since $g>0$ on $[0,u_{g}],$ η := 1 - 2G(ug - δ) > 0. Choose $c>u_{g}$ with 1 - G(c) ≤ η/8. By (28) there is L0 ≥ (1 - δ)vg, depending on $g,\delta$ and ∆$/\sigma$ but not on $p,$ such that for every $L\geL_{0}:$

- (a) L∥w(L) ∥2 ≥ (1 - δ) vg,

- (b) g(0)/L ≤ η/8, so that $G_{L}$((ug - δ)L) ≤ G(ug - δ) + η/8 and 1 - $G_{L}$(cL) ≤ η/4,

- (c) ¯Φ(η∆/(8σ∥w(L) ∥)) ≤ δ.

Let $L\geL_{0}$ and, for 1 ≤ k ≤ (ug - δ)L, let $B_{k}$ be the event that $\tau_{t}=k$ and no other switch occurs in the last $⌈cL⌉$ steps. On $B_{k}$ the current regime carries the weights at lags $j<k$ and at most those at lags $j\gecL,$ so by (b)

$$
2 W _ { t } - 1 \leq 2 \left ( G ( u _ { g } - \delta ) + \frac { \eta } { 8 } + \frac { \eta } { 4 } \right ) - 1 = - \frac { \eta } { 4 } ,
$$

and by (c) the error is at least 1 - δ. For the symmetric chain P(Bk) ≥ (1 - p)pcL, and the event that no switch occurs in the last $⌈cL⌉$ steps has probability at least $p^{cL}.$ These events are disjoint, so by (a)

$$
P _ { L } \geq p ^ { c L } \left [ ( 1 - \delta ) ( 1 - p ) \left ( ( u _ { g } - \delta ) L - 1 \right ) + \bar { \Phi } \left ( \frac { \Delta } { 2 \sigma } \sqrt { \frac { L } { ( 1 - \delta ) v _ { g } } } \right ) \right ] , \quad L \geq L _ { 0 } .
$$

For $L<L_{0},∥w^{(L)}∥$ $\ge$ $w_{t}^{(L)}$ $\ge$ $g(0)/(g(0)+L_{0}),$ so $P_{L}\ge$ ¯Φ(∆$(g(0)+L_{0})/(2\sigmag(0))$), a positive constant independent of $p.$

We apply Lemma A.5 with s := 1 - p and the variable m := L/((1 - δ)vg), which ranges over $\mathcal{M}_{s}:=$ {L/((1 - δ)vg) : L0 ≤ L ≤ C/(1 - p)} ⊂ [1, C′/s], C ′ := C/((1 - δ)vg). Put

$$
F ( m ) \colon = \bar { \Phi } \left ( \frac { \Delta \sqrt { m } } { 2 \sigma } \right ) , \quad b \colon = ( 1 - \delta ) ^ { 2 } ( u _ { g } - \delta ) v _ { g } , \quad r \equiv 1 , \quad a \colon = 2 c ( 1 - \delta ) v _ { g } , \quad \epsilon _ { s } \colon = s .
$$

Since log p ≥ -2(1 - p) for p ≥ 1/2, pcL ≥ e-asm ≥ (1 - as)m. The bracket in (29) is at least F (m) + bs(m - 1)-s, and the Mills-ratio bound ¯Φ$(x)\gex\phi(x)/(1+x^{2})$ gives condition (i) of the lemma with $I:=$ ∆$^{2}/(8\sigma^{2}).$

24

A. PAMBUKYAN AND H. NERSISYAN

Hence

$$
\inf _ { L _ { 0 } \leq L \leq C / ( 1 - p ) } P _ { L } \geq \frac { b ( 1 - p ) \log ( 1 / ( 1 - p ) ) } { I } \left ( 1 - o ( 1 ) \right ) = 8 ( 1 - \delta ) ^ { 2 } ( u _ { g } - \delta ) \, v _ { g } \, \kappa \log ( 1 / \kappa ) \left ( 1 - o ( 1 ) \right ) ,
$$

since log(1/(1-p)) = log(1/κ)(1+o(1)) for fixed ∆$/\sigma.$ With the constant bound for $L<L_{0},$ the same holds for the infimum over 1 ≤ L ≤ C/(1-p), and letting $\delta→0$ gives the lower bound $8c_{g}\kappa$ log(1/κ)(1-o(1)), and the window of the upper bound has L = O(log(1/κ)) ≤ C/(1 - p). The values of $c_{g}$ follow from $u_{g}=1/2,$ $v_{g}=1$ for uniform windows and $u_{g}=$ log $2,v_{g}=1/2$ for exponential weights. □

Proof of Proposition 3.5. Let $n:=a+b$ and $\alpha:=$ ∆$^{2}/(8\sigma^{2}∥w∥^{2}).$ The $\tau_{t}$ most recent observations come from the current regime, so $W_{t}$ is at least the weight of the $\tau_{t}$ most recent observations, which is $k/(2a)$ for $\tau_{t}=k\le$ $a,1/2+j/(2b)$ for $\tau_{t}=a+j$ with $0\le$ $j\le$ $b,$ and 1 for $\tau_{t}\ge$ $n.$ By Theorem A.2 and P($\tau_{t}$ = k) ≤ 1 - p = ¯ s,

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq \bar { s } \, a + \bar { s } b\sum _ { j = 1 } ^ { b } e ^ { - \alpha j ^ { 2 } / b ^ { 2 } } + e ^ { - \alpha } \leq \bar { s } \, a + \bar { s } \, \frac { b } { 2 } \sqrt { \frac { \pi } { \alpha } } + e ^ { - \alpha } ,
$$

which holds for every $\kappa\in(0,1).$ Since $b\gera,∥w∥^{2}=1/(4a)+1/(4b)\le(1+1/r)/(4a),$ so $\alpha\ge$ ∆$^{2}a/(2\sigma^{2}(1+$ $1/r))\geℓ$ and e-α ≤ κ. Moreover ¯ s a ≤ 2κℓ(1 + 1/r) + ¯ s and ¯ sb ≤ r¯ s a + ¯ s, so

$$
\mathbb { P } ( \widehat { E } _ { t } \neq E _ { t } ) \leq 2 \kappa \ell \left [ 1 + \frac { 1 } { r } + ( r + 1 ) \frac { \sqrt { \pi } } { 2 \sqrt { \ell } } \right ] + \kappa + \bar { s } \left ( 1 + ( r + 1 ) \frac { \sqrt { \pi } } { 2 \sqrt { \ell } } \right ) .
$$

With $r=(4ℓ/\pi)^{1/4},1/r+r$$√$$\pi/(2$$√$$ℓ)=2(\pi/(4ℓ))^{1/4},$ and since ¯ $s=\kappa$∆$^{2}/\sigma^{2}$ with ∆$/\sigma$ fixed, the remaining terms are O(κℓ · ℓ-1/2 ). For Gaussian residuals the filter is optimal, so its error (15) bounds that of any decoder from below. □

Proof of Proposition 3.6. For the symmetric chain the switch indicators are independent Bernoulli(1 - p) variables, so at least two switches occur in the window with probability at most (m-1 2 )(1 - p)2 ≤ (1 - p)2 (m - 1)2 /2. If no switch occurs, Theorem A.2 with $W_{t}=1$ bounds the error by e-m∆2 /(8σ2 ) . With exactly one switch, at distance d ∈ {0, . . . , h - 1} from the centre on either side, the current regime occupies $h+1+d$ positions, so 2Wt - 1 = (2d + 1)/m, and Theorem A.2 bounds the conditional error by exp(-(2d + 1)2∆$^{2}/(8\sigma^{2}m)).$ Each of the $2h$ positions has probability at most 1 - p, and as in the proof of Corollary A.3,

$$
\sum _ { d = 0 } ^ { h - 1 } \exp \left ( - \frac { ( 2 d + 1 ) ^ { 2 } \Delta ^ { 2 } } { 8 \sigma ^ { 2 } m } \right ) \leq 1 + \frac { 1 } { 2 } \int _ { 0 } ^ { \infty } e ^ { - x ^ { 2 } \Delta ^ { 2 } / ( 8 \sigma ^ { 2 } m ) } \, d x = 1 + \frac { \sigma } { \Delta } \sqrt { \frac { \pi m } { 2 } } .
$$

This gives the middle term, and inserting the smallest odd $m$ at least $(8\sigma^{2}/$∆2 ) log(1/κ) gives the asymptotic form. □

## A.2. Proofs for Section 4.

Proof of Proposition 4.2. Limits. With $k$ recent observations from regime $i,$ the window average has mean $\nu(k/m),$ where ν($u$) := $µ_{j}$ + $u$($µ_{i}$ - $µ_{j}$), and variance at most $v/m,$ where $v$ is the larger of the two variances. As $u$ increases from 0 to $1,\nu(u)$ moves from $µ_{j}$ to $µ_{i},$ and it lies in $R_{i}$ exactly when $u>c_{ji},$ and in $R_{j}$ exactly when $u$ < hji/|$µ_{i}$ - $µ_{j}$|. Fix $\eta>0$ and let $ϱ:=$ min{η|$µ_{i}$ - $µ_{j}$|, ∆$/2}.$ If |$k$/m - cji| ≥ η, the distance from $\nu(k/m)$ to the boundary of $R_{i}$ is at least $ϱ,$ because the far end point of $R_{i}$ lies beyond $µ_{i}$ at distance at least ∆$/2.$ Chebyshev's inequality then gives

$$
\left | e _ { j i } ( k ) - 1 \{ k / m < c _ { j i } \} \right | \leq \frac { v } { m \varrho ^ { 2 } } .
$$

At most $2\etam+1$ values of $k$ satisfy |$k$/m - cji| < $\eta$, and the indicators average to $c_{ji}+O(1/m),$ so lim supm |cji(m) - cji| ≤ 2η. Since $\eta$ is arbitrary, cji(m) → cji. The same argument, applied to the event that the average lies outside $R_{i}∪R_{j},$ gives the limit of $\chi_{ij}(m).$ Finally, hij is half the distance from $µ_{i}$ to its neighbour on the side of $µ_{j},$ so hij ≤ |$µ_{i}$ - µj|/2, with equality if and only if that neighbour is $µ_{j}.$

Gaussian expansion. For Gaussian residuals, eji(k) = g(k) for the smooth function

$$
g ( x ) \colon = \sum _ { \theta } \Phi \left ( \pm \frac { ( \theta - \nu ( x / m ) ) \sqrt { m } } { \sigma } \right ) , \quad 0 \leq x \leq m ,
$$

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

25

where the sum runs over the at most two end points $\theta$ of $R_{i},$ with the sign that makes each term the probability of falling beyond $\theta.$ The n-th derivative of $g$ is (|µi - µj|/(σ$√$$m))^{n}$ times a derivative of $\phi,$ so

$$
\int _ { 0 } ^ { m } | g ^ { ( n ) } ( x ) | \, d x = O \left ( m ^ { - ( n - 1 ) / 2 } \right ) .
$$

At $x=0$ and $x=m$ the mean $\nu$ is $µ_{j}$ or $µ_{i},$ at distance at least ∆$/2$ from both end points, so every derivative of $g$ at these points, as well as 1 - $g$(0) and $g(m),$ is exponentially small in m. For $n\ge1,$ the Euler-Maclaurin formula of order $n$ has a remainder bounded by a constant multiple of ∫ m 0 |$g$($n$) (x)| dx, so

$$
\sum _ { k = 1 } ^ { m - 1 } g ( k ) = \int _ { 0 } ^ { m } g ( x ) \, d x - \frac { g ( 0 ) + g ( m ) } { 2 } + O ( m ^ { - ( n - 1 ) / 2 } ) = \int _ { 0 } ^ { m } g ( x ) \, d x - \frac { 1 } { 2 } + O ( m ^ { - ( n - 1 ) / 2 } ) .
$$

Since $n$ is arbitrary, the error is O(m-r ) for every $r>0.$ Finally, the term of $g$ for the end point facing $µ_{j}$ integrates to $mc_{ji}$ up to an exponentially small term, by the identity

$$
\int _ { - a } ^ { b } \Phi ( z ) \, d z = b + \left [ \varphi ( b ) - b \bar { \Phi } ( b ) \right ] - \left [ \varphi ( a ) - a \bar { \Phi } ( a ) \right ] , \quad a , b > 0 ,
$$

and the bounds 0 ≤ φ(x) - x¯Φ$(x)\le\phi(x)/x^{2}$ for $x>0,$ while the term for the far end point is exponentially small. □

Proof of Corollary 4.3. (i) By Theorem 4.1, the error of $m_{AK}$ is at most $A_{K}(m_{AK})+$ ($m_{AK}$ -1 2 )(1 - pmin)¯ s, and AK($m_{AK}$ ) ≤ AK(m⋆ ) ≤ P ⋆ /pm⋆-1 min .

(ii) Since $Q=$ Id $+\varepsilon$Γ, the stationary law $\pi$ and the ratios ¯ sji/¯ $s$ = πjΓ$_{ji}/$ ∑k̸=l πkΓkl do not depend on $\varepsilon,$ while ¯ $s$ and 1 - pmin = $\varepsilon$ maxi |Γ$_{ii}|$ are proportional to $\varepsilon.$ Write $ℓ:=$ log(1/¯ $s$), a := (1 - pmin)/¯ $s$, a constant, and $P(m)$ for the error of the window of length $m.$ Long windows. Let $n_{0}:=⌈1/\varepsilon⌉.$ For $n\gen_{0},$ $(Q^{n})_{ji}=$ ∑k (Qn-n0 )jk(Qn0 )ki ≥ mink(Qn0 )ki, and $Q^{n0}→$ $e^{\Gamma},$ whose entries are positive because Γ is irreducible. The constant $\rho$ of Lemma A.6 depends only on $\pi$ and Γ, so for m - 1 ≥ n0 and small $\varepsilon$

$$
P ( m ) \geq \frac { \rho } { 1 + \rho } \sum _ { i \neq j , \ \Gamma _ { i j } > 0 } \pi _ { j } \left ( Q ^ { m - 1 } \right ) _ { j i } \geq c
$$

for a constant $c>0.$ By the upper bound below, P ⋆ → 0, so for small $\varepsilon$ the optimum lies among the windows of length at most $2/\varepsilon,$ which have length at most C ′/¯ s for a constant $C^{′}.$ We apply Lemma A.5 with s := ¯ s to these windows.

Single-regime errors. As in the proof of Corollary 3.3, Chernoff's bound and Cram´er's theorem give, for every $\delta>0,$

$$
\pi _ { \min } \, c _ { \delta } \, e ^ { - m ( I + \delta ) } \leq \bar { P } ( m ) \leq 2 e ^ { - m I } ,
$$

with a factor two because each decision region has at most two end points.

Costs. Let

$$
r ( m ) \colon = \frac { 1 } { \bar { c } \, \bar { s } } \sum _ { i \neq j } \bar { s } _ { j i } \, c _ { j i } ( m ) , \quad \text {so that} \quad A _ { K } ( m ) = \bar { P } ( m ) + \bar { c } \, \bar { s } \, ( m - 1 ) \, r ( m ) .
$$

Each $c_{ji}(m)$ depends only on $m$ and the emission laws, so $r$ does not depend on $\varepsilon,$ and $r(m)→$ 1 by Proposition 4.2. This is the uniformity over window lengths that the lemma requires.

Upper bound. For $m_{0}:=⌈ℓ/I⌉,$ Theorem 4.1(i) and (ii) give

$$
P ^ { * } \leq A _ { K } ( m _ { 0 } ) + \frac { m _ { 0 } ^ { 2 } } { 2 } \left ( 1 - p _ { \min } \right ) \bar { s } \leq 2 \bar { s } + \frac { \bar { c } \, \bar { s } \, \ell } { I } \, r ( m _ { 0 } ) + \frac { a } { 2 } \, \bar { s } ^ { 2 } m _ { 0 } ^ { 2 } = \frac { \bar { c } \, \bar { s } \, \ell } { I } \, ( 1 + o ( 1 ) ) .
$$

Lower bound. By Theorem 4.1(ii), for every $m,$

$$
P ( m ) \geq p _ { \min } ^ { m - 1 } A _ { K } ( m ) \geq ( 1 - a \bar { s } ) ^ { m } \left [ \bar { P } ( m ) + \bar { c } \, \bar { s } \, ( m - 1 ) \, r ( m ) \right ] ,
$$

which is condition (iii) of the lemma with F := ¯ P , b := ¯ c and $\epsilon_{s}:=0.$ The lemma gives P ⋆ ≥ (¯ c¯ sℓ/I)(1-o(1)) and $m^{⋆}=(ℓ/I)(1+o(1)).$ The function $A_{K}$ satisfies the same condition and $A_{K}(m_{AK})\leA_{K}(m_{0}).$ Since $r\ge$ $1/2$ for large m, $A_{K}$(m) ≥ ¯ c ¯ s(m - 1)/2 there, so $m_{AK}=O(ℓ),$ and the lemma gives $m_{AK}=(ℓ/I)(1+o(1)).$

In the Gaussian case an end point at distance $h$ from $µ_{i}$ has exponent $h^{2}/(2\sigma^{2}),$ and the smallest $h$ is ∆$/2.$ □

26

A. PAMBUKYAN AND H. NERSISYAN

## A.3. Proof for Section 5.

Proof of Proposition 5.1. Given $\mathcal{G}_{s},Y_{s}$ takes values in an interval of length at most two, so Hoeffding's lemma gives E[eληs | $\mathcal{G}_{s}$] ≤ eλ2 /2 . The argument of the proof of Proposition 3.1, with $\mathcal{G}_{s}$ in place of $\mathcal{H}_{s}$ and $\sigma=1,$ gives

$$
\mathbb { P } \left ( \left | \sum _ { s = t - m + 1 } ^ { t } \eta _ { s } \right | \geq \frac { m \Delta } { 2 } \right ) \leq 2 e ^ { - m \Delta ^ { 2 } / 8 } .
$$

On NoSwitcht,m ∩ Hc t,m, every step of the window starts in the interior under regime $E_{t},$ so ¯ Yt,m - µEt = 1m ∑$_{s}\eta_{s},$ and the decoder errs only if $|$ ∑$_{s}\eta_{s}|\gem$∆$/2.$ □

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

27

## Appendix B. Additional Experiments

[figures/fig_007.png]

Figure 7. Experiment I, ∆ = σ = 1, p = 0.999. Error of the uniform window given the age of the current regime. Dashed: ¯Φ((2k - m)/(2√m)).

0.0

0.2

0.4

0.6

0.8

1.0

Age of the current regime / window length, min(¿t;m)=m

0.0

0.2

0.4

0.6

0.8

1.0

Error given the age

$m=8$

$m=16$

$m=32$

¹©$((2k¡m)=(2^{p}m))$

- B.1. The half-window effect. Figure 7 isolates the half-window effect. For $m=32,$ a window in which the current regime is younger than $m/2$ is misclassified with probability $0.87$ on average, and one in which it is older with probability $0.094.$

- B.2. ±1 observations. We compute the exact error over a sweep of 30 pairs $(p,$ ∆) and check it by simulation (120 trajectories of length 30000). The two agree to within $0.002,$ or $2.8$ standard errors, and the simulated optimum coincides with the exact one in 30 configurations. Here windows are short, with $m^{⋆}$ ranging from 1 to 17, and the window of length one is optimal in 4 configurations. Every optimal window is odd. Ties explain this.

Lemma B.1 (Even windows). Under model (a) with ties broken by a fair coin, ¯ P (2k) = ¯ P (2k - 1) for every $k\ge1$.

Proof. In a single-regime window each observation points to the wrong regime independently with probability q := (1 - ∆$/2)/2.$ Let $W$ be the number of wrong observations among the first 2k - 1. Then ¯ P (2k - 1) = P($W$ ≥ k), and

$$
\bar { P } ( 2 k ) = \mathbb { P } ( W \geq k + 1 ) + \mathbb { P } ( W = k ) \left ( q + \frac { 1 - q } { 2 } \right ) + \mathbb { P } ( W = k - 1 ) \, \frac { q } { 2 } , \\ \text {which differs from } \mathbb { P } ( W \geq k ) \, \text { by } \, \int _ { \mathbb { Q } } \mathbb { P } ( W = k - 1 ) - ( 1 - q ) \, \mathbb { P } ( W = k ) \right ] / 2 = 0 .
$$

An even window therefore has the single-regime error of the preceding odd one and a larger chance of containing a switch. At ∆ $=0.80$ a window of length two ties with probability $0.42.$ The minimizer $m_{A}$ of the half-window law is the optimal window in 18 of the 30 configurations, with a median excess error of $0.0$% and a maximum of $13.6$%, while the minimizer of $g_{2}$ costs up to 73%. Table 2 and Figure 8 show four configurations in detail. In them the bounds of Corollary A.4 enclose the exact error in a band that is narrow near the optimum, exponential weights are within $1.010$-$1.041$ times the filter error, and the uniform window within $1.10$-$1.20.$

28

A. PAMBUKYAN AND H. NERSISYAN

[tables/table_002.txt]

$p=0:97,$ ¢$=0:8,m^{⋆}=9$

$p=0:97,$ ¢$=1:2,m^{⋆}=5$

[figures/fig_008.png]

Figure 8. Experiment I, ±1 observations. Error of the uniform window for windows up to three times the optimum.

5

10

15

20

25

0.0

0.1

0.2

0.3

0.4

Error probability

2

4

6

8

10

12

14

0.00

0.05

0.10

0.15

0.20

10

20

30

40

50

Window length $m$

0.0

0.1

0.2

0.3

Error probability

$p=0:99,$ ¢$=0:8,m^{⋆}=17$

5

10

15

20

25

Window length $m$

0.00

0.05

0.10

0.15

0.20

$p=0:99,$ ¢$=1:2,m^{⋆}=9$

bounds for the symmetric chain

$A(m)$

uniform window, exact uniform window, simulated

exponential weights

Bayes filter

## Arina Pambukyan

American University of Armenia, Yerevan, Armenia Email address: arina_pambukyan26@alumni.aua.am

## Hayk Nersisyan

American University of Armenia, Yerevan, Armenia Email address: hnersisyan@aua.am

SLIDING-WINDOW DETECTION OF HIDDEN REGIMES

29
