# JAES A320 web model

A modified version of the Airbus A320 model from
[FlightGear A320-family](https://github.com/legoboyvdlp/A320-family) (revision 2509), used by the
Fly-by-Wire 3D module of the Jayam Aviation Explanation System (JAES).

## License

GNU General Public License version 2. See [LICENSE](LICENSE).

Copyright of the original work: Josh Davidson, Jonathan Redpath, merspieler, Matthew Maring,
Thorsten Herrmann, Semir Gebran. The upstream copyright notes are in
[UPSTREAM-COPYRIGHT.md](UPSTREAM-COPYRIGHT.md).

## What we changed (12 December 2026)

- The fuselage and static parts are merged into one mesh.
- Landing gear and some parts are removed.
- The origin of each control surface is moved to its hinge line.
- Textures are reduced to two colours.
- The result is exported to glTF. Only the sidestick is taken from the cockpit model.

## Files

| File | What it is |
|---|---|
| `a320.glb` | The converted aircraft |
| `stick.json` | The converted sidestick |
| `export_model.py`, `acparse.py` | The conversion scripts |
| `original-models.zip` | The upstream files the scripts read |

## Rebuild

Needs Blender 4.5. Unzip `original-models.zip` in this folder, then run:

```
blender --background --factory-startup --disable-autoexec --python export_model.py -- Models out
```

The results are written to `out/`.
