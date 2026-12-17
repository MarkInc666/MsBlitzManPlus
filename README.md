# Ms BlitzMan — Python preview 0.13
Original game by Mark Incitti. Amiga Blitz Basic II, PC Blitz Basic (2000), Python/Pygame (2026). Original code and assets retained.

Windows: extract and double-click run.bat. The first setup requires Python and internet to install pygame-ce. Alternatively install requirements.txt and run main.py.

Title: F1 starting board (1–25 initially, more unlocked by reaching them); F2 keyboard/joystick; F3 five skill levels; F4 or Enter start; F5 help; F6 animated credits. High score and menu options saved in settings.json. During play: arrows or joystick, Space or fire to zoom, P pause, L toggle line pause, F5 skip, F11 fullscreen, Escape menu. Game Over holds for five seconds, then opens initials entry or returns to title.

Map editor: run_editor.bat or python map_editor.py. Original board navigation, tile/dot/pill painting, wall joining, cage/border/dot fill, undo, numbered copy/paste buffers and palette editing. Ctrl+S writes assets/MAPS/tempmaps.bin and assets/IMAGES/temppal.bmp. Back up original files before manually replacing allmaps.bin and palette.bmp. Escape quits without exporting further changes.

0.6 restores menu choices, skill selection, joystick input, help and credits, looping ghost audio, scoring popups, zoom messages, board bonus display, pause animation and line pause, recent prize icons, original game-over graphic and an initial map editor. Original logo and prior bounce/game-over fixes retained.

Limitations: movement, ghost/prize AI, pause/credits animations and map editor wall joining are approximations, not exact translations. Original automatic attract cycle and exact sound pitch/animation timing remain unported. Pygame unavailable in the build environment; graphical/audio/controller/editor testing is required. Core simulation and syntax checks passed.


0.7: Original junction bitmask decisions for ghosts and prizes; restored nine-stage prize cycle and cage delay, edge-to-edge tunnel wrap, forward pellet detection, held direction input, capped cage timers and pixel-based ghost collisions. Movement still uses tile snapping instead of exact original subpixel arithmetic; random decision timing and animations are not exact. Run `python -m unittest -v test_game` for headless regression tests.

0.8: Sequential credits entrances, original ghost reactions and animated Ms BlitzMan entrance. Fixed 16 ms credits tick (original credits loop had no explicit delay). Credits repeat until dismissed.

0.9: Launch directly into the animated credits. After one full sequence, return to the title menu automatically. Enter, F4, Escape or F5 skips credits to the menu without starting a game. F6 from the title still opens repeating credits.

### 0.10
- Replaced game menu, credits and message lettering with a built-in 5x7 pixel font, fixed-width and fixed-height digits, no antialiasing. Original bitmap logos and score sprites are unchanged. Map editor font unchanged.

### 0.11
- Render all game pixel-font lettering in uppercase using the existing 5x7 glyphs. Map editor and original bitmap assets unchanged.

### 0.12
- Persistent top ten scores, shared across difficulty levels. Positive scores qualify while the table has room; once full, a score must beat tenth place. Equal scores retain their existing order. Old single high score is migrated under `...`.
- At game over, qualifying players enter three characters (A-Z, 0-9, period). Up/down cycles, left moves back, right or Enter moves forward, Enter on the third character saves. The score table then appears. Other games retain Enter-to-menu behavior.
- Startup credits lead to the main menu; after 15 seconds of inactivity the menu cycles through credits, high scores (10 seconds), then the menu. F7 opens scores; F6 opens credits. Enter or Escape returns to the menu from either screen. Help is excluded from automatic cycling.
- Retain settings.json when upgrading to preserve previous scores and options. All game text retains the uppercase bitmap font. Keyboard initials entry only in this release. Graphical testing requires Pygame.

### 0.13
- Game Over remains visible for five seconds, with gameplay/menu keys ignored during the hold. Then qualifying scores open initials entry; other scores return automatically to the main menu. Window close and fullscreen remain available.
