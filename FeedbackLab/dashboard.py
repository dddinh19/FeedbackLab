"""Build a self-contained report with one expandable table per exploration rate."""
from html import escape


def dashboard(metrics):
    config = metrics['config']
    settings = []
    for i, rate in enumerate(config['exploration']):
        diagnostic = metrics['diagnostics_by_exploration'][str(rate)]
        rows = []
        for row in metrics['summary']:
            if row['exploration'] != rate:
                continue
            rows.append(
                f"<tr><th scope='row'>{escape(row['method'])}</th>"
                f"<td>{row['mean_estimate']:.4f}</td><td>{row['bias']:+.4f}</td>"
                f"<td>{row['rmse']:.4f}</td><td>{row['coverage95']:.1%}</td></tr>"
            )
        settings.append(f"""
        <details {'open' if i == 0 else ''}>
          <summary>{rate:.0%} exploration</summary>
          <p>Mean effective sample size <b>{diagnostic['mean_ess']:,.0f}</b> of {config['n']:,}.
             Mean maximum weight <b>{diagnostic['mean_max_weight']:.1f}</b>.</p>
          <div><table>
            <thead><tr><th>Estimator</th><th>Mean estimate</th><th>Bias</th>
            <th>RMSE</th><th>95% coverage</th></tr></thead>
            <tbody>{''.join(rows)}</tbody>
          </table></div>
        </details>""")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FeedbackLab · Off-policy evaluation</title>
<style>
body{{margin:32px auto;padding:0 16px;max-width:860px;font:16px/1.5 system-ui;color:#18334a;background:#f4f7fb}}
h1{{line-height:1.15}} b,summary,header{{color:#00655e}} summary,header{{font-weight:700}}
details{{background:white;border:1px solid #d5deea;border-radius:12px;padding:16px;margin:16px 0}}
summary{{cursor:pointer;font-size:1.1em}} div{{overflow:auto}}
table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}}
th,td{{text-align:right;padding:7px;border-bottom:1px solid #dde4eb;white-space:nowrap}}
th:first-child{{text-align:left}} thead{{background:#e5f3f0}} tbody tr:hover{{background:#f3f6fb}}
</style></head>
<body><header>FeedbackLab · Controlled simulation</header><main>
<h1>How does exploration affect policy estimates?</h1>
<p>The true policy value is <b>{metrics['known_target_value']:.6f}</b>.
Each setting uses {config['repeats']} independent runs of {config['n']:,} interactions.
Expand the tables to compare errors across logging policies.</p>
{''.join(settings)}
<p>Coverage is the fraction of 95% intervals containing the true value. Weak overlap
can make those intervals unreliable. Clipping large weights can introduce bias.</p>
<p><b>Zero exploration</b> · {escape(metrics['unsupported_case'])}.</p>
</main></body></html>"""
