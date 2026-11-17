# Chrono Detective Demo

A small playable prototype of **Chrono Detective**, built with Python and Pico2D.

## Run

```powershell
python main.py
```

Install Pico2D first if needed:

```powershell
python -m pip install pico2d
```

## Controls

- `A` / `D` or `←` / `→`: move
- `W` / `↑`: jump
- `Space`: switch between Past and Present (1.5 second cooldown)
- `E`: activate the past control console
- `R`: restart after completing the demo
- `Esc`: quit

## Demo stage

The scrolling stage is 3,200 pixels wide. It has three bridges that exist in the past and two past consoles that open the matching shutters.

The game uses PNG artwork in `assets/`: `detective_spr.png` supplies the Idle, Walk, and Jump animations; separate Past and Present lab panoramas and a transparent tileset supply the map visuals.

Falling below the stage shows a `YOU DIED` message, then rewinds the detective to the entrance while keeping activated consoles.
