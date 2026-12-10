# KPI Definitions & Abandoned-Call Policy (Step 3)

All KPIs are computed on the server from cleaned `CallRecord` rows within the active date and district filters, implemented in [calls/kpis.py](../calls/kpis.py).

## Notation

For a filtered set of calls:

- $N_{\text{total}}$ = total valid calls (`status` in `{"answered", "abandoned"}`)
- $N_{\text{answered}}$ = count of calls with `status = "answered"`
- $N_{\text{abandoned}}$ = count of calls with `status = "abandoned"`
- $N_{\text{resolved}}$ = count of calls with `status = "answered"` AND `resolved = True`

## Policy on Abandoned Calls

Abandoned calls (`status = "abandoned"`) represent callers who hung up in the queue before reaching an agent (`duration_seconds = 0`, `resolved = False`):

- **Included** in `total_calls`, `answer_rate_pct`, `abandonment_rate_pct`, `avg_wait_seconds` (overall), and `abandoned_avg_wait_seconds`.
- **Excluded** from `avg_handling_time_seconds` (AHT) and `resolution_rate_pct`, because agents never handled those calls and including `0`-second durations would artificially deflate AHT and penalize agent resolution performance.

When any denominator is `0`, the metric returns `0.0`. All rates and averages are rounded to 2 decimal places.

## Formulas

| KPI | Key | Formula |
| --- | --- | --- |
| Total Calls | `total_calls` | $N_{\text{total}} = N_{\text{answered}} + N_{\text{abandoned}}$ |
| Answered Calls | `answered_calls` | $N_{\text{answered}}$ |
| Abandoned Calls | `abandoned_calls` | $N_{\text{abandoned}}$ |
| Resolved Calls | `resolved_calls` | $N_{\text{resolved}}$ |
| Answer Rate (%) | `answer_rate_pct` | $\frac{N_{\text{answered}}}{N_{\text{total}}} \times 100$ |
| Abandonment Rate (%) | `abandonment_rate_pct` | $\frac{N_{\text{abandoned}}}{N_{\text{total}}} \times 100$ |
| Average Wait (Overall, s) | `avg_wait_seconds` | $\frac{1}{N_{\text{total}}} \sum_{i \in \text{all}} \text{wait\_time\_seconds}_i$ |
| Average Wait (Answered, s) | `answered_avg_wait_seconds` | $\frac{1}{N_{\text{answered}}} \sum_{i \in \text{answered}} \text{wait\_time\_seconds}_i$ |
| Average Wait (Abandoned, s) | `abandoned_avg_wait_seconds` | $\frac{1}{N_{\text{abandoned}}} \sum_{i \in \text{abandoned}} \text{wait\_time\_seconds}_i$ |
| Average Handling Time (AHT, s) | `avg_handling_time_seconds` | $\frac{1}{N_{\text{answered}}} \sum_{i \in \text{answered}} \text{duration\_seconds}_i$ |
| Resolution Rate (%) | `resolution_rate_pct` | $\frac{N_{\text{resolved}}}{N_{\text{answered}}} \times 100$ |

## Hand-Calculated Verification Example

Given 5 calls:

1. Answered, `wait=10s`, `duration=120s`, `resolved=True`
2. Answered, `wait=20s`, `duration=180s`, `resolved=True`
3. Answered, `wait=30s`, `duration=300s`, `resolved=False`
4. Answered, `wait=20s`, `duration=200s`, `resolved=True`
5. Abandoned, `wait=120s`, `duration=0s`, `resolved=False`

Expected KPIs:

- `total_calls` = `5`
- `answered_calls` = `4`
- `abandoned_calls` = `1`
- `resolved_calls` = `3`
- `answer_rate_pct` = $(4 / 5) \times 100 = 80.0$
- `abandonment_rate_pct` = $(1 / 5) \times 100 = 20.0$
- `avg_wait_seconds` = $(10 + 20 + 30 + 20 + 120) / 5 = 40.0$
- `answered_avg_wait_seconds` = $(10 + 20 + 30 + 20) / 4 = 20.0$
- `abandoned_avg_wait_seconds` = $120 / 1 = 120.0$
- `avg_handling_time_seconds` = $(120 + 180 + 300 + 200) / 4 = 200.0$
- `resolution_rate_pct` = $(3 / 4) \times 100 = 75.0$
