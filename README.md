# FeedbackLab · Off-policy evaluation

Should a learned recommendation policy advance to an online test? FeedbackLab evaluates alternatives from historical feedback and uses a controlled simulation to show how unreliable those estimates can become when the logging policy rarely explores.

## Finding from real feedback

**Keep the uniform reference for this experiment.** None of the learned policies cleared the validation criteria. On the test set, the strongest validation challenger's estimated change in click-through rate (CTR) had a 95% interval spanning zero in each logging arm.

| Test logs, first slot only | Impressions | Doubly robust change vs. uniform, percentage points | Approximate 95% interval |
|---|---:|---:|---:|
| Random | 41,536 | +0.0606 | −0.4066 to +0.6119 |
| Thompson sampling | 371,500 | +0.3360 | −0.0368 to +0.7857 |

The uniform policy's effective sample size on the Thompson-sampling logs was just 646. Rarely observed actions can receive enormous weights, making the estimates sensitive to a few clicks. Read the [Open Bandit Dataset study](FeedbackLab/REAL_OBD.md) for the chronological split, selection rule, estimator comparisons and limitations. No online lift was measured.

## Run the simulation

Use Python 3.11. Skip the first two commands if you are already in the repository root. The simulation and tests require only NumPy.

```sh
git clone https://github.com/dddinh19/FeedbackLab.git
cd FeedbackLab
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./run.sh test
./run.sh demo --quick
```

Open `FeedbackLab/outputs/demo/index.html` in a browser. Expand the three exploration settings to compare bias, root mean squared error, interval coverage and effective sample size. The report runs offline. The quick run uses 3,000 interactions and 20 repetitions per setting.

For the full simulated run, an approximate sample size per arm and a replay of the example log, use the following commands. The demo replaces files in the same output directory on each run.

```sh
./run.sh demo --n 5000 --repeats 50 --seed 42
./run.sh power --baseline 0.10 --mde 0.01
./run.sh estimate \
  --logs FeedbackLab/outputs/demo/example_logs.csv \
  --environment FeedbackLab/outputs/demo/environment.json \
  --output FeedbackLab/outputs/recomputed_estimates.json
```

On Windows, use `.venv\Scripts\python.exe -m FeedbackLab.main` with `demo`, `power` or `estimate`. Supply `--n 3000 --repeats 20` for the quick run. Use `.venv\Scripts\python.exe -m unittest discover -s tests -v` for the test suite.

## Reproduce the real-data study

Install optional dependencies with `.venv/bin/python -m pip install -r requirements-obd.txt`. Follow the [download and reproduction steps](FeedbackLab/REAL_OBD.md#reproduce) before running `./run.sh obd`. This study uses historical logs for one position in the [Open Bandit Dataset](https://github.com/st-tech/zr-obp). The raw logs are excluded from this repository.

## Methods

The simulator fixes a reward matrix, a context distribution and a target policy for a given seed. The logging policy favors a popular action and explores with probability 50%, 10% or 2%. The complete reward matrix gives the exact expected value of the target policy. Estimators only receive logged outcomes.

| Estimator | How it uses the log |
|---|---|
| Direct method (DM) | Averages estimated rewards under the target policy. |
| Inverse propensity scoring (IPS) | Weights each observed reward by the target probability divided by its logging probability. |
| Self-normalized IPS (SNIPS) | Divides the sum of weighted rewards by the sum of the weights. |
| Doubly robust (DR) | Adds a weighted residual correction to the direct estimate. |

Each simulated reward model predicts one fold using smoothed context-action means fitted on the other fold. A deliberately misspecified variant ignores context. Clipping weights at 10 tests sensitivity to extreme weights. It can introduce bias. If the target places probability on an action with zero logging support, the simulator rejects the comparison.

IPS and DR use normal approximations based on per-row contributions. SNIPS uses its ratio influence function. Repeated simulations measure how often each 95% interval covers the truth. DM intervals omit model-fitting uncertainty. Low exploration can make these approximations unreliable.

## Input contract for custom logs

The CSV header is `round_id,context_id,action,reward,propensity`. Each round has a unique ID, zero-based context and action indices, a reward in [0, 1] and a positive logging probability. The environment JSON supplies `target_policy` and `behavior_policy` as context-by-action matrices. Each row sums to one. Each logged propensity must match its entry in the behavior policy.

The command assumes independent and identically distributed observations and stationary policies. Adaptive logging, repeated users or full recommendation slates require their own assumptions and uncertainty calculations.

## Generated files

All demo files appear under `FeedbackLab/outputs/demo/` by default.

| Files | Contents |
|---|---|
| `index.html`, `REPORT.md` | Interactive comparison and text report |
| `metrics.json`, `repeated_runs.csv` | Summary statistics and individual estimates |
| `weight_diagnostics.csv` | Effective sample sizes, extreme weights and minimum logged propensities |
| `example_logs.csv`, `environment.json` | Example feedback and policies for replay |
| `manifest.json` | Source and input hashes, configuration and runtime versions |
| `AB_PROPOSAL.md` | Proposed online test with sample size, guardrails and a decision rule |
