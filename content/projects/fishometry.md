+++
title = "Fishometry — Fish Length From a Photo"
description = "Fish length from one angler photo plus its recorded species, without depth sensors or camera calibration: 5.53 cm mean error on 348 held-out photos, 36.9% below the species mean."
date = 2026-01-13
updated = 2026-12-08
weight = 5

[extra]
short_title = "Fishometry"
card_description = "Fish length from one angler photo and its species, with no calibration."
status = "Completed · Thesis defended"
role = "Researcher (MSc thesis)"
showcase = false
repo_url = "https://github.com/hhyurdagul/fishometry"
stack = ["Python", "PyTorch", "YOLO11", "Segment Anything", "Depth Anything V2", "DINOv2", "Nemotron 3 Nano Omni", "XGBoost", "scikit-learn", "Polars", "Streamlit"]
metrics = [
  { value = "5.53 cm", label = "mean error on 348 held-out angler photos" },
  { value = "36.9%", label = "below guessing the species' mean length" },
  { value = "13 species", label = "one photo plus its species, no calibration" },
]
screenshot = "images/projects/fishometry-card.png"
screenshot_alt = "Fishometry cover: 5.53 cm mean error from one photo, with a fish measured inside a camera viewfinder."
+++

Fishometry is my MSc thesis research: estimating a fish's length from a single
angler photo and the species in the catch record, without depth sensors or
camera calibration. Catch lengths feed fisheries stock assessment and size
limits, but angler photos do not show them. The photos and labels were already
collected; I did all the modeling and evaluation.

{{ fig(name="fishometry-replay", caption="One of the 348 held-out test photos, with each model's real guess; it was picked because the errors are near average. Every model is told the species.", replay=true) }}

## What I did

- Trained YOLO11 detectors for fish, head and tail, and added Depth Anything V2
  relative depth, Segment Anything outlines and Nemotron 3 Nano Omni scene flags.
- Compared seven model families in 17 controlled, 17 zoom-derived and 41
  uncontrolled configurations, from a species-mean baseline to DINOv2 embeddings.
- Fixed a 70/15/15 split before preprocessing, made every choice on validation
  MAE, and scored the test set once.
- Showed that fixed distance acts as a hidden ruler: 0.12 cm MAE on controlled
  photos, 2.01 cm for the same configuration retrained under digital zoom.
- Checked whether the model reads the tape measure: error was 38.8% below the
  species mean with a device visible, 36.2% without one.

## Results and limits

- 5.53 cm MAE (95% CI 5.06–6.05) on 348 held-out uncontrolled photos, 36.9%
  below the species-mean baseline of 8.76 cm.
- Lower error than the species mean for all 13 species, though only marginally
  for Garfish (8.61 vs 8.64 cm on 9 photos).
- About 5.5 cm is too large to judge one fish against a minimum size limit;
  use for whole-catch length composition needs its own test.
- Results cover new photos from this collection, not new anglers or species:
  photos of one catch may cross splits.

<details class="writeup">
<summary>Full write-up<small>Data, pipeline, splits, every result table and where the errors are</small></summary>

## Question and data

Anglers photograph most of the fish they catch, but the photo does not show the
number fisheries scientists and regulators most often need: the fish's length.
Catch length data feed stock assessment, especially in data-poor fisheries, and
minimum size limits are set by length. The thesis asks how well a model can
estimate length from a single photo, without depth sensors, camera calibration,
or reading a reference object.

The data came already collected, with lengths and detector bounding boxes
labeled: my supervisor organized the controlled capture, and anglers
photographed and measured their own catches. I did all the modeling: the
YOLO11 detectors, the depth and segmentation pipeline, the vision-language
scene annotations (run on a university GPU machine), every model family, the
experiments, and the results explorer. Controlled photos use a marked board
and some uncontrolled photos contain measuring devices, but no camera
intrinsics or depth sensors are provided.

## Why it is hard

