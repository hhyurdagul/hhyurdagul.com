+++
title = "FloodGuard — River and Flood Forecasting"
description = "River-discharge forecasts from my team run in three Turkish flood warning systems; in backtests a newer GRU beat persistence on high-flow hours at three of four GRU stations."
date = 2026-09-07
updated = 2026-12-08
weight = 2

[extra]
group = "Products"
hue = 245
replay = "floodguard-replay"
replay_caption = "Real backtests of the production model: hourly flow, forecast at 00:00 with observed rainfall. Two selected events, each the best of two or three variants."
short_title = "FloodGuard"
card_description = "River-discharge forecasts running in a national and two city flood warning systems."
status = "Deployed · Active R&D"
role = "Senior ML Engineer · R&D Lead"
repo_url = "https://github.com/hhyurdagul/Teus"
product_url = "https://www.via-su.com/tr/floodguard/"
stack = ["Python", "PyTorch", "NeuralForecast", "StatsForecast", "scikit-learn", "Polars", "FastAPI"]
metrics = [
  { value = "3 systems", label = "flood warning systems running the AI forecasts" },
  { value = "16 of 20", label = "flood events where seq2seq beat four neural baselines" },
  { value = "27.6% vs 44.3%", label = "best station's high-flow MAPE vs persistence" },
]
screenshot = "images/projects/floodguard-card.png"
screenshot_alt = "FloodGuard cover: three flood warning systems, with a flood wave crossing a high-flow line beside a river gauge."
+++

