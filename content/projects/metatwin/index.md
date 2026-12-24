+++
title = "MetaTwin — Street-Level AI for a City Digital Twin"
description = "An AI pipeline that turns street-level 360° imagery and LiDAR into a municipal inventory of road damage, markings and signs, live on a Samsun pilot."
date = 2026-12-08
weight = 3

[extra]
short_title = "MetaTwin"
card_description = "Road damage, markings and shop signs from 360° street imagery and LiDAR."
status = "Pilot · Active R&D"
role = "Senior ML Engineer · R&D Lead"
showcase = false
stack = ["Python", "PyTorch", "YOLO", "Segment Anything (SAM 2.1, SAM 3.1)", "Grounding DINO", "Turkish OCR", "LiDAR point clouds", "360° panoramas", "Geospatial matching"]
metrics = [
  { value = "Samsun", label = "municipal pilot with the AI pipeline live" },
  { value = "3 asset types", label = "road damage, signs and markings, shop signs" },
  { value = "5 people", label = "ReMap partner team I lead" },
]
screenshot = "images/projects/metatwin-card.png"
screenshot_alt = "Illustrative street scene: LiDAR scan rings on the road, a detected crack, a road marking and two shop signs, each outlined by a detection box."
+++

MetaTwin turns street-level 360° imagery and LiDAR scans into a city
inventory: road damage, road signs and markings, and shop and advertising signs
checked against registry records. [Universal Software](https://www.uni-yaz.com)
and ReMap build it for municipalities. I lead the AI side and the five-person
ReMap partner team.

{{ fig(name="metatwin-replay", caption="An illustration with invented signs, not Samsun imagery. Road finds go into the inventory; shop signs are read and checked against municipal records.", replay=true) }}

## What I did

- Led the AI architecture: YOLO detection and segmentation for road assets;
  YOLO, SAM, Turkish OCR and LiDAR for shop and advertising signs.
- Trained and released task-specific vision, segmentation, OCR and LiDAR
  models on the Samsun municipal pilot, where the AI pipeline is live.
- Set up geospatial matching of signs to municipal registry records, so shop
  signs and ads with no record are flagged.
- Tested models trained on open datasets (CeyMo markings, RDD2022 damage) on
  Samsun panoramas; they transferred only partly, so we trained on local data.
- Presented the findings as corresponding author at IEEE ISAS 2026 (oral
  presentation, paper 229).

## Results and limits

- Live: the AI pipeline runs on the Samsun municipal pilot.
- In development: the city digital twin dashboard on top of the Samsun outputs,
  ahead of rollout to more municipalities.
- Open-dataset models did not catch enough in Samsun to stand alone; tiling
  panoramas found more small, distant objects but raised false alarms.

<details class="writeup">
<summary>Full write-up<small>What it extracts, the team, pilot status, the paper and what I took from it</small></summary>

## What MetaTwin does

{{ pipeline(src="pipeline.toml") }}

Municipalities keep track of their streets mostly through field surveys:
people go out to see which roads are cracking, which signs and markings are
missing, which shop signs and billboards were never registered. MetaTwin
starts from a mapping run instead. It takes street-level 360° imagery and
LiDAR scans, and an AI pipeline extracts a structured inventory of the city:

- **Road damage:** cracks, potholes and surface wear.
- **Road signs and markings:** for the inventory and for maintenance.
- **Shop and advertising signs:** detected, segmented and measured, read with
  Turkish OCR, and matched against the municipality's registry records, so
  signs and ads with no record are flagged.

The results go into a structured database and a city digital twin map, where
municipal staff can inspect conditions and compliance across the city.

## My role and team

I lead the AI side: the AI architecture, model training and evaluation, and
the street-asset extraction pipeline. The ReMap partner team I lead has five
people: one ML engineer, one product manager and three software engineers.

## Where it stands

| State              | Capability                                                                                             |
| :----------------- | :----------------------------------------------------------------------------------------------------- |
| **Live**           | Samsun municipal pilot: task-specific vision, segmentation, OCR and LiDAR models, trained and released |
| **In development** | The city digital twin dashboard on top of the Samsun outputs, ahead of rollout to more municipalities   |

## Why it needs local data

The paper on the pilot tested how far public datasets go. Models trained on
open road-marking (CeyMo) and road-damage (RDD2022) datasets did find
markings and damage in Samsun's panoramas, but imaging conditions and object
scale there changed what they caught. Cutting each panorama into tiles found
more of the small, distant objects at the cost of more false alarms. The
conclusion was that the models need training on local data.

## Publication

Muhammed Arslan, **Hasan Hüseyin Yurdagül** (corresponding author), Hatice
Türkdoğan, Adem Seller, Tolga Hardal. *Road Marking and Road Damage Detection
from Panoramic Images: A Case Study of Samsun.* 10th International Symposium
on Innovative Approaches in Smart Technologies (IEEE ISAS 2026), 4–5 December
2026, oral presentation (paper 229). The proceedings are submitted to IEEE
Xplore.

## What I took from it

- **Open datasets are a starting point.** Models trained on other countries'
  roads found real objects in Samsun, but not reliably enough to stand on
  their own.
- **Small, distant objects set the trade-off.** Tiling a panorama raises
  recall and lowers precision, so how it is cut is part of the design, not a
  preprocessing detail.

</details>
