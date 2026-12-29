# Bound book: notes for AI agents

One adjustable leather-bound book, with six ready-made versions. `README.md` explains it to people. This file covers what you need to use or change it.

## Files

| File | What it is |
|---|---|
| `<object> - Hero.blend`, without the comma | One book each, as a plain mesh |
| `Bound book - Standard.blend`, `- Background.blend` | All six, as plain meshes |
| `Bound book.blend` | Four adjustable books, all closed |
| `source/bound_book.py` | The node group. **This is the master** |
| `source/build.py` | The ready-made books, and rebuilds every `.blend` here |
| `asset.json` | The version, and which other repositories this needs, at the exact versions used. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy, math

with bpy.data.libraries.load("Bound book.blend", link=False) as (src, dst):
    dst.objects = ["Ledger"]
book = dst.objects[0]
bpy.context.scene.collection.objects.link(book)
book.location = (0, 0, 0)

modifier = book.modifiers["Bound book"]
ids = {s.name: s.identifier for s in modifier.node_group.interface.items_tree if s.item_type == "SOCKET" and s.in_out == "INPUT"}
getattr(modifier.properties.inputs, ids["Opening"]).value = math.radians(180)
getattr(modifier.properties.inputs, ids["Open at"]).value = 0.4
```

- **Keep the folders** listed under `open` in `asset.json` beside this one, or it has no materials.

## What to rely on

- **Ready-made objects:** `Ledger, closed`, `Ledger, open`, `Calf book, closed`, `Calf book, open`, `Old volume, closed`, `Pocket book, closed`.
- **Adjustable objects:** `Ledger`, `Calf book`, `Old volume`, `Pocket book`.
- **Position:** the lowest point is at Z = 0. The spine runs along Y, halfway up the page. The back cover reaches towards +X, and the front cover opens towards -X. The top of the page is +Y.
- **Pages:** `Left page` and `Right page` are separate material inputs. On each, `UVMap` starts at the bottom left corner and is in metres.
- **Attributes:** `wear`, `cavity`, `grime`, `edge`, `crease` and `tone`, all on points, 0 to 1.

## Known traps

- **Objects in the shared files sit in a row,** so set the location after appending.
- **The two pages share one material in the ready-made files.** To write on one page, use `Bound book.blend`.
- **It rises slightly as it opens,** because the raised bands end up underneath.
- **The pages are two solid blocks** with grooved edges, not separate sheets.
- **The pressed lines need close rows of points.** `zones` in `bound_book.py` packs them near the edges. If you move a line, move its zone too.
- **Background has no bands, sewing or page edges.**

## Change it

1. Edit `source/bound_book.py`, or `BOOKS` in `source/build.py`. New settings go last.
2. Get every repository it needs with `asset_tool.py fetch bound-book --build`.
3. Run `blender -b --factory-startup --python-exit-code 1 -P source/build.py`. It stops if any surface has gaps.
4. Render it closed, half open and flat, and look at the joints and the middle of the pages.
5. Keep object names, setting names and origins the same, because other scenes depend on them. If one has to change, make it a new major version.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
