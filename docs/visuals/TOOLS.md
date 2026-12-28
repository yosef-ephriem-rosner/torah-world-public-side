# Which tool for which visual
Tested on 28 December 2026 with one real example: the doorway of Shemos 12:7 with the blood on the lintel and the two doorposts, made five times. The scripts are in `docs/visuals/tooltest/`.

| Tool | Result on the page | Time to make it | What it needs | For us |
|---|---|---|---|---|
| **Table and bars in HTML** (format of `visuals.js`) | text, 0 KB of pictures | none | nothing | Best on a phone: large letters, both languages, can be copied and searched |
| **SVG**, written by a script | 3.5 KB a view | under 1 second | nothing | Sharp at every size, Hebrew from the site's own font, dark theme, both languages in one file, a mistake is corrected in one line |
| **three.js** | 571 KB, 142 KB packed, once for all models; the model itself is 1 KB | 0.7 seconds to the first picture | loads after a tap | Can be turned. No letters in it by itself: labels need separate work |
| **OpenSCAD** | STL model, 14 KB; no Hebrew text tested | 4 seconds | 10 MB program | Exact measures; short scripts |
| **CadQuery** | STL 6 KB and a line drawing in SVG, 6 KB | 24 seconds, mostly loading | 1.7 GB of packages | Gives a line drawing out of the model. In the test the drawing came out upside down and without colours: every direction must be looked at |
| **Blender** (bpy 5) | a picture, 2 KB as webp, 539 KB as png | 25 seconds | 1 GB of packages | Looks like a photo, but cannot be turned, and every correction is a new picture. Here it says nothing that the SVG does not say |

## Recommendation
1. Table or bars first. 11 of the 14 visuals of Vaera and Bo need nothing more.
2. SVG by script for trees, plans, sections and the order of things.
3. three.js only where the learner must see behind or inside: the Mishkan, the parts of the mizbeach, a sukkah. One small file with the boxes, loaded after a tap. Not needed in the first round, so it is not on the site.
4. OpenSCAD only where exact amos and tefachim must fit together; its model then goes into three.js.
5. Not CadQuery and not Blender for now: over 1 GB each, for no gain in this work.

Not measured: speed on a real old phone; three.js was run in Chromium on a server without a graphics card.
