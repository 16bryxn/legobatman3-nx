legobatman3-nx: LEGO Batman 3: Beyond Gotham (Xbox 360, title 57520845) on the Nintendo Switch
==============================================================================================

Version 0.1.0 (2026-12-25): the first release. Experimental.

A static recompilation of the Xbox 360 game's code to native ARM code for the Switch, with a Direct3D-level renderer
on deko3d (the Switch's own graphics API). It is not an emulator: the game's PowerPC code was translated ahead of
time, and native code answers the Xbox 360's system and graphics calls.

You need your own copy of the game (the Xbox 360 disc). This package holds no game files and no game data: only the
recompiled program, its settings, the PC tool that makes the shaders from your own game, and these texts.
INSTALL.txt has the steps.

State
-----
- The game plays on a real Switch (handheld, CPU 1428 MHz, memory 1600 MHz): the picture, music, voices, effects and
  cutscenes are right.
- Speed: 30 frames a second in most places, with dips into the mid 20s in the heaviest scenes. The first time an
  area appears, its new shader variants compile in the background and can hitch briefly. They are cached on the SD
  card, so it does not happen again.
- The build is profile-guided and link-time optimised (trained on two console play sessions), with machine-optimised
  copies of the game's hottest functions and hand-written native code for Direct3D's constant and state writers.
- The game uses all four CPU cores when the launcher gives them (INSTALL.txt, "Launching").
- Not supported: online play, title updates. DLC is untested.

Known issues
------------
- Dips into the mid 20s in the busiest scenes (many characters, effects and large open areas): the game's own CPU
  work runs out of time there. A higher CPU clock helps, and a GPU clock of 768 MHz helps the heaviest scenes.
- Brief hitches the first time an area appears (the shader variants compiling; see above).
To report a bug: INSTALL.txt, "Reporting a problem".

Credits
-------
This port stands on the work of many projects and people:

- legomovie-nx, the same author's port of The LEGO Movie Videogame: this port was cloned from it.
- renut_nx_ultimate_base and the Switch ports by ChanseyIsTheBest: the base legomovie-nx was cut from, with the fixes
  and optimisations collected from every port before it.
- ReXGlue SDK by Tom Clay, with portions from Xenia (Ben Vanik and the Xenia contributors): the recompiler and the
  Xbox 360 runtime. BSD-3-Clause.
- reNut by masterspike52: the Direct3D-level renderer. XenosRecomp by hedge-dev and contributors: the shader
  translator. MIT.
- nfsmw-nx by StevensND (the SDK's Switch layer, the profiling and PGO method), NFSMW Recompiled by madelrandel-blip,
  masseffect-nx by NebadasSwifty, NetherSX2_nx by NaGaa95 (the four-core layout; MIT), and every port whose fixes the
  base carries (THIRD_PARTY_NOTICES.md lists them).
- lego-lord-of-the-rings-nx by g-brrzzn, lswtcs-nx and legobatman-recomp by surblazer: the other LEGO ports, read
  for their ideas (nothing of their code is copied). recomp-playbook by g-brrzzn (MIT).
- plume, uam, deko3d and libnx (switchbrew, devkitPro), devkitA64, Dear ImGui, LZ4, ZXC, FFmpeg and libmspack
  (LGPL-2.1), fmt, spdlog, xxHash, toml++, glslang, SPIRV-Tools, SPIRV-Cross, zstd and the other libraries listed
  with their licences in THIRD_PARTY_NOTICES.md.

Licence
-------
The port's own code is GPL-3.0 (LICENSE). The SDK keeps its BSD-3-Clause licence, and the shader translator's changes
are MIT, as their folders say. The source of this exact build is published with it (source_<commit>.tgz). FFmpeg and
libmspack are LGPL: the source and docs/building.md have everything needed to rebuild and relink the NRO with a
modified version of them.

No affiliation with Microsoft, Nintendo, Warner Bros. Games, TT Games, DC or the LEGO Group. LEGO, LEGO Batman 3:
Beyond Gotham, Batman and the DC characters are trademarks of their owners. Running homebrew requires custom firmware,
which violates Nintendo's terms of service and can get a console banned: your call.

Made with help from Claude (Anthropic).
