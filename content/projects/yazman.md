+++
title = "Yazman — Turkish and English Speech Recognition"
description = "A small Turkish-English speech recognizer in training, and the public dataset behind it: 3,860 hours of Turkish speech with checked transcripts."
date = 2026-12-24
weight = 8

[extra]
group = "Independent"
hue = 125
replay = "yazman-replay"
replay_caption = "Three real clips of one maths lesson in the public dataset (YODAS2, CC BY 3.0), with their three transcripts. Differences are character error rates after normalizing case, punctuation and numbers."
short_title = "Yazman"
card_description = "A small Turkish-English speech recognizer in training, and the public dataset behind it."
status = "Dataset public · Model in training"
role = "Designer and developer"
dataset_url = "https://huggingface.co/datasets/hhyurdagul/turkish-english-asr"
stack = ["Python", "PyTorch", "NVIDIA NeMo", "Lhotse", "vLLM", "Hugging Face"]
metrics = [
  { value = "3,860 hours", label = "of Turkish with checked transcripts" },
  { value = "65%", label = "of 1.96 million checked clips kept" },
  { value = "2,296 hours", label = "of English in the same format" },
]
screenshot = "images/projects/yazman-card.png"
screenshot_alt = "Yazman cover: 3,860 hours of checked Turkish speech, over a sound wave and three transcripts, two of which agree."
+++

Yazman (Turkish for *scribe*) is a small speech recognizer for Turkish and
English, meant to run on a laptop's processor. The model is still in training.
The dataset I built for it is public: thousands of hours of Turkish speech whose
transcripts were checked, not just collected.

## What I did

- Found the real problem first: Turkish audio is plentiful, but its transcripts
  are mostly YouTube subtitles, with missing words, paraphrases and automatic
  captions.
- Had two strong Turkish recognizers, Qwen3-ASR-1.7B and qitv-asr-tr-parakeet,
  transcribe every one of those clips again.
- Kept a clip only when at least two of the three transcripts agree within 5%
  character error. Most music, noise, crosstalk and wrong subtitles drop out.
- Published all three transcripts of every checked clip, kept or not, so anyone
  can set their own limit.
- Put 2,296 hours of open English speech in the same format, so the two
  languages mix without extra work.

## Results and limits

- 1.28 million of 1.96 million checked clips passed: 3,860 hours. With Common
  Voice and FLEURS, the Turkish part is 3,922 hours.
- The check is automatic, not a human review. A kept clip, especially a long
  one, can still have a word or two wrong.
- No test split of any corpus is included, so models trained on it can still be
  measured on Common Voice, FLEURS and LibriSpeech.
- The model is not released, and there are no accuracy figures here until it is.

<details class="writeup">
<summary>Full write-up<small>Sources, format and credits</small></summary>

## What is in the dataset

| Source | Language | Hours | Transcripts |
|---|---|---:|---|
| YODAS v3 YouTube (Alania segments) | Turkish | 1,988 | checked |
| YODAS2 YouTube, automatic subtitles | Turkish | 1,319 | checked |
| YODAS2 YouTube, manual subtitles | Turkish | 361 | checked |
| ISSAI Turkish Speech Corpus | Turkish | 193 | checked |
| Common Voice 19 and FLEURS | Turkish | 62 | original |
| LibriSpeech with LibriSpeech-PC text | English | 874 | original |
| YODAS-Granary YouTube | English | 827 | original |
| VoxPopuli | English | 326 | original |
| Common Voice 19 | English | 269 | original |

Clips are 16 kHz mono FLAC of up to 30 seconds. The dataset page has a playable
preview of 400 clips, with the three transcripts side by side.

## Credits

The audio and original transcripts come from ESPnet (YODAS), PatientDesk AI
(Alania), ISSAI, NVIDIA (Granary, LibriSpeech-PC), LibriSpeech, Meta (VoxPopuli),
Mozilla Common Voice and Google (FLEURS). The checking was done with models by
the Qwen team and Ozan Karaali. Every source keeps its own licence, listed on the
[dataset page](https://huggingface.co/datasets/hhyurdagul/turkish-english-asr).

</details>
