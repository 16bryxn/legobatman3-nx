<h1 align=center>legobatman3-nx</h1>

<p align=center>LEGO Batman 3: Beyond Gotham (Xbox 360) on the Nintendo Switch: a static recompilation with a Direct3D-level renderer on deko3d.</p>

> [!NOTE]
> **Experimental.** The game plays on a real Switch at 30 frames a second in most places, with dips into the mid 20s
> in the heaviest scenes. See "Known issues" below.

The game's PowerPC code is translated ahead of time to native ARM code (ReXGlue). The SDK answers the Xbox 360's system
calls, and Renut, a renderer on deko3d, answers its Direct3D calls. It is not an emulator. It was cloned from
[legomovie-nx](https://github.com/16bryxn/legomovie-nx), which was cut from
[renut_nx_ultimate_base](https://github.com/ChanseyIsTheBest/renut_nx_ultimate_base), the base that collects the fixes
of the earlier Switch ports of Xbox 360 games.

You need your own copy of the game (the Xbox 360 disc, title 57520845). This repository holds no game files and no code
generated from a game.

## State

- **Plays on the console:** handheld, CPU 1428 MHz, memory 1600 MHz. Console runs 1 and 2 (2026-12-24/25): the picture
  right, the music, voices and effects right, the cutscenes playing.
- **Speed:** a profile-guided, link-time-optimised build (two console training runs), with machine copies of the
  hottest game functions and hand-written natives for Direct3D's constant and state writers. 30 fps in most places;
  the heaviest scenes dip into the mid 20s, where the game's own threads run out of time. With four CPU cores the
  renderer's command work moves to the fourth. The first time an area appears, its new shader variants compile in the
  background and can hitch briefly. They are cached on the SD card.
- **Not supported:** online play, title updates. DLC is untested.

## Known issues

- Dips into the mid 20s in busy scenes (many characters, effects, large open areas). A higher CPU clock helps, and a
  GPU clock of 768 MHz helps the heaviest scenes.
- Brief hitches the first time an area appears (shader variants compiling).

To report a bug, turn the logs on and open an issue with them ([INSTALL.txt](docs/release/INSTALL.txt), "Reporting a
problem").

## Installing

Download the latest release from [Releases](https://github.com/16bryxn/legobatman3-nx/releases).
[docs/release/INSTALL.txt](docs/release/INSTALL.txt) has every step: the SD card layout, making the shaders from your
own game on a PC, the forwarder and the CPU cores.

## Building, continuing and improving it

[docs/CONTINUING.md](docs/CONTINUING.md) is the place to start: the repository map, the build order, how each change
was tested, and the open work in order (the busy-scene dips, native Switch button prompts, shipping the shader
variants ahead of time). [docs/lb3-notes.md](docs/lb3-notes.md) is this port's full running record, with every
finding, its evidence and its fix. [docs/building.md](docs/building.md) is the base's build guide: the steps are the
same.

## Documentation

| Page | What it is |
| --- | --- |
| [docs/CONTINUING.md](docs/CONTINUING.md) | **This port:** where it stands, building, testing, the open work |
| [docs/lb3-notes.md](docs/lb3-notes.md) | **This port:** the running record of every build, run, finding and decision |
| [docs/notes.md](docs/notes.md), [docs/findings.md](docs/findings.md) | **legomovie-nx's** record and findings, kept as the worked example this port followed |
| [docs/provenance.md](docs/provenance.md) | Where every file not written here came from, and the references' licences |
| [docs/release/](docs/release/) | **This port:** the release README and INSTALL |
| [docs/README.md](docs/README.md) | The base's index: where to start for each task, and what each page is |
| [docs/building.md](docs/building.md) | Building, code generation, the shaders, the Switch builds, PGO, tests |
| [docs/hand-and-machine-optimising-guide.md](docs/hand-and-machine-optimising-guide.md) | Machine copies and hand-written natives of hot functions, with the guard that checks them |
| [docs/ultimate-fixes.md](docs/ultimate-fixes.md) | Every fix the base took, with its source, evidence, tests and switch |
| [docs/off-by-default.md](docs/off-by-default.md) | The switches that are off by default, and why |

## Credits

- **legomovie-nx**, the same author's port of The LEGO Movie Videogame: this port was cloned from it.
- **ChanseyIsTheBest**: the Switch ports and renut_nx_ultimate_base, which legomovie-nx was cut from.
- **ReXGlue SDK** by Tom Clay, with portions from **Xenia** (Ben Vanik and the Xenia contributors): the recompiler and
  the Xbox 360 runtime (BSD-3-Clause).
- **reNut** by masterspike52: the Direct3D-level renderer. **XenosRecomp** by hedge-dev and contributors: the shader
  translator (MIT).
- **nfsmw-nx** by StevensND (the SDK's Switch layer, the profiling and PGO method), **NFSMW Recompiled** by
  madelrandel-blip, **masseffect-nx** by NebadasSwifty, **NetherSX2_nx** by NaGaa95 (the four-core layout, MIT), and
  every port whose fixes the base carries (THIRD_PARTY_NOTICES.md, docs/ultimate-fixes.md).
- The other LEGO ports, read for their ideas, with nothing of their code copied (their licences do not allow it):
  **lego-lord-of-the-rings-nx** by g-brrzzn (the method of finding every shader in the TT archives; the heap copy on
  the CPU, written anew here), **lswtcs-nx** (LEGO Star Wars: The Complete Saga) and **legobatman-recomp** by surblazer.
  **recomp-playbook** by g-brrzzn (MIT). docs/provenance.md lists what each informed.
- plume, uam, deko3d and libnx (switchbrew, devkitPro), devkitA64, Dear ImGui, LZ4, ZXC, FFmpeg and libmspack (LGPL-2.1),
  fmt, spdlog, xxHash, toml++, glslang, SPIRV-Tools, SPIRV-Cross, zstd and the other libraries in
  [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Legal

No affiliation with Microsoft, Nintendo, Warner Bros. Games, TT Games, DC or the LEGO Group. LEGO, LEGO Batman 3:
Beyond Gotham, Batman and the DC characters are trademarks of their owners. This repository contains no game files and
no code generated from a game. Users must provide their own legally obtained copy, and everything made from it
(`app/generated/`, the shaders) is made on their own computer. Running homebrew requires custom firmware, which
violates Nintendo's terms of service and can get a console banned: your call.

Source code is provided under the GPL-3.0 License (see [LICENSE](LICENSE)), like the ports it builds on. The SDK keeps
its BSD-3-Clause license (see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).

Made with help from Claude (Anthropic).
