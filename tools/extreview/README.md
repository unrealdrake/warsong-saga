# External sprite review tools (vendored, MIT, run locally - nothing is uploaded)

- `pxl/` - linter of https://github.com/uilianks/pxl (c1bea5c): noise orphans, doubled corners in lines, pillow shading, close colours
- `pixelize/` - linter of https://github.com/KennethLG/Pixelize (0ee30ff): orphans, jaggies, banding (only the import path is changed)
- `rules/` - pixel-art rules of https://github.com/with-pebbly/aseprite-ai-artist (7f8e757): silhouette, checklist, lines, clusters, scale, clothing and capes

`python3 tools/extreview/review.py frames.json` ({"name": [[row strings or palette indices]...]}) prints the findings per sprite.
