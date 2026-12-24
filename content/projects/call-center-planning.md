+++
title = "Call Center Planning — From Forecasts to Staffing"
description = "Hourly call and handling-time forecasts turned into agent counts with Erlang C for ikas; handling-time error is 29–49% below copying last week."
date = 2026-10-15
updated = 2026-12-08
weight = 7

[extra]
short_title = "Call Center Planning"
card_description = "Call-volume and handling-time forecasts turned into hourly agent counts with Erlang C."
status = "Deployed"
role = "Freelance ML Consultant"
showcase = false
stack = ["Python", "FastAPI", "CatBoost", "TensorFlow", "Polars", "Pydantic", "Tkinter", "Streamlit"]
metrics = [
  { value = "29–49%", label = "lower handling-time MAE than copying last week" },
  { value = "41%", label = "lower August call-volume MAE; April tied" },
  { value = "Since Jan 2026", label = "in production at ikas, APIs and apps" },
]
screenshot = "images/projects/call-center-planning-card.png"
screenshot_alt = "Call Center Planning cover: 29–49% lower handling-time error than copying last week, with a queue of callers flowing to agents."
+++

Call Center Planning forecasts hourly calls and handling time for the
call-center team at [ikas](https://ikas.com/), a Turkish e-commerce platform,
and turns them into the agents each weekday hour needs. As a freelance ML
consultant I built it end to end on ikas's data; it has been in production
since January 2026.

{{ fig(name="call-center-planning-replay", caption="A simulated hour, not ikas's records: 39 calls averaging about 414 s, picked because it lands near the long-run model, 80% answered in time with 7 agents and 91% with 8.", replay=true) }}

## What I did

- Built two CatBoost models, one for calls per hour and one for average
  handling time, trained on three years of call-center history.
- Wrote an Erlang C engine that adds agents until the modeled share answered
  within 15 s reaches the target (default 85%).
- Sized telephone lines separately with Erlang B, so fewer than 1 in 1,000
  calls find every line busy.
- Shipped a FastAPI service that returns each hour's forecast with agents,
  lines and service level, plus Tkinter and Streamlit apps for ikas's team.
- Delivered weekly revenue and three product-line demand forecasts from
  TensorFlow SimpleRNN models in a second FastAPI service.

## Results and limits

- Handling-time MAE was 29–49% below copying last week; call-volume MAE was
  41% lower in August and level in April (−4%).
- The caveat: these are forecast errors on two held-out weeks; service levels
  are modeled, and no observed service level or savings is claimed.
- Agent counts are net simultaneous capacity, not a roster: no shrinkage or
  breaks, and forecasts enter staffing with no uncertainty buffer.

<details class="writeup">
<summary>Full write-up<small>Models, the full error table, Erlang C staffing, interfaces and every limit</small></summary>

## Why staffing, not just forecasts

A call-volume forecast does not tell a manager how many agents need to be
available. Handling time matters too, as does the share of callers who should
reach an agent within a target waiting time. ikas had no forecasting model
before and needed hourly agent requirements, not just call forecasts.

The engagement ran from September 2024 to December 2025 and also covered
demand and revenue forecasting. I was the only engineer: forecasting models,
Erlang C planning engine, APIs, and the Tkinter and Streamlit apps; ikas
supplied the call-center data. Everything it delivered has been in production
since January 2026.

## From two forecasts to one planning table

The call-center service loads a dated pair of CatBoost models: one predicts
calls arriving per hour, the other the average handling time (AHT) of answered
calls. The schedule covers weekdays, 09:00 through 17:00.

The call-count model uses calendar features only: hour, weekday, day, month,
season, and year. The AHT model adds one-week seasonal lags, with its own
predictions fed back recursively for hours not yet observed; its bundle stores
the last observed values for those lags. The two forecasts are joined on
timestamp; only matching hours go into the staffing calculation.

For each hour, the service returns the forecast call count and handling time
alongside the required agents, telephone lines, modeled service level,
utilization, and average speed of answer, so the forecast and its operational
meaning stay in the same row.

## Forecast evaluation

Each test week (Monday–Friday, 09:00–17:00 inclusive, 45 hours) is forecast in
one run from Monday 09:00 by the model set dated that Monday. That set was
trained on three years of call-center history, from 2022 to the previous
Friday (April 11 and August 15, 2025). No test-week actuals are fed back, and
neither week was used for model selection or tuning. With no earlier model at
ikas, the baseline copies the same hour last week.

| Test week | Target | CatBoost MAE | Last-week baseline MAE | MAE change | MAPE: CatBoost / baseline |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Apr 14–18, 2025 | Calls / hour | 5.84 | 6.11 | −4.4% | 18.4% / 19.1% |
| Apr 14–18, 2025 | Handling time (AHT) | **50.2 s** | 98.6 s | **−49.1%** | 12.2% / 24.9% |
| Aug 18–22, 2025 | Calls / hour | **5.40** | 9.18 | **−41.2%** | 18.8% / 33.8% |
| Aug 18–22, 2025 | Handling time (AHT) | **53.7 s** | 76.2 s | **−29.5%** | 12.6% / 18.9% |

MAE and MAPE average absolute and absolute percentage errors over the same 45
hours per week; neither target has zeros in either test week. CatBoost wins
widely on handling time and August volume and ties on April volume. On daily
totals, call-count MAPE is 2–3%; on daily average handling time, AHT MAPE is
9%. These are two short weeks scored from the saved model bundles, not a
continuous production backtest.

## Staffing against a service-level target

The starting workload is **calls per hour × handling time / 3,600**, measured
in erlangs. That is the average number of calls in progress. With exactly that
many agents, the modeled queue grows without limit; Erlang C needs more agents
than erlangs.

Erlang C estimates the probability that an arriving caller finds every agent
busy and has to wait. The staffing solver increases the agent count until its
modeled fraction of calls answered within the requested time meets the
service-level target, with utilization below full capacity.

The API defaults to **85% answered within 15 seconds**; both values are
configurable. These are calculation settings, not a measured service-level
result. A separate threshold (default 30 s) yields the modeled share of callers
waiting longer than that, which the API labels abandonment; it does not set the
staffing target or impose a hard maximum on waiting.

The replay at the top of the page plays out one busy hour: 39 calls at
414 s handling time (4.49 erlangs), typical of 12:00–16:00 in the April test
week. The engine staffs 8 agents, with 91% answered within 15 s. A forecast 6
calls short, about one hourly MAE, staffs 7, and the real calls then get 80%
answered within 15 s against the 85% target. Simulating 4,000 random hours with
the same load gives 80.3% and 90.8%, in line with Erlang C. The replay shows a
single simulated hour, chosen to land near those averages (79% and 90%); it is
an illustration, not an observed incident.

Telephone lines carry calls in talk and in queue; Erlang B sizes them so fewer
than 1 in 1,000 calls find every line busy. The library also includes extended
Erlang B for immediate retries. The agent-sizing path uses Erlang C, rather
than treating blocked calls and queued calls as the same problem.

## Interfaces

A FastAPI service exposes both paths: `POST /erlang` sizes staffing for call
volumes and handling times a planner supplies, and `POST /calculate` returns a
dated model's forecasts with staffing attached. Both take the service-level
target and waiting thresholds as parameters, so scenarios can be compared
without duplicating the queueing math in a user interface.

A Tkinter desktop app lets ikas's call-center team train and run the models
without writing code, and a Streamlit dashboard presents the deployed models
and their forecasts.

A second FastAPI service serves weekly revenue forecasts and product-demand
forecasts for three product lines, from TensorFlow SimpleRNN models run
recursively.

## Limits

The output is net simultaneous capacity, not a shift roster, and point
forecasts pass into staffing with no uncertainty buffer.

- No shrinkage or occupancy cap, and no scheduling of breaks, leave, or
  skill-based routing.
- Erlang C assumes a stable queue with independent arrivals and a simplified
  handling-time distribution. The output labeled abandonment is Erlang C's
  probability of waiting longer than the threshold, not an Erlang A patience
  model or observed caller behavior.
- The schedule is not 24/7, and longer recursive AHT forecasts inherit
  uncertainty from earlier predictions. Forecasts that start after a bundle's
  last saved hour reuse that lag history without re-forecasting the skipped
  hours.
- Client records, model artifacts, and operational data are not published.

## What I took from it

- **Forecast error and queue performance are different problems.** Calls peak
  from 12:00 to 16:00, and there a forecast one MAE short drops the modeled
  service level from 91% to 80% within 15 s, below the 85% target.
- **Keep the claims separate.** Forecast error, modeled staffing, and observed
  service levels each need their own evidence; the first does not prove the
  other two.
- **Copying last week is the bar.** It was close to CatBoost on April call
  volume, so a model has to earn its place target by target.

</details>
