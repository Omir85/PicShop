# PicShop

A lightweight Python command-line tool to create a looping zoom animation from a photo, optionally continuing into an inset image and exporting a GIF.

## Requirements

- Python 3.9+
- Pillow (`python -m pip install Pillow`)

## Automatic target detection and GIF generation

Create a copy of the original photo and cover the desired zoom area with a solid, vivid-red filled rectangle (not an outline). Keep both images' dimensions and orientation identical. Run:

```bash
python -m pip install Pillow
python picshop_auto.py original.jpg marked.jpg
```

This detects the changed red rectangle, calculates the target, and generates a GIF. Defaults: 48 frames, 64 colors, 25 ms per frame, size 480x640 for portrait or 640x480 for landscape, and output `<original-stem>-zoom.gif` (e.g. `photo.jpg` creates `photo-zoom.gif`). Override as needed:

```bash
python picshop_auto.py original.jpg marked.jpg --size 480x640 --frames 60 --colors 96 --duration 30 --output result.gif
```

The images are processed locally and are not uploaded or stored in the repository.

## Manual target detection

To print normalized `x,y,width` coordinates without creating a GIF:

```bash
python target_picker.py original.jpg marked.jpg
```

## Manual GIF generation

```bash
python picshop.py photo.jpg --target 0.08,0.10,0.14 --size 480x640 --output zoom.gif
```

Target coordinates are normalized `x,y,width`. The target's top-left is the upper-left corner of the final crop; crop height is inferred from image and output aspect ratios. To zoom through a nested inset image:

```bash
python picshop.py photo.jpg --target 0.08,0.10,0.14 --inset phone-screen.jpg --size 480x640 --output zoom.gif
```

The manual generator defaults to 96 frames, 96 colors, and source-image dimensions. Options: `--target X,Y,W`, `--inset PATH`, `--output PATH`, `--frames N`, `--duration MS`, `--size WIDTHxHEIGHT`, `--colors N`.

## Cygwin

Install Python and pip for Cygwin, then install Pillow as above. The same commands work from Cygwin:

```bash
python picshop_auto.py original.jpg marked.jpg
```

Large output dimensions and more frames increase GIF size; fewer colors can affect image quality.
