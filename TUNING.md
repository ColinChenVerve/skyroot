# Skyroot browser and desktop tuning

Based on Jasper's original commit f4867da. The game's art, balance, movement timings, bosses and license are unchanged.

## Audit findings

- A charged blade or buffered attack could carry through the travel or shop menu. Those menus now cancel pending attacks like the inventory does. The simulation still advances notification timers while browsing.
- Fitting a 16 by 9 viewport inside a very thin window could round a dimension down to zero. The viewport now has a one-pixel minimum and menu input ignores clicks outside it.
- Inventory could consume focus-loss events before the pause handler. Losing focus during a run now pauses even with inventory open.
- Drawing to a full window no longer needs a background clear. At native resolution the renderer blits directly. Empty particle frames skip list reconstruction.
- The browser yields to animation frames and keeps the original 120 Hz simulation step. Desktop retains its 60 FPS limit.

## Verification

Run `python -m unittest discover` after installing requirements.txt. The original 65 tests passed before changes. Two new regression tests cover pending combat input and thin windows. The desktop smoke test used dummy SDL video and audio. Chromium testing covered startup and movement in Kiddoer's iframe. The full boss sequence was not manually replayed.

## Packaging

Kiddoer serves the launcher and skyroot.tar.gz from public/games/skyroot. The archive contains LICENSE and runtime Python modules under assets/. Exclude tests, virtual environments and the four demonstration videos. The launcher uses the same pygbag 0.9.3 runtime as Mooncraft. It downloads pygame-ce 2.5.7 for WebAssembly, while desktop uses the pinned 2.5.8. A network connection and keyboard are required for the browser edition. Progress is session-only.
