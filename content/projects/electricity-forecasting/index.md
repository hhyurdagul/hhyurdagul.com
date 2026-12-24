+++
title = "Electricity Forecasting — The Turkish Grid"
description = "Zero-shot TimesFM beat the official Turkish day-ahead plan on ordinary hours (2.39% vs 2.92% MAPE) but lost overall (3.47% vs 3.13%) because of holiday errors."
date = 2026-09-07
updated = 2026-12-08
weight = 6

[extra]
short_title = "Electricity Forecasting"
card_description = "Zero-shot TimesFM against the official day-ahead plan for the Turkish grid."
status = "Deployed"
role = "Senior ML Engineer · R&D Lead"
showcase = false
repo_url = "https://github.com/hhyurdagul/epias-demand-forecast"
stack = ["Python", "Polars", "Streamlit", "TimesFM 2.5", "PyTorch", "Parquet", "uv"]
screenshot = "images/projects/electricity-forecasting-card.png"
screenshot_alt = "Electricity Forecasting cover: 3.47% vs 3.13% MAPE, zero-shot TimesFM against the EPİAŞ day-ahead plan, over a stylised daily load curve."
metrics = [
  { value = "3.47% vs 3.13%", label = "MAPE, TimesFM vs official plan, 1,824 h" },
  { value = "2.39% vs 2.92%", label = "ordinary hours: TimesFM ahead" },
  { value = "12.67% vs 4.89%", label = "holiday hours: plan ahead" },
]
+++

