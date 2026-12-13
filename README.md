# JAES A320 web model

![The A320 model](preview.webp)

A modified version of the Airbus A320 model from
[FlightGear A320-family](https://github.com/legoboyvdlp/A320-family) (revision 2509), used by the
Fly-by-Wire 3D module of the Jayam Aviation Explanation System (JAES).

## Used in

### Fly-by-Wire 3D

Changed from the original model (12 and 13 December 2026):

- The fuselage and static parts are merged into one mesh.
- Landing gear and some parts are removed.
- The origin of each control surface is moved to its hinge line.
- Repainted white with cabin and cockpit windows.
- Only the sidestick is taken from the cockpit model.
- The result is exported to glTF.

Added in the game:

- Elevator, rudder, ailerons and spoilers move.
- The part being explained is highlighted in red.
- Cartoon shading with outlines.
- A draggable sidestick with its base.
- A primary flight display, sky and clouds.
- Riko as the guide.

The game code is part of JAES and is not in this repository.

## License

GNU General Public License version 2. See [LICENSE](LICENSE).

Copyright of the original work: Josh Davidson, Jonathan Redpath, merspieler, Matthew Maring,
Thorsten Herrmann, Semir Gebran. The upstream copyright notes are in
[UPSTREAM-COPYRIGHT.md](UPSTREAM-COPYRIGHT.md).

## Files

| File | What it is |
|---|---|
| `a320.glb` | The converted aircraft |
| `preview.webp` | A picture of the model |
| `stick.json` | The converted sidestick |
| `export_model.py`, `acparse.py` | The conversion scripts |
| `livery-a320.png`, `buat_cat.py` | The white paint and the script that made it |
| `original-models.zip` | The upstream files the scripts read |

## Rebuild

Needs Blender 4.5. Unzip `original-models.zip` in this folder, then run:

```
blender --background --factory-startup --disable-autoexec --python export_model.py -- Models out
```

The results are written to `out/`.
