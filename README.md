# PicShop

A lightweight Python command-line tool to create a zoom-in animation from a photo, optionally continuing into an inset image (for example, a phone visible in a reflection) and exporting a looping GIF.

## Requirements

- Python 3.9+
- Pillow (`pip install Pillow`)

## Quick start (Windows)

```powershell
py -m pip install Pillow
py picshop.py photo.jpg --target 0.08,0.10,0.14 --output zoom.gif
```

Target is normalized `x,y,width` for the rectangle to zoom into; its height is inferred from the image aspect ratio. Tune these values for your photo. Default is centered.

For a nested zoom, crop the image shown on the phone screen into a separate image, then run:

```powershell
py picshop.py photo.jpg --target 0.08,0.10,0.14 --inset phone-screen.jpg --output zoom.gif
```

This zooms to the selected region, crossfades to the inset, and zooms through the inset. Without `--inset`, it zooms into the target and loops back to the beginning.

## Determine zoom coordinates from two photos

Create a second copy of the original with a clear rectangular outline around the desired zoom area. Use a distinct saturated color (red, blue, or green), and keep the marked image's dimensions and orientation unchanged. The photos are inputs only and do not need to be placed in the repository.

Run the picker with the original first and marked copy second:

```powershell
py target_picker.py original.jpg marked.jpg
```

It prints normalized `x,y,width` values and a ready-to-copy `--target` argument. For example:

```powershell
py picshop.py original.jpg --target 0.08,0.10,0.14 --output zoom.gif
```

Cygwin:

```bash
python3 target_picker.py original.jpg marked.jpg
```

It detects the largest connected region of distinct saturated color, so use an outline color that is not prominent elsewhere in the photo. The height of the zoom area reported by the picker is informational; `picshop.py` computes the actual zoom height from the output aspect ratio. Processing is local: the tool reads the image files and does not upload or store them.

## Cygwin

Install Python and pip for Cygwin, then:

```bash
python3 -m pip install Pillow
python3 picshop.py photo.jpg --target 0.08,0.10,0.14 --output zoom.gif
```

## Options

```text
--target X,Y,W       normalized zoom region (default 0.5,0.5,0.25)
--inset PATH          optional nested image, e.g. a crop of a phone screen
--output PATH         output GIF (default zoom.gif)
--frames N            frames per zoom leg (default 48)
--duration MS         duration per frame (default 35)
--size WIDTHxHEIGHT   output size (default source dimensions)
```

Only Python and Pillow are needed. Processing is local; no image is uploaded. Large photos can make large GIFs; reduce dimensions with e.g. `--size 480x640`.
