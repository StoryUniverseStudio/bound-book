# Bound book

A leather-bound blank book for Blender that opens at any page, as a ledger, a calf-bound book, an old volume or a pocket book.

![A ledger, an old volume, an open book and a pocket book](images/preview.jpg)

- **Opens anywhere:** the pages bend out of the spine, and the book always rests on the table
- **Any size:** from a pocket book to a thick folio
- **Real construction:** boards, raised bands, sewn ends and hundreds of separate page edges
- **Blank pages, ready for writing:** each open page has its own material
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

The materials come from other repositories, so those folders have to sit beside this one. This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/bound-book
python3 asset-format/asset_tool.py fetch bound-book
```

These are the common ones:

| Object | Closed or open size | Cover |
|---|---|---|
| Ledger, closed | 21 × 33 cm, 4 cm thick | Suede-like reverse calf |
| Ledger, open | 44 × 33 cm | The same |
| Calf book, closed | 16 × 24 cm, 4 cm thick | Plain calf, five raised bands |
| Calf book, open | 33 × 24 cm | The same |
| Old volume, closed | 13 × 20 cm, 3 cm thick | Worn, cracked calf |
| Pocket book, closed | 10 × 17 cm, 2 cm thick | Sprinkled calf |

| Level | For | Faces in each book |
|---|---|---|
| Hero | Close-ups | About 700,000 to 790,000 |
| Standard | Normal shots | About 50,000 |
| Background | Filling a scene | 282 |

The open ones, and any other pose, are settings on the four books in `Bound book.blend`. All six are `presets` in [asset.json](asset.json). To make one into a finished shape, get [Asset format](https://github.com/StoryUniverseStudio/asset-format) and run:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "ledger-closed:Hero"
```

The bottom of each book is at table level. Made and tested in Blender 5.3. Older versions haven't been tested.

![The ledger lying open](images/open.jpg)

## Changing them

Open `Bound book.blend`, select a book and change the settings in its **Bound book** modifier:

| Setting | What it does |
|---|---|
| Opening | 0° is closed and 180° lies flat. You can animate it |
| Open at | Which page, from the front cover to the back |
| Width, Height, Thickness | Of the pages |
| Leaves | How many page edges show |
| Rough edges, Curl | Uneven page edges, and lifted corners |
| Board, Overhang | Thickness of the covers, and how far they reach past the pages |
| Roundness, Raised bands, Band height | The spine |
| Pressed lines | The double border on the covers |
| Seed, Edge wear, Dirt, Warp | Age, different for each seed |
| Leather, pages, edges, endpapers, thread | The materials |
| Detail | Hero, Standard or Background |

- **To write on the pages,** change **Left page** and **Right page**. Their UV maps start at the bottom left corner of each page, and 1 unit is 1 metre.
- **It opens at one place.** Single pages can't turn by themselves.

![Close-up of the spine at Hero detail](images/close-up.jpg)

## Where the design comes from

It follows the usual leather binding of the 1700s and early 1800s. The bands, joints and pressed lines were checked by eye against photos of [a model of an 18th-century binding by Karen Hanmer](https://karenhanmer.squarespace.com/gallery/p/18thcencutaway). The sizes are estimates, and it isn't a copy of any particular book.

## What it's made from

| Part | Repository |
|---|---|
| Covers | [Calfskin](https://github.com/StoryUniverseStudio/calfskin) |
| Pages | [Rag paper](https://github.com/StoryUniverseStudio/paper-rag) |
| Sewing at the ends of the spine | Linen thread, from [Canvas](https://github.com/StoryUniverseStudio/canvas) |

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included, and the books use no images. The wooden boards in the pictures are [Wooden board](https://github.com/StoryUniverseStudio/wooden-board) with [Aged pine](https://github.com/StoryUniverseStudio/wood-pine-aged), which use the textures below.

They were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Pine boards | Wood 098 | [ambientCG](https://ambientcg.com/a/Wood098) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-098) | [8K JPG](https://ambientcg.com/get?file=Wood098_8K-JPG.zip) |
| Board ends | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.0:** first version
