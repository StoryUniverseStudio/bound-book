# Bound book: notes for AI agents

One adjustable leather-bound book, with six presets. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Bound book.blend` | Four adjustable books, all closed |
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

- **Adjustable objects:** `Ledger`, `Calf book`, `Old volume`, `Pocket book`.
- **Position:** the lowest point is at Z = 0. The spine runs along Y, halfway up the page. The back cover reaches towards +X, and the front cover opens towards -X. The top of the page is +Y.
- **Pages:** `Left page` and `Right page` are separate material inputs. On each, `UVMap` starts at the bottom left corner and is in metres.
- **Attributes:** `wear`, `cavity`, `grime`, `edge`, `crease` and `tone`, all on points, 0 to 1.

## Known traps

- **The two pages share one material to begin with.** To write on one page, change its slot.
- **It rises slightly as it opens,** because the raised bands end up underneath.
- **The pages are two solid blocks** with grooved edges, not separate sheets.
- **The pressed lines need close rows of points.** `zones` in `make.py` packs them near the edges. If you move a line, move its zone too.
- **Background has no bands, sewing or page edges.**

## Change it

The script is `bound-book/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Render it closed, half open and flat, and look at the joints and the middle of the pages, at all three detail levels.
