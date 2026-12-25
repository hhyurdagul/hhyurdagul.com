+++
title = "Gler — A GUI Framework for Odin"
description = "A GUI framework for the Odin language that draws every pixel itself, is styled with CSS, and lets AI agents use any app from the command line."
date = 2026-12-24
weight = 7
aliases = ["/projects/skald/"]

[extra]
group = "Independent"
hue = 20
replay = "gler-replay"
replay_caption = "Real commands and screenshots from Gler's music player example; the replies are shortened. The songs and covers are generated."
short_title = "Gler"
card_description = "A GUI framework for Odin, styled with CSS and usable by AI agents from the command line."
status = "Active development"
role = "Designer and developer"
repo_url = "https://github.com/hhyurdagul/gler"
stack = ["Odin", "wgpu", "SDL3", "WebAssembly", "WebGPU", "Nix"]
metrics = [
  { value = "8 MB", label = "for the whole music player on Linux" },
  { value = "70 ms", label = "from start to first frame on a laptop" },
  { value = "0 wakeups", label = "while nothing on screen changes" },
]
screenshot = "images/projects/gler-card.png"
screenshot_alt = "Gler cover: an 8 MB music player with no browser inside, over a drawn app window with one selected row."
+++

Gler is a GUI framework for [Odin](https://odin-lang.org). It has no browser
engine and no native widgets: it lays out, shapes and draws everything itself,
and apps are styled with CSS. The same app runs in a window on Linux and in a
browser. Every app can also be used from the command line, so an AI agent needs
no extra tools to operate it.

## What I did

- Built the engine in Odin: a node tree, a CSS cascade, flexbox and grid
  layout, text, and two renderers, one on the GPU and one on the CPU.
- Gave every app a control interface: `click`, `type`, `tree` and `screenshot`
  work on a running app, and each action replies with what changed.
- Made both ways in the same: a `click` command goes through the same code as a
  mouse click, so what an agent tests is what a person gets.
- Kept CSS strict: anything unsupported is an error with its line and a
  suggestion, never silently ignored.
- Connected apps to screen readers, through AT-SPI on Linux and a hidden page
  structure in the browser.

## Results and limits

- The music player is an 8 MB binary. SDL3 and the Vulkan loader are shared
  libraries beside it.
- A changed frame takes 0.08 to 0.41 ms of CPU time in that app, measured on a
  laptop with integrated graphics; the GPU driver's own time comes on top.
- Linux and the web are supported today. Windows and macOS are in progress and
  come before version 1.
- The CSS is a deliberate subset, listed in the documentation.

<details class="writeup">
<summary>Full write-up<small>Driving an app, design decisions, measurements</small></summary>

## Using an app without looking at it

An agent finds things the way a person does, by what they say:

- `click ':text(Late Night Drive)'` clicks the thing with that text. A typo
  gets a suggestion instead of a bare failure.
- `tree --controls` lists only what can be used right now. On the music
  player's search page that is 4.8 KB of text, against 102 KB for the full tree.
- `screenshot` draws on the CPU, so the picture is the same on every machine,
  with or without a window.
- `run` plays a file of commands and stops at the first failure, which makes the
  same commands work as a test.

## Design decisions

- **One way to change the interface.** App code, commands and stylesheet reloads
  all use the same procedures.
- **The program says what, the stylesheet says how.** Elements carry meaning;
  CSS decides how they look. In debug builds a saved stylesheet applies to the
  running app.
- **Two renderers that must agree.** Tests compare the GPU's output with the
  CPU's, and the CPU takes over in browsers without WebGPU.
- **Budgets, not adjectives.** A check compares binary size, web size, work per
  frame and peak memory with recorded limits.
- **Nothing runs when nothing changes.** An idle app does not wake up.

## Measurements

Release build of the music player, on a laptop with integrated graphics, with
about 530 nodes on screen.

| What | Measured |
|---|---|
| Start to first frame | about 70 ms |
| Memory with the window open | about 40 MB |
| Animation frame | 0.08 ms |
| Page change | 0.17 ms |
| Scrolling 2,000 rows | 0.29 ms |
| Typing in the search field | 0.41 ms |
| Web version, compressed | 1.04 MB |

Frame times are Gler's own CPU work for one changed frame.

</details>
