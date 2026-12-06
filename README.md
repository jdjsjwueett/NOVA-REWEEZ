# NOVA-REWEEZ

Windows Minecraft Java launcher source.

## Build with GitHub Actions
1. Replace the existing `main.py`, `requirements.txt`, and `.github/workflows/build.yml` with these files.
2. Commit changes to the `main` branch.
3. Open **Actions** → **Build NOVA-REWEEZ**.
4. Download the `NOVA-REWEEZ-Windows` artifact after the workflow succeeds.

## Local run
Requires Windows, Python 3.11+, and Java suitable for the Minecraft version:
```bash
python -m pip install -r requirements.txt
python main.py
```

## Included
- Dark NOVA-REWEEZ desktop interface.
- Stable Minecraft release catalog (snapshots excluded).
- Fabric, Forge, NeoForge, Quilt installation through `minecraft-launcher-lib` 8.x.
- Installation callbacks with progress and approximate remaining time.
- Installed profile selection and direct Java launch.
- Mods and resource-pack folder management.
- Game/version folder shortcuts.
- Performance/Balanced/Quality options.txt presets.
- GitHub Actions Windows build.

## Important
- The launcher does not bundle Minecraft or Java.
- Offline profile mode only works on servers that permit offline-mode. It does not bypass server authentication.
- Optimization presets change Minecraft options; actual FPS depends on hardware, version, mods and world.
- The in-game key-0 visual menu is a separate Fabric mod project; this repository currently builds the Windows launcher, not that in-game mod.
- Test the generated build on Windows. The GitHub Actions artifact is a folder archive; download and extract it before running the EXE.