One uncalibrated photo cannot uniquely recover physical scale: a small fish
close to the camera fills the same pixels as a large one farther away. The
depth model used here returns relative depth, not distance in meters; metric
depth models take their scale from learned expectations about typical scenes,
not from the photo itself. The real question is how much length information
learned features recover within a known distribution of photos, and whether
that survives changes in scale and scene.

## How it works

{{ figure(src="/images/projects/fishometry-cover-v2.png", alt="Fishometry experimental pipeline: three datasets, a protected split, landmark detection, relative depth, segmentation and scene annotation, seven model families, and test-set results", caption="The full experimental pipeline, from three datasets to held-out results. Open the image for the full-resolution version.") }}

- [YOLO11](https://docs.ultralytics.com/models/yolo11) models trained for this
  study detect the fish, head, and tail, plus the eye in controlled photos (the
  uncontrolled detector has no eye class);
  [Depth Anything V2](https://huggingface.co/depth-anything/Depth-Anything-V2-Large)
  (Large) samples relative depth at the head, body, and tail;
  [Segment Anything](https://github.com/facebookresearch/segment-anything)
  (ViT-L) isolates the fish outline.
- Uncontrolled photos add scene annotations from
  [Nemotron 3 Nano Omni](https://huggingface.co/nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-BF16)
  (30B-A3B), a vision-language model, including a yes/no "measuring device
  visible" flag, and the species named in the angler's catch record. A hand
  check of 500 photos found no wrong answers. No step reads device markings.
- Seven model families: a mean baseline (the species mean for uncontrolled
  photos), linear regression, XGBoost, a small tabular neural network, a
  [ResNet-18](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet18.html)
  on the isolated fish plus measurements, and
  [EfficientNet-B3](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.efficientnet_b3.html)
  or multi-view [DINOv2](https://github.com/facebookresearch/dinov2) embeddings
  with ridge regression. Every family except the baseline runs with and without
  depth; the two embedding families run on uncontrolled photos only.

### Splits and selection

Zoomed versions of a photo stay in their source photo's split. Hyperparameters,
pipeline design, and the reported configuration were all chosen on validation
MAE, so the selected configuration's validation MAE is optimistic (4.98 cm on
uncontrolled photos, against 5.53 cm on test); the test MAE carries no
selection bias.

Photos are split within species. With no catch or angler IDs, photos of the
same catch may cross splits. Uncontrolled labels are the anglers' own tape
measurements in whole centimeters; controlled labels are in millimeters. MAE
measures agreement with those labels, not with a calibrated physical
measurement.

Confidence intervals are 95% bootstrap intervals from 2,000 resamples of the
test photos, with all zoom versions of a photo resampled together. They cover
the choice of test photos, not refitting: every result comes from one split
and fixed seeds.

## Results

| Dataset | Photos | Test photos scored | Best test result |
| :--- | :--- | ---: | :--- |
| Controlled | 302, one species, fixed camera distance | 46 | **0.12 cm MAE** (0.76% MAPE; 95% CI 0.09–0.16), linear regression on box coordinates |
| Zoom-derived | 906 = 302 photos × 3 (original, digitally zoomed in, zoomed out) | 135 (46 × 3, 3 lost at detection) | **0.71 cm MAE** (4.1% MAPE; 95% CI 0.55–0.87), boosted trees with relative depth |
| Uncontrolled | 2,391 angling photos, 13 species, 7–127 cm | 348 | **5.53 cm MAE** (14.0% MAPE; 95% CI 5.06–6.05), DINOv2 + ridge |

Each dataset answers a different question. In controlled photos the fixed
geometry is the ruler. Digital zoom (crop and resample, not a moved camera)
breaks it: the same configuration, retrained on zoom-derived photos, reaches
2.01 cm. Relative depth cuts the boosted-tree error on zoom-derived photos by
60% (from 1.79 to 0.71 cm; paired 95% CI for the reduction: 0.82–1.36 cm),
most likely because its values shift with the zoom and tell the model which
version it sees; it does not measure distance.

On the 348 uncontrolled test photos, the more of the photo a model uses, the
lower its error:

| Model | MAE | Within-species R² |
| :--- | ---: | ---: |
| Species mean (no image) | 8.76 cm | −0.06 |
| Box coordinates, XGBoost | 8.23 cm | not reported |
| Detected measurements, XGBoost | 7.60 cm | 0.15 |
| EfficientNet-B3 embeddings, ridge | 6.94 cm | 0.29 |
| DINOv2 multi-view, shape and context, ridge | **5.53 cm** | **0.56** |

In uncontrolled photos, the whole photograph helps most: validation-selected
DINOv2 features improve on the species-mean baseline by 3.23 cm (paired 95% CI
2.62–3.86), against 7.60 cm for the validation-selected model on detected
measurements alone. All models receive the species from the catch record. Nine
test images that failed landmark detection are excluded; scoring them at twice
the average error would give 5.67 cm.

About a third of uncontrolled photos show a measuring device. No step reads
its markings, but the whole-photo embeddings do see it, so the test is whether
the gain is larger when one is visible. It is almost the same:

{{ fig(name="fishometry-devices", caption="Test photos grouped by the vision-language annotation's measuring-device flag. MAPE is 14.1% without a device, 13.8% with one and 12.2% with a ruler.") }}

Photos with a device show smaller fish (mean 35.5 against 57.0 cm), so their
baseline is lower too. The 36 photos with a ruler show a larger reduction
(45.7%), within chance for a group that small, though a small effect cannot be
ruled out. This is an observational comparison, not a masking experiment.

### Where the errors are

- **By species:** the largest gains are for species with a wide length range,
  such as Pike (14.48 to 8.10 cm). Garfish improves only marginally (8.61 vs
  8.64 cm on 9 photos); five of the nine excluded test photos are also Garfish.
- **By size:** predictions shrink toward the species mean, so unusually small
  and unusually large fish, the ones that matter for size limits, are estimated
  least accurately. Fish more than 10 cm below their species' mean are
  overestimated by 8.1 cm on average, and fish more than 10 cm above it are
  underestimated by 7.0 cm. The smallest fish (under 27.7 cm, n = 53) have
  5.96 cm MAE and 32.0% MAPE; the largest (94.3–111 cm, n = 15) have 9.14 cm
  MAE and 8.9% MAPE.
- **Depth:** relative depth cut errors on zoom-derived photos, but on
  uncontrolled photos it had no consistent effect: across 20 matched pairs it
  lowered the error in 10 (clearly in two, by 0.11 and 0.32 cm) and raised it
  in 10 (clearly in one, an unstable per-species fit), and for the selected
  DINOv2 pipeline it changed MAE by +0.004 cm (confidence interval crossing
  zero). This suggests that monocular depth tracks capture conditions rather
  than recovering metric distance.

## Research explorer

{{ figure(src="/images/projects/fishometry-running.png", alt="Fishometry prediction page with model and split selectors, error metrics, and a predicted-versus-measured length scatter plot", caption="The explorer on the controlled test split: stored XGBoost predictions from coordinates and depth for 46 images.") }}

The explorer compares predictions with measured lengths by dataset, model,
split, species, and individual image, so every reported MAE traces back to the
per-image predictions that produced it. The code is public; apart from the one
photo at the top of this page, the photos, labels, and checkpoints are not
distributed, so the explorer runs locally.
These are offline results for the species and capture conditions in the data,
not a general-purpose measuring tool.

## What I took from it

- **One photo does not remove scale ambiguity.** Length is almost exact when
  capture geometry is fixed, degrades when digital zoom varies the apparent
  size, and is about a third better than the species average in ordinary
  angler photos.
- **Find out where the accuracy comes from.** Fixed geometry explains the
  near-exact controlled result. In uncontrolled photos the species alone sets
  the baseline, detected measurements lower the error a little, and the whole
  image lowers it most.

</details>