[FloodGuard](https://www.via-su.com/tr/floodguard/) is Via-Su's flood
forecasting and early-warning platform. Its AI forecasts of hourly river
discharge run in three warning systems: Türkiye's national TATUS, İSKİ's İTEUS
in Istanbul, and Kocaeli İSU. I lead the AI side end to end, with a team of
five.

## What I did

- Shipped an attention seq2seq model that reads 168 hours of discharge and
  rainfall and forecasts the next 24 or 72 hours, served through FastAPI.
- Scored models with thresholded MAPE, only on hours above each station's P99
  discharge, because full-series scores reward a model that misses every flood.
- Compared the seq2seq with four neural baselines on 20 flood-event scores at
  five stations; it won 16.
- Built a global GRU for an eight-station, 1–12-hour campaign; it beat
  persistence at three of four scored GRU stations (best: 27.6% vs 44.3%).
- Made every completed run write predictions, metrics, plots, model and
  manifest to a report, so weak baselines stay visible.

## Results and limits

- The 20 seq2seq event scores ranged from 8% to 87% thresholded MAPE, with a
  median of 26%.
- No newer candidate passes the promotion gate (under 10% on at least 24
  high-flow hours), so the seq2seq stays in production.
- Feeding a model the rainfall that actually fell helped every eligible station
  but none went under 10%; the next gain needs forecast archives and upstream
  gauges.
- Main caveat: backtests used observed, not forecast, rainfall, and the
  production seq2seq has no pooled high-flow score or persistence comparison.

<details class="writeup">
<summary>Full write-up<small>Context, data, both evaluation campaigns, every station score and caveat</small></summary>

## Context

FloodGuard belongs to Via-Su, a sister company of
[Universal Software](https://www.uni-yaz.com). Its AI side forecasts hourly river
discharge and evaluates models specifically on the rare high-flow events that
average scores hide. The AI forecasts run in three warning systems:

- **TATUS**, the flood forecasting and early-warning system of Türkiye's
  Ministry of Agriculture and Forestry
- **İTEUS**, İSKİ's Istanbul flood early-warning system
- **Kocaeli İSU**, Kocaeli's water and sewerage administration

The R&D is TÜBİTAK 1832 project 3248302 (Green Transformation in Industry,
2024-2 call) and started in mid-2025. The code began as Teus, which is still
the repository's name.

I lead the AI side end to end: the forecasting design, data, models,
evaluation, and serving. I lead five people: one ML engineer, two software
engineers and two Via-Su hydrology engineers.

## The problem

{{ figure(src="assets/d22a114-overview.png", alt="Five years of hourly discharge and rainfall at station D22A114, with a handful of flood events marked in red", caption="Five years at D22A114: discharge (dark blue), rainfall (light blue, inverted), and flood events (red). The events that matter are a tiny share of the record.") }}

Floods are rare and fast, which creates three traps:

- A model that repeats normal conditions scores well on the full series and
  still misses every flood.
- Flashy basins go from baseflow to peak within hours, so discharge history
  alone gives little warning; rainfall has to be an input.
- Ordinary MAPE explodes near zero flow. FloodGuard reports **thresholded MAPE**,
  scored only on hours above a station's 99th-percentile (P99) discharge.

## What it does

- Compares classical and neural models, from Ridge, MLP and LSTM baselines to a
  seq2seq LSTM with attention and GRUs, on discharge and basin-weighted rainfall.
- Scores peak-event windows with expanding-window backtests, separately from
  ordinary flow.
- Writes every completed, persisted run's predictions, metrics, plots, fitted
  model, and manifest to an inspectable report, so weak baselines stay as
  visible as strong models.
- Serves checkpoints that pass loading and input-contract checks through a
  FastAPI forecast service.

{{ figure(src="/images/projects/floodguard-running.png", alt="Run report for a Ridge baseline: run settings, a per-event metrics table, and RMSE and thresholded-MAPE charts", caption="A run report for a Ridge baseline: 168 hours of history, a 72-hour horizon, three event backtests.") }}

The results come from two separate experiments, not one benchmark matrix:

- **Older event runs**, the model generation in production: at origin t the
  attention seq2seq reads the previous 168 hours and predicts every hour from
  t + 1 to t + 24, or to t + 72, on selected flood events at five stations.
- **Newer campaign**: 1–12-hour leads at eight stations, against persistence
  and seasonal-naive baselines, scored on hours above each station's P99
  discharge.

In both, rainfall over the forecast window was the observed record from
meteorological stations, not a weather forecast.

## Older event runs: the production model

Selected events show both sides of the model (figure at the top of the page).
At D22A114 it matched the size and hour of a sharp peak, though the rise came
about an hour late. At D08A084, a small and flashy basin, it rose and peaked
about an hour late and underestimated the peak fourfold.

The figure traces hourly discharge on each event day from the published
figures in the Teus repository's `results/experiments.pdf`: one forecast per
event, issued at the start of the day for the next 24 hours with that day's
observed rainfall as input. The published thresholded MAPEs are 8.8% at
D22A114 and 47% at D08A084 (R² over the day: 0.90 and 0.27); re-scoring the
traced lines gives 8.6% and 47.5%. For D22A114 that takes a threshold of about
25 m³/s: any level from 21.2 to 34.5 m³/s selects the same nine
hours. D08A084's 1.12 m³/s is inferred, because re-scoring at it reproduces
the published score. These are selected events, not a campaign-wide score.

Across both horizons (24 and 72 hours) and two events per station,
thresholded MAPE over each event window ranged from 8% at D13A074 and 9% at
D22A114 to 87%, also at D13A074 (72 hours), with a median of 26% across the 20
event scores. On the same events the seq2seq beat four neural baselines (MIMO
and autoregressive LSTM and MLP) on 16 of the 20; the MIMO baselines mostly
scored 89–99%, close to predicting no flood.

The caveats: none of these runs included persistence. Each seq2seq score is the
best of two or three model variants on that same event, so the scores are
optimistic. The events were picked partly by an automatic P99 peak rule and
partly by the hydrologists, so they are not exhaustive, and there is no pooled
score for the checkpoints running in production; deciding what replaces them
is what the newer campaign is for.

## Newer campaign: every station against persistence

The newer campaign selects a model per station and scores it on the later test
period, pooling high-flow MAPE over leads of 1–12 hours:

{{ fig(name="floodguard-stations", caption="Final test period of the newer campaign. Bold marks the lower score at each station; hour counts are distinct target hours above the station's P99. The full table, with the seasonal-naive baseline, is below.") }}

{% notes(title="All station scores, with seasonal-naive") %}
| Station | Test hours above P99 | Selected model | Selected model MAPE | Persistence | Seasonal-naive |
| :--- | ---: | :--- | ---: | ---: | ---: |
| D13A074 | 117 | GRU | **27.6%** | 44.3% | 73.8% |
| D22A114 | 91 | GRU | **37.1%** | 50.0% | 72.8% |
| D08A084 | 77 | GRU | **68.6%** | 79.3% | 111.5% |
| D08A115 | 13 | GRU | 68.8% | **64.4%** | 90.6% |
| E13A031 | 136 | AutoARIMA | 100.0% | **38.4%** | 96.8% |
| D22A082 | 6 | Persistence | 74.7% | 74.7% | 80.1% |
| D08A071 | 0 | GRU | — | — | — |
| E13A035 | 0 | N-HiTS with future rain | — | — | — |

— = no high-flow test hours to score.
Persistence repeats the last observed value; seasonal-naive repeats the same
hour one day earlier (24-hour season).
{% end %}

No station passes the newer campaign's promotion gate: at least 24 high-flow
hours, high-flow MAPE under 10%, and valid outputs. The GRU beats persistence
at three of the four GRU stations with high-flow test hours; D08A115's
comparison rests on only 13 hours, below the gate's minimum. E13A031, the
station with the most high-flow hours, has no useful model: its validation
period had no high-flow hours, so its model was chosen on a different error
measure, and it produces a flat forecast near zero (plain persistence scores
38.4% there). At D22A082, plain persistence was the best candidate, and two
stations had no high-flow test hours at all.

Two stations did pass on the validation period, scored from every hourly
origin: D08A115 (GRU, 6.75%) and D22A082 (persistence, 6.77%). Neither held on
the test period, which had only 13 and 6 high-flow hours there. Errors also
grow with lead: at D13A074 the GRU scores 6.9% one hour ahead and 39.7% twelve
hours ahead; the gate pools all twelve.

The limit looks like the inputs, not the models. A diagnostic model fed the
rainfall that actually fell, up to each target hour, improved every eligible
station (the four with at least 24 high-flow test hours) but brought none under
10% (best: D22A114 at 29.9%), and nineteen model families level off at similar
scores. The next gain needs archived weather forecasts, upstream gauges and
basin state such as soil moisture.

{% notes(title="How the stations were scored") %}
The GRU is one encoder–decoder trained across all eight stations; it forecasts
relative to persistence and reads observed future rainfall.

Models were selected per station on a chronological validation period; the
table scores the later test period (50/30/20 train/validation/test split with a
24-hour embargo). Selection uses a training-period P99 threshold; evaluation
uses a threshold fitted through the validation period. Each legal hourly origin
contributes forecasts at leads 1–12, so one high-flow target hour can
contribute up to 12 scored pairs; the hour counts are distinct target hours.
That final interval has since been reused for diagnostics, so treat these as
historical scores, not a fresh holdout.

Because the backtests feed in observed future rainfall rather than archived
meteorological forecasts, they evaluate how models map rainfall to runoff when
precipitation is known, not end-to-end warning accuracy; production runs use
numerical weather forecasts as the rainfall input.

A high-flow hour is a statistical P99 exceedance, not an approved civil
flood stage. At D08A084, 12 hours ahead, the model caught 27 of 77 exceedance
hours, missed 50, and raised 8 false-alarm hours.
{% end %}

## What I took from it

- **A good selected hydrograph isn't an accuracy claim.** The D22A114 event
  looks excellent; the station table is what a warning system lives with.
- **Persistence is the baseline to beat.** At short leads, repeating the last
  value is far stronger than repeating yesterday; it beat the GRU at one station
  (on 13 hours), beat the selected AutoARIMA model at another, and was the best
  candidate at a third.
- **Decide what exists at forecast time before scoring.** Observed rainfall
  answers a hydrological question; only issued forecasts answer the warning
  question.
- **Report every station.** The ones without enough high-flow hours, or without
  a useful model, are part of the result.
- **Know when the data is the limit.** When known rainfall and nineteen model
  families stall at the same scores, the next gain is upstream gauges and
  forecast archives, not another architecture.

</details>
