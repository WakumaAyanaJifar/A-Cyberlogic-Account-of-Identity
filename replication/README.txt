ONLINE RESOURCE 1  |  Information Systems Frontiers
When Does a Follow Become a Preference? A Cyberlogic Account of Identity,
Social Ties, and Inferred Routines

Jifar Wakuma Ayana (1), Jianguo Ding (2),
Huansheng Ning (1, corresponding author, ninghuansheng@ustb.edu.cn)
(1) School of Computer and Communication Engineering, University of Science
    and Technology Beijing, Beijing 100083, China
(2) Department of Computer Science, Blekinge Institute of Technology,
    Karlskrona 37179, Sweden

Contents and use
----------------
This folder includes executable model calculations, paired simulations,
outcomes by seed, and plotting code. All histories are synthetic. No user
records, external datasets, platform credentials or trained models are needed.
This folder covers Sections 4.2 and 6.1 to 6.5, Tables 3 and 4, and Figures 2 to 4.
It does not test a commercial system or measure human preferences.

Reproduction
------------
Extract the archive. In a fresh Python 3.12 environment, enter the replication
folder and run the following commands (restore the supplied snapshots
first with python ../restore_results.py if checking archived results). The tested version is Python 3.12.16.
The package installation requires network access unless already cached.

    python -m pip install -r requirements.txt
    python experiment.py
    python verify.py
    python figures.py

Work in a copy to preserve the supplied CSV files. The programs overwrite
generated files in place. Leave Python assertions enabled. The first script
runs the model on CPU. The second recomputes the calibration table, checks
the exact pooled distributions by enumeration, verifies paired intervals
and tests the matched policies and probe inequality. It prints PASS on
success. The third draws Figures 2 to 4 in the sibling folder named
figures. Figure 1 is a conceptual illustration. Its independent source
is in the Fig1_source folder at the archive root.

To draw the optional comparison of simulated outcomes in Table 4, run
python table4_comparison.py from this directory. It creates an SVG from
estimates.csv and differences.csv. Inkscape on PATH adds PDF, EPS and PNG
exports. The comparison uses scenario main, window full and the outcomes
other_topic_pct and probe_pct. The weekly digest is hypothetical.

Figures 2 and 3 are schematics. Figure 4 uses the
main scenario in trajectories.csv, averaged in groups of five positions.
The plots use Times New Roman. Keep plot_style.py in the parent folder.
See the main README for the font fallback and figure checks.
Floating-point details and fonts may vary with the software environment.

Static model  |  Table 3
------------------------
classification.csv contains probabilities on the 0 to 1 scale. Each row
sets the unfamiliar-source response probability q (base) at 0.18 or 0.55
and the additional support probability rho (support) at 0, .25, .5, .75
or 1. The friend response probability is q + (1 - q) rho. The pooled rule
needs at least six responses in sixteen trials. The separate rule needs
at least three responses in eight unfamiliar-source trials. At q = .18
these probabilities measure false positives. At q = .55 they measure
sensitivity. AUC counts ties as half. calibration.csv optimizes balanced
accuracy over integer pooled-count cutoffs separately for each known rho.

Dynamic model  |  Table 4
-------------------------
F is the followed friend's post on the focal topic. R is a post on that
same topic from some other source. O is an unrelated post. One feed
position is drawn proportionally to the three weights. The baseline uses
0.42 for F, exp(beta * (A + B - 0.38)) for R and 1 for O. A and B are
decayed contributions from responses to F and R. Each update multiplies
the old contribution by (1 - alpha) and adds alpha for an eligible response.

Each of 100 independent seeds (30170 through 30269) generates 512 histories.
The 40-position warm-up starts from zero and is shared across policies.
All histories enter the 80-position evaluation. Common uniforms match the
choice and response draws across policies and scenarios. The scenarios
are paired sensitivity analyses, not independent samples. Probes are
computed before each update and never alter the feed.

Main parameters are q = .18, rho = .75, beta = 5, alpha = .10, leak = 0.
Each of the following alternatives changes one parameter.
  no_support, low_support, mid_support, full_support    rho = 0, .25, .5, 1
  no_feedback, weak_feedback, strong_feedback           beta = 0, 2, 8
  slow_decay, fast_decay                               alpha = .035, .25
  leak25, leak50, leak100                              leak = .25, .5, 1
  higher_response, genuine_interest                     q = .45, .55
Leak is the fraction of the disputed F contribution allowed through.
A positive leak also relaxes the matched local adjustment. The prospective
policy applies it to new contributions only. The code uses r for rho.
The labels describe constructed parameters and imply no measured motives.

Policy key
----------
continue       Ordinary ranking and feedback.
hide_item      Multiply the R weight by .95, removing one of 20 equal items.
reset          Zero both contributions once, then resume ordinary updates.
future_only    Retain old A and restrict new additions to A.
exclude        Restrict both old and new A at the shared score.
matched        Retain A and reproduce the exclude feed locally at each step.
global         Multiply both F and R weights by .20 in this feed.
exception      Multiply only R by .20, leaving F unchanged.
fixed          Rank using the R weight at zero score, keeping shadow updates.
frozen         Keep the initial feed weights, keeping shadow updates.
no_return      Prevent new increments of B. Old B decays, and A updates.

Reading the outputs
-------------------
replicates.csv contains the mean for each seed, scenario, window and policy.
Windows early, full and late are positions 1 to 10, 1 to 80 and 61 to 80.
They overlap. The four dynamic columns are scaled by 100.
  other_topic_pct   Displayed share of R, the focal topic from other sources.
  friend_pct        Displayed share of F.
  score_x100        Mean stored A + B, multiplied by 100.
  probe_pct         Mean probability of R for a read-only second decision
                    with ordinary weights and no local suppression.
estimates.csv summarizes each outcome over seeds. For Table 4 select main
and full, then order outcomes as other_topic_pct, friend_pct and probe_pct.
differences.csv reports policy minus reference for selected comparators.
For the central contrast filter on main, full, matched, exclude and probe_pct.
The mean is about 15.12 percentage points. The contrast for displayed R
is exactly zero by construction. The two are different estimands.
The low and high columns give 95% Monte Carlo intervals from 100 seed
means or paired seed contrasts using Student's t with 99 degrees of freedom.
They describe numerical precision conditional on the model.
trajectories.csv gives per-position means over seeds and histories for
main, higher_response and slow_decay. Step 1 is the first post-request draw.

OpenAI's ChatGPT with Codex assisted with the analytical construction, code,
verification, figures and drafting, as disclosed in the accompanying paper.
