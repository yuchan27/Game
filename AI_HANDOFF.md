# Current technical handoff

Read [AGENTS.md](AGENTS.md) first. The game is now 《涸井騎士》, a new work built on this
codebase: world, story, vocabulary and mechanics are in
[GAME_DESIGN_V2.md](docs/GAME_DESIGN_V2.md), which overrides older world notes and the brief in
[CLAUDE.md](CLAUDE.md) where they differ. Detailed runs are in [QA_REPORT.md](docs/QA_REPORT.md).

## State on 2026-12-26

The redesign is on `main` (renamed from `wip/codex-3d-game-progress` on 2026-12-26), on top of
`07cfa8b`. Branches holding unmerged work were kept:
`safeguard/player-art-ep-before-pull` (zheyu-94) and `yuchan`.
Original art and audio are untouched; new files sit beside them. IDs, rewards, prerequisites and
the save version did not change. `config/name` stays `FirstGame` because it decides the save folder.

### Text

Every player-facing string was rewritten: `data/`, `GameState.gd`, `HUD.gd`, scenes and systems.
`test_player_text_belongs_to_the_dry_well_world` rejects retired vocabulary. Recorded voices
belong to the old script, so `AudioManager.VOICE` is empty and the files stay on disk.

### Motion and combat

- `PlayerMotionRig.gd` composites cape, legs, upper body and weapon. Art: `assets/sprites/player/motion_v3/`
  (32 facings, 33 clips). When `motion_v4/r17_motion_v4.json` exists it is used instead: bodies are
  empty-handed and `weapon/<item_id>/<action>` draws the equipped item. Weapon pages load on equip.
- Hurt: `hit`, `hit_back`, `legs/stagger`; heavy blows play `full/knockdown` then `full/getup`, and he
  may roll once he starts to rise. Drinking plays `heal`. `GameState.last_hit` carries source and weight.
- Stance: melee pressure breaks an enemy for 2.1 s. The next blade strike is an execution
  (`full/critical`, 0.92 s, untouchable) for 2.4 times damage; other weapons strike normally.
- Shots match their weapon: bolt, lead ball, arc, acid, or a mortar shell that bursts for 92 px.
  Enemy wind-ups are 0.34 s, heavy 0.62 s, boss 0.52 s; a knockdown cannot repeat within 5 s. A crowd takes turns:
  two attackers at most, starts 0.4 s apart. Letting go of a wheel loses progress slowly, and the
  road sends nobody new while it is being turned.
- Item icons come from the held models: `assets/sprites/items/drywell/icon_<id>.png`.
- Seven enemies use `assets/sprites/enemies/motion_v3/`. The boss has two pages and draws at 1.5.
- `EchoKnight.gd`: the last death kneels where it happened and returns half of that haul when beaten.
  Stored in the optional ledger key `echo`. Field flasks use the optional key `repair`.
- Loads: while carrying a contract item he cannot sprint and rolls cost 10; F sets it down.
- Pose sprites do not use physics interpolation; `WorldBackdrop` draws at `z_index` -10.
- The first expedition keeps the authored seed. Later ones vary by the saved expedition id.

### Music

`ScorePlayer.gd` (child of `AudioManager`, not an autoload) plays cues made of synchronous stems from
`assets/audio/score/`. Exploration becomes battle by moving volumes; the boss has two stages, his fall
leaves 3.2 s of silence, low life closes a low-pass filter, the village gains a layer per water stage.
Missing files fall back to the older tracks and effects through `FALLBACK_MUSIC` and `RECORDED`.

### Interface and world

`Epilogue.gd` plays after the last contract report is closed. `KnightMirror.gd` shows the equipped knight.

`UiKit.gd` owns the look; see [UI_DESIGN_SYSTEM.md](docs/UI_DESIGN_SYSTEM.md). `WorldLighting.gd` adds
ambient, lantern, object lights and cloud shadow.

## Tools

- `scripts/tools/run_qa.py` as before. Journey drivers use wall-clock limits: run them alone.
- `AssetAuditRunner.tscn` asks the running game which file every villager, enemy, weapon, icon, landmark, cue and
  effect really uses and fails on any stand-in.
- `CampaignJourneyBoot.tscn` (`--chapters 1,2,3,4,5,6 --option 0|1 --clumsy 0..1 --trace 1` plus the
  isolation arguments) finds its own way, fights, dies and tries again. Headless with `--fixed-fps 60`
  the whole campaign takes under three minutes; `--clumsy` is the share of blows it fails to dodge.
- `CampaignSweepRunner.tscn` plays every authored outing in the real scenes, headless, with
  `--quest <id> --option <0|1>`. It proves completion, not walking or balance.
- Villagers and well workers: `assets/sprites/npcs/motion_v3/` (16 facings; `idle`/`talk`, workers
  `idle`/`move`/`fear`) drawn by `VillagerBody.gd`. Portraits are 192x192 and shown at whole or half size.
  They are drawn by `source/villagers/crisp.py` at a 20 degree camera with small heads and muted, hard light:
  the user preferred the first village sprites, so keep that look.
- Blender sources: [docs/art-direction/motion_v3](docs/art-direction/motion_v3). They run on this computer with
  Python 3.11 and `pip install "bpy==4.5.*"`; `source/landmarks/iron_beast.py` reproduces its picture exactly.

## Open

1. Nobody has listened to the music yet. The score (28 tracks and ambience loops, 8 stingers, 81 effects) is
   played by CC0 sampled instruments and own synthesis; sources, MIDI and mixing notes are in
   `docs/audio/score_source/`, licences in `assets/audio/score/LICENSES.md`.
2. All six chapters are walked end to end with injected keys by `CampaignJourneyDriver.gd` at several
   skill levels. A person's sense of pacing and difficulty is still unmeasured.
3. A Windows executable needs Godot export templates; the exported pack itself runs.
