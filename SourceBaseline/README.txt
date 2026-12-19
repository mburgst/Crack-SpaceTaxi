SPACE TAXI - ORIGINAL SOURCE BASELINE

Build: run Build.cmd from this directory.
It assembles SpaceTaxi.asm and all text assembly includes with 64tass 1.60.3243,
then creates build/SpaceTaxi-original-baseline-dali.prg with Dali 0.3.5.
Build.cmd /nopack produces only the unpacked PRG.

Run: run RunVICE.cmd. On first run it copies the original disk byte for byte
to build/SpaceTaxi-original-run.d64. It keeps that working copy on later runs
so game score saves can persist while the root original remains preserved.
It opens PAL VICE 3.10, attaches this working disk to drive 8, and autostarts
the Dali-packed PRG.
The original menu uses joystick port 2: fire begins; up shows scores; down
shows instructions. The emulator launcher uses VICE default settings.

THIS IS A DISK-DEPENDENT BASELINE, NOT THE FINAL DISK-FREE ONEFILE.
The original main core, end sequence, character set, common sprites,
instructions, title, voice player/sample data, and music are resident.
Levels, optional sprite sets, demos, and score loading/saving still use
the original disk routines. Keep the working game disk mounted.
No trainers or game-data cleanup have been implemented.

All embedded game data comes only from the local D64/ original PRGs.
There are no incbin or binary imports: every asset is expressed as assembly
data; the main core is Regenerator assembly with analysis labels/comments.
Legacy/ and third-party crack data are not used.
evidence/provenance.json confirms that all nine resident component payloads
in the rebuilt unpacked PRG match their original bytes exactly.

Startup: BASIC SYS 2064 enters a small new launcher at $0810. It performs
the original raster helper at $4033, original KERNAL/keyboard setup and score
loading, then enters the original resident-assets title path at $5EBC.
The skipped startup asset-loading/drive-validation result is initialized to
zero in $11. The original core code and component payloads are unchanged.

Outputs:
  build/SpaceTaxi-original-baseline.prg       51,200 bytes ($0801-$CFFE)
  build/SpaceTaxi-original-baseline-dali.prg  21,044 bytes
  build/SpaceTaxi.labels                     VICE labels
  build/SpaceTaxi.listing                    source plus emitted bytes
  build/SpaceTaxi.map                        memory layout

Dali options: --sfx 2064 --01 55 --cli. Its normal depacker is used.
Tool paths can be overridden by SPACETAXI_64TASS, SPACETAXI_DALI,
and SPACETAXI_VICE environment variables. No global settings are saved.

Native smoke evidence (PAL VICE 3.10, original disk mounted):
  evidence/unpacked-title.png: original title/menu displayed.
  evidence/unpacked-attract-level.png: original Lasers attract/demo level
    was loaded from disk and displayed with taxi, passenger, and HUD.
  evidence/packed-title.png: Dali-packed output reached the title/menu.
  evidence/packed-attract-level.png: Dali-packed output also loaded and
    displayed the original Lasers attract level (first update boundary).
These are startup and one original attract-level checks; they do not qualify
all levels, gameplay, timing, saves, hardware behavior, or a disk-free game.
Checkpoint command files and VICE logs remain beside the screenshots.