A forecasting app for [Universal Software](https://www.uni-yaz.com)'s energy team:
it forecasts Turkish hourly electricity demand with zero-shot TimesFM and scores
the forecasts against the official day-ahead load plan that TEİAŞ makes and
EPİAŞ publishes (the EPİAŞ plan). I built it end to end; it runs on Universal's
on-premises machines.

{{ fig(name="electricity-replay", caption="Four days of the backtest, 21–24 April 2026, in GWh per hour; percentages are each day's MAPE. Over all 1,824 hours the plan is ahead, 3.13% to 3.47%.", replay=true) }}

## What I did

- Built the EPİAŞ API client (hourly consumption, the plan, profiling
  multipliers for 21 distribution companies) and a Streamlit app with forecast,
  backtest and explorer pages.
- Ran [TimesFM 2.5 (200M)](https://huggingface.co/google/timesfm-2.5-200m-pytorch)
  zero-shot with a 1,024-hour context window; nothing was tuned on the
  evaluation period.
- Backtested 1,824 paired hours at 24 hours (April 1–June 16, 2026) and 1,656
  at 168 hours, cached so repeat analysis skips inference.
- Split errors with a holiday mask: TimesFM led on ordinary hours (2.39% vs
  2.92% MAPE) and lost on holidays (12.67% vs 4.89%).
- Tested the MAE gap over 76 days with Newey–West errors: not significant
  (p = 0.59), so one window does not settle the ranking.

## Results and limits

- The plan was ahead overall (TimesFM 3.47% vs plan 3.13% MAPE) and in
  holiday-free June (2.70% vs 2.41%); TimesFM beat all three naive baselines.
- Timing favours TimesFM: the plan is made the day before, TimesFM starts at
  00:00, so part of its ordinary-hour lead may come from fresher data.
- At 168 hours TimesFM fell well behind (6.04% vs 3.01%), but those plan values
  are day-ahead plans, so it is not a matched test.
- TimesFM sees only demand history, no holiday calendar or weather; calendar
  features are the next experiment, not a measured improvement.

<details class="writeup">
<summary>Full write-up<small>Data, method, baselines, significance test and every number behind the results</small></summary>

## The question and the app

Can a pretrained time-series foundation model, with no task-specific training,
compete with the official hourly load estimation plan for the Turkish grid?
TEİAŞ, the grid operator, makes the plan a day ahead, and EPİAŞ publishes it on
its [Transparency Platform](https://seffaflik.epias.com.tr); this page calls it
the EPİAŞ plan. The app:

- Pulls hourly real-time consumption and the EPİAŞ plan, plus profiling
  multipliers for all 21 distribution companies, through my own EPİAŞ
  Transparency Platform API client, which turns the JSON responses into Parquet
  tables and keeps the app current.
- Runs forward TimesFM forecasts from the latest consumption data on a Forecast
  page, next to the EPİAŞ plan, and scores observed hours against actual
  consumption where the plan is available.
- Backtests 24-hour and 168-hour horizons from rolling forecast origins in a
  retrospective comparison, with results cached.
- Includes a separate explorer for EPİAŞ profiling multipliers across
  distribution companies, profile groups and meter-reading types; it is not
  used in the forecast.

{{ figure(src="/images/projects/electricity-forecasting-running.png", alt="Streamlit backtest page with April 2026 metrics and overlaid actual, TimesFM, and EPİAŞ demand curves", caption="The backtest view for April 2026 at a 24-hour horizon, TimesFM's best month (TimesFM 1.89% vs plan 2.89% MAPE over 720 scored hours), loaded from cached forecasts.") }}

## Data and method

The backtests are retrospective, from April 1 to June 16, 2026 (Istanbul time),
scored against EPİAŞ real-time consumption. May 12 is excluded: the plan is
missing for that day in the EPİAŞ data I pulled. TimesFM's only input is
national demand history; no holiday calendar, weather or profiling multipliers
enter the forecast.

Each 24-hour block starts at 00:00, and TimesFM sees demand history up to the
hour before. New blocks start daily (24 h) or weekly (168 h) without overlap,
and each metric pools every lead in the block. This is a retrospective
comparison, not a matched operational trial. Nothing was tuned on the
evaluation period: TimesFM runs zero-shot, and the evaluation window and
context length were set before scoring. The holiday split diagnoses that run;
it is not a tuned rule.

Timing favours TimesFM at 24 hours. The plan for a day is made the day before,
while each TimesFM block starts at 00:00 with demand up to 23:00 the previous
day, so TimesFM forecasts 1–24 hours ahead and the plan further. Part of the
ordinary-hour lead may come from that fresher data.

## 24-hour results

Holidays are 192 of the 1,824 hours, enough to turn TimesFM's ordinary-hour
lead into an overall deficit:

| 24-hour MAPE | Hours | TimesFM 2.5 | EPİAŞ plan |
| :--- | ---: | ---: | ---: |
| Ordinary hours | 1,632 | **2.39%** | 2.92% |
| Holiday hours | 192 | 12.67% | **4.89%** |
| **All** | 1,824 | 3.47% | **3.13%** |

Holidays follow the repo's mask:
National Sovereignty and Children's Day (Apr 23), Labour and Solidarity Day
(May 1), Commemoration of Atatürk, Youth and Sports Day (May 19), and the Eid
al-Adha break as full days, May 25–29. That break includes the May 25
government leave day and leaves out May 30, the last day of Eid. With the
statutory holidays instead (May 26 from 13:00 and May 27–30; 179 hours),
ordinary hours are TimesFM 2.57% vs plan 3.05% and holidays 11.79% vs 3.91%.

Against all three naive history-only baselines on the same 1,824 hours, TimesFM
is more accurate by MAPE; against the plan it is not:

| 24-hour horizon, 1,824 hours | MAPE |
| :--- | ---: |
| Persistence (last observed hour) | 11.00% |
| Same hour last week | 7.72% |
| Same hour yesterday | 5.72% |
| TimesFM 2.5 (zero-shot) | 3.47% |
| EPİAŞ plan (day-ahead) | **3.13%** |

Overall MAE is TimesFM 1,244 vs plan 1,144 MWh, and the plan's edge widens in
the five hours starting 17:00 to 21:00 (380 hours; TimesFM 1,442 vs plan
1,085 MWh).

### Is the 24-hour gap significant?

A paired test on the 76 daily MAE differences, with Newey–West standard errors
(6 lags) for day-to-day autocorrelation, puts TimesFM 100 MWh behind the plan
(95% CI −267 to +467 MWh, p = 0.59). At 24 hours this test cannot separate
their mean absolute errors; it does not test the MAPE gap or show the forecasts
are equal.

{{ figure(src="assets/backtest-daily-mae.png", alt="Daily mean absolute error of TimesFM and the EPİAŞ plan from April to mid-June 2026, with Eid al-Adha shaded", caption="Daily MAE across the 24-hour backtest. TimesFM's worst days are around Eid al-Adha, with large errors also on Apr 23, May 1, May 4, May 19, and June 1.") }}

### By month

The ordinary-hour lead is not consistent: June has no holidays, and the plan
still leads there. TimesFM sees only demand history, so it cannot anticipate a
national holiday.

{{ fig(name="electricity-months", caption="All hours per month at 24 hours, holidays as in the repo's mask. April is TimesFM's best month.") }}

## 168-hour results

At 168 hours the plan is a reference, not a matched competitor: its figures are
successive day-ahead plans, most of which would not exist yet at a week-ahead
origin. From May, TimesFM falls well behind:

| 168-hour MAPE | Hours | TimesFM 2.5 | EPİAŞ plan |
| :--- | ---: | ---: | ---: |
| Apr 1–28 | 672 | **2.59%** | 2.96% |
| May 1–28, less May 12 | 648 | 8.40% | **3.40%** |
| Jun 1–14 | 336 | 8.37% | **2.38%** |
| **All** | 1,656 | 6.04% | **3.01%** |

After Eid the low days sit in TimesFM's context window; the June 1 block
underforecasts throughout (12.18% MAPE, mean bias −4,815 MWh), consistent with
that explanation, though the mechanism is untested. The errors around Eid fit
missing calendar information; calendar features are the next experiment, not a
result.

## The distributor explorer

{{ figure(src="assets/dashboard-distributor.png", alt="Distributor dashboard comparing hourly profiling multipliers for two distribution companies across profile groups and meter-reading types", caption="The distributor dashboard for June 2026: hourly profiling multipliers for two distribution companies, summed per company, with averages by profile group and meter-reading type.") }}

## What I took from it

- **A winning slice isn't a forecasting policy.** TimesFM led on ordinary
  hours, but not in June and not overall; the full window is the result.
- **A zero-shot model is a cheap baseline, not a replacement.** It beat all
  three naive baselines without training, but not a plan that handles holidays.
- **Test the gap before ranking.** The plan leads on both MAE and MAPE, but
  over 76 days the MAE gap is not significant (p = 0.59); one window does not
  settle the ranking.

</details>
