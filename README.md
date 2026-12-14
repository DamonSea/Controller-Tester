# Controller Tester

<p align="center">
  <a href="https://damonsea.github.io/Controller-Tester/"><img alt="Play" src="https://img.shields.io/badge/%E2%96%B6%EF%B8%8E%20%20Play-7b4dff?style=for-the-badge&labelColor=7b4dff" height="48"></a>
</p>
<p align="center">Opens the tester in your browser. Plug in a controller and press any button.</p>

A browser controller tester inspired by the Joypad tester. Plug in a controller and every button, stick and trigger lights up live on a drawing of that controller, with a full set of tests and tools underneath.

Works with the DualSense, DualShock 4, Xbox controllers, the Switch 2 Pro Controller, Joy-Con 2 and the GameCube controller, plus most other standard gamepads.

## Running it

The easiest way is GitHub Pages. In the repo settings open Pages, pick the `main` branch and the root folder, and the tester will be live at `https://damonsea.github.io/Controller-Tester/`.

To run it straight from your computer, open `controller-tester-standalone.html` in Chrome or Edge. It has the 3D DualSense model built in, so it works without a web server. (`index.html` loads the model from `dualsense.glb` next to it, which only works when the page is hosted.)

Chrome or Edge on a computer is needed for anything that talks to the controller directly. That covers WebHID (touchpad fingers, motion, battery, lights, adaptive triggers) and WebUSB (waking the Switch 2 Pro).

## Features

**Live view**
- Drawings of the DualSense, Xbox, Switch Pro, Joy-Con 2 and GameCube controllers, picked automatically
- Stick plots with raw values, circularity tracing and a deadzone ring
- Analog trigger bars that remember the furthest pull
- Button chips that mark every input you have tested
- Touchpad finger tracking, motion and battery on the DualSense and DualShock 4 over WebHID

**Tests and tools**
- Drift test with an adjustable deadzone
- Snapback test that measures how far a stick overshoots center when released
- Precision trace with a circle, a square and a figure 8, scored out of 100
- Report timing with rate, jitter and a histogram
- Rumble, including trigger rumble and HD rumble on the Switch 2 Pro
- Lights for the DualSense lightbar, player lights, mute light and adaptive triggers, plus Switch 2 Pro player lights
- Motion with a live 3D tilt view
- Reaction and mash games with saved best scores
- Fighting game style input history with frame counts
- Health report card with an A to F grade that can be saved as an image
- Raw HID report viewer

**Modes**
- 3D mode with a real, textured DualSense model you can spin in any direction that follows your inputs and can follow the controller's motion
- Compare mode for two controllers side by side
- Stream overlay with a green screen or transparent background for OBS (add `#overlay` to the address to open straight into it)
- Button sound packs, off by default
- A Map wizard for any controller whose buttons come through in the wrong order

## Switch 2 Pro Controller

Over USB the Switch 2 Pro sends nothing until it gets a wake up command. When the tester sees one, click **Wake controller** and pick it in the box that opens. The button layout recorded with the Map wizard is built in, so it reads correctly with no setup.

`pads.js` packages that support for other browser games. Load it before a game's own scripts and the Switch 2 Pro shows up as a standard layout gamepad, wakes itself after the first time, rumbles through the usual `vibrationActuator`, and can swap on screen button symbols to B, A, Y and X. Snowball Wars and Starbeat Squadron use it.

## The 3D DualSense model

`dualsense.glb` was converted from **"Playstation 5 Dualsense" by AHarmlessPotato** on Sketchfab (https://sketchfab.com/3d-models/playstation-5-dualsense-878c1f882808477ab81c2fe86d5a3936), licensed under Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/). The conversion shrank the textures from 4K to 1K and split every button, stick and trigger into its own named part so it can move. The tester also shows this credit in 3D mode.

The scripts in `tools/` rebuild it from the original download. Put the Sketchfab files in a `source/` folder (`source/model/model.dae` and `source/textures/`), then run these from that folder's parent.

1. `python3 tools/parse.py` reads the Collada file
2. `python3 tools/split_pieces.py` splits it into pieces and lists them by position
3. `python3 tools/build_glb.py` writes `dualsense.glb`
4. `python3 tools/preview.py` renders quick preview images to check the result
5. `python3 tools/build_standalone.py` rebuilds `controller-tester-standalone.html`

They need Python 3 with numpy, lxml and Pillow. The `source/` folder is not committed because the original download is about 95 MB.

## Files

| File | What it is |
| --- | --- |
| `index.html` | The tester |
| `controller-tester-standalone.html` | The tester with the 3D model built in, for opening from your computer |
| `dualsense.glb` | The converted DualSense model |
| `pads.js` | Switch 2 Pro support for other browser games |
| `tools/` | Model conversion scripts |
