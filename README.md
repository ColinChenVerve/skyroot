# Skyroot

Skyroot was created by a middle schooler.

Explore floating islands in either direction and collect gold stars. The flag shows your current distance from the start outdoors and your best distance indoors. Falling brings you back to your last island. Progress lasts for this run. Starting a new world or quitting resets your gear, gold and quests.

## Play on macOS

If you already have the game folder, double-click `play.command` in Finder. To get a fresh copy using Git, open Terminal and run

```sh
git clone https://github.com/jasperjajachen/skyroot.git
cd skyroot
./play.command
```

The launcher uses Python 3 and sets up pygame-ce in a local virtual environment on the first run. Once installed, the game runs offline. To run the Python file directly, use `.venv/bin/python main.py` from this folder.

Choose **Start**, **Difficulty** or **Inventory** with the mouse or W/S and Enter. Use A/D or the arrows on the difficulty row to change modes. Normal gives 1.25 seconds of protection after a hit. Easy gives 2 seconds and doubles damage against enemies. Hard gives 0.8 seconds. To revisit the title during a run, pause and press **N**. Choose **Resume** to continue.

Open **Inventory** with **Tab** or **B** during play. Combat pauses while you choose gear. Click an unlocked item or select it with W/S and press Enter to equip or remove it. You can equip the hammer, helmet and gauntlets together. The gold banner after a boss victory shows the new item. Press Tab during the banner to open inventory with it selected.

Music follows exploration, snow, the inn, boss fights, and the castle/volcano. Ambient birds, wind, fire, and cave sounds change with the location. Press **M** anywhere, including menus, to mute or restore all music, ambience, and effects. Pausing or opening an overlay lowers the background volume. The game still works without an audio device.

Imported audio is stored locally in `assets/audio`; playback needs no network or Unity installation. `assets/audio/SOURCES.json` records each source asset and its conversion settings. Menu actions, purchases, equipment changes, healing, travel, checkpoints, and boss victories now have dedicated cues, with hammer, parry, ice, lava, and collapsing-bridge accents.

| Key | Action |
| --- | --- |
| A / D or left / right | Move |
| Space | Jump. Hold for more height and tap again for an air jump |
| S + Space in the air | Slam down, sending shockwaves both ways when you land |
| L | Parry an incoming attack and counter automatically |
| Hold J and release | Launch a crescent wave once the charge bar fills |
| K during a dash | Fire a three-shot spread |
| Double-tap A, D, left or right | Dash in that direction |
| E or Enter | Enter a building or portal, interact, confirm a purchase, or claim a quest |
| T | Open instant travel. In a shop, talk to the merchant again |
| 1 through 9 and 0 | Teleport directly to a landmark |
| H | Drink a healing potion |
| W/S or up/down | Select a menu row or aim vertically during play |
| Esc in a menu | Close the shop or board |
| J or right click | Slash |
| K or left click | Draw the blaster and fire. Hold for automatic fire |
| W or I + J | Rising slash that lifts you into the air |
| S + J in midair | Dive and bounce off a target or enemy |
| J during a dash | Thrust forward |
| Tap J after three sword hits | Trap one nearby enemy with Super Slash. Keep tapping to strike again |
| K or left click after two sword hits | Fire a piercing round |
| Esc or P | Pause or resume |
| Tab or B | Open or close inventory |
| N while paused | Return to title with the current run intact |
| M | Toggle sound |
| R while paused | Start a new world |
| Command + Q | Quit |

## Combos and aiming

Land three sword hits to light all three diamonds. A miss does not advance the combo or refresh its 1.65-second timer. A swing that hits several enemies counts once. After two hits, you can still spend the combo on a piercing shot with K.

**Super Slash** — When all three diamonds light up, tap J again without holding up or down. Each new tap delivers a fast strike and holds the enemy for another 0.34 seconds. You can keep going until the enemy falls. Jump, dash, move out of reach, or stop tapping to break away. Only one enemy is trapped. Watch out for others.

Try W + J while moving toward an enemy, then S + J above it. A successful bounce restores your aerial dash, air jump and rising slash. You can also charge a wave anywhere by holding J for 0.55 seconds and releasing. The charge bar turns gold when ready.

Parry with L just before impact. A successful counter protects you, resets the dash cooldown and briefly stuns Vargos. Rimewing, the Dark Lich and the Lava Golem keep attacking through counters and Super Slash. The parry window lasts 0.22 seconds and you can parry again after 0.82 seconds.

Hold K or left click to draw the gun and fire. Aim with WASD or the arrow keys in eight directions. I also aims up. Combine horizontal and vertical directions for diagonal shots. Without input you fire straight ahead. The gun holsters after the last shot. Moving the mouse has no effect on aim.

Practice on the starting island. Stand a few steps from the bullseye and hit it three times with J. When TAP J appears, keep tapping to see the hit counter climb. The target returns three seconds after it breaks.

Tap the same direction twice within a quarter second to dash four blocks with a fading trail. The cyan meter shows when the dash is ready again. You get one dash in the air until you land or bounce off a target. For the first jump, run toward the bullseye and hold Space as you pass it.

## Slimes and birds

The starting island keeps its practice target. The first island on either side has both enemies.

- Green slimes walk across the grass, curl around the edges and hang beneath the ledge before climbing back up. Three standard blaster shots defeat a slime.
- Purple birds show a yellow exclamation mark before diving. Dash through the dive or aim up with I and hold K. Two standard shots defeat a bird.

You start with three hearts. Contact costs one heart and gives you a moment of protection. Losing the last heart restores full health and returns you to the active checkpoint. Before your first checkpoint you return to your last island, except in the Dark Castle where you return to the start. You keep your stars and defeated enemies stay gone until you start a new world.

## Instant travel and checkpoints

Press **T**, choose a destination with **W/S**, switch between the left and right routes with **A/D**, then press **E** or Enter. Esc cancels. Traveling out of an unfinished boss fight resets that encounter. Your equipment, gold and victories stay with you.

| Shortcut | Destination |
| --- | --- |
| 1 | Starting island |
| 2 | Lantern Inn at 750 m |
| 3 | Vargos gate at 1,000 m |
| 4 | Approach to the 1,050 m pass |
| 5 | Frostfall checkpoint at 1,600 m |
| 6 | Lich ascent at 1,975 m |
| 7 | Rimewing gate at 2,000 m |
| 8 | Cinder Peaks at 2,500 m |
| 9 | Lava Golem at 2,900 m |
| 0 | Approach to the Dark Castle at 3,200 m |

All ten destinations are available from the start. Press **E** at a gate to enter. The active checkpoint is marked with a flag in the travel menu. Landing on a new checkpoint island restores full hearts and sets your respawn point. Checkpoints appear every 200 m through 3,000 m in both directions. The gates at 1,000 m and 2,000 m double as checkpoints. The inn at 750 m is still open for shopping and quests. Discovered camps appear below the ten fixed shortcuts in the travel menu. Falls still return you to the last island, and arena defeats return you to the gate. Checkpoints last for the current run.

## The Lantern Inn and Sunken Temple

Travel left or right. Each floating star gives you one gold. Your balance appears briefly on pickup and stays visible in the shops and at the quest board. Spending gold does not reduce your quest progress. Upgrades last for the current run.

At **750 m** stand in front of the Lantern Inn and press E. Walk to a merchant or the quest board and press E again. W/S selects a row, E confirms it and Esc closes it. At the merchants, T cycles through advice. To leave, walk to the door on the left and press E.

- **Mira** sells potions for 4 gold and the Tide Shield for 12. H heals up to two hearts. The shield automatically takes three hits before breaking. Spend 22 gold per extra heart, up to five hearts.
- **The quest board** tracks stars, slimes, birds, your inn visit and Vargos from the start of your run. Claim each completed job once. You can return after defeating the boss.
- **Bram** sells the Copper Saber for 14 gold and the Sun Blade for 32. Purchases equip immediately. The swords increase damage from 3 to 5 or 8 and extend your reach. Bram also offers a 38-gold blaster upgrade that adds one damage to each shot. Open inventory to check your equipped weapon, shield hits and potions.

At **1,000 m** press E by the glowing portal to face **Vargos** (1,200 HP), an armored knight with a giant sledgehammer. Watch him raise the hammer, then parry the strike or jump over the shockwaves. At **600 HP** Vargos breaks free, jumps back and enters rage. His orange shockwaves move faster. Each leaping slam leads into a sweeping strike, so watch for the second windup. Super Slash still deals damage during the combo. Parry to interrupt it or wait for his recovery to trap him again. Defeat sends you back to the gate with full hearts for a retry. Victory awards **60 gold** and **Vargos’ Hammer**. The hammer deals 12 base damage with extended reach. Removing it brings back your best sword. Both routes share quest progress and boss completion.

## Frostfall Ridge

Keep traveling past the temple in either direction. At **1,050 m**, a mountain sweeps across the foreground and reveals the snowy ridge. The pass is safe to stop on. Cross back toward the start to return to the valley. You can explore the ridge before defeating Vargos.

- Ice spitters track you, then lock their aim shortly before firing. Jump or dash after they take aim.
- Yetis wind up and leap toward you. Jump over the two ice shards they send across the ground on landing.

At **1,975 m**, climb the three snowy terraces guarded by armored Liches. When they raise their blades, jump or parry the rush.

At **2,000 m**, stand in the Dragon Gate and press **E** to challenge **Rimewing** (1,800 HP). Fire at the dragon in flight and close in for sword combos when it lands. Watch for the glow in its mouth before the ice breath. Move away from the dotted lines before the icicles drop. A dashed line across the floor warns of a low swoop. Glowing ice circles with purple crystals mark where Rimewing summons Liches. Parry when a Lich rushes, or take it out with your sword or gun. At **900 HP**, Rimewing attacks faster and can summon two guards at once.

After each swoop, Rimewing calls down two volleys of **sky lasers**, increasing to three at half health. The pink lines lock onto your position while the ice seals charge. Step into a gap and stay there until the blue beams fade. Each new volley aims again. Jumping alone cannot clear a beam. A timed parry protects you and deals counter damage without interrupting the attack.

If you lose, you return to the gate with full hearts. Press E to retry. Victory awards **100 gold** and **Rimewing’s Fury**, a horned Lich helmet that adds two hearts beyond your normal maximum. Once Rimewing falls, extra Liches join the snow patrols between 2,000 and 2,500 m. Both directions share the same dragon victory. Snowy islands continue up to the volcanic pass.

## Cinder Peaks

At **2,500 m** a wall of volcanic rock crosses the foreground and reveals an erupting volcano and floating basalt islands. Press **8** to travel directly there. After defeating Rimewing, a **480 HP Dark Lich** guards this wider island. Watch the purple bar above its horns. It can leap to neighboring islands to pursue you. Parries and diving attacks damage it without instantly defeating it. Defeating it awards 35 gold once per run across both routes. Cross back toward the start to return to the snow. The nearest checkpoints are at 2,400 m and 2,600 m.

- **Fire skeletons** raise a burning blade before a long slash. Jump clear or parry as the blade comes down.
- **Fire sprites** hover above the islands. A bright ring marks when they lock their aim. Move away before they fire a pair of fireballs, or aim up and shoot them.

### Lava Golem

At **2,900 m** on either route, a **1,000 HP Lava Golem** wakes up when you land on its island. Press **9** to go straight there. The fight happens outdoors, so you can also keep moving past it.

- When both fists go up, jump over the slam and the two waves of fire, or press L just before impact to parry.
- Move between the marked vents before the lava erupts. Parries and Super Slash deal damage, but the golem cannot be stunned or trapped. At half health it marks up to five vents and attacks faster.

Victory gives **50 gold** and **Lava Gauntlets** once per run across both routes. Equip them in the inventory to add 4 damage to melee strikes and Super Slash. A regular swing with Vargos’ Hammer and both gauntlets deals 16 base damage. If you leave the island before winning, the golem resets. Losing all hearts follows the normal outdoor checkpoint rules.

[Watch the Lava Golem fight](LavaGolem.mp4).

## Dark Castle

Press **0** and walk away from the starting island. At **3,200 m**, crooked purple towers sweep across the screen and reveal the moonlit castle. The castle islands are at least 160 pixels wide, with extra room on both sides of each bridge. There are **no checkpoints** here. Losing your last heart sends you back to your active checkpoint, or to the starting island if you have none.

- **Dark Liches** have 96 HP. They can leap to either neighboring island to chase you.
- **Shield Liches** have 112 HP and can also leap. Their gold and blue shields absorb one hit. Break the shield with a shot before closing in for a sword combo.
- **Mace Liches** have 144 HP and appear beyond 3,270 m. When the mace rises, jump or dash behind them to avoid the smash. All three castle guards take reduced damage from attacks that instantly defeat ordinary enemies.
- Starting at **3,500 m**, a wooden bridge appears every **100 m**. Each bridge has a **40% chance** to break each time you step onto it from a bank. When the planks shake, jump within 0.65 seconds. A broken bridge stays down on that route for the rest of the run. To cross the gap, take a running jump from the edge and tap Space again near the top of your jump.
- From **3,600 m** onward, a **600 HP Corrupt Bot** guards each far bank. It can chase you across any number of nearby castle islands, even over broken bridges. Watch for its knees to bend before takeoff.

### Fighting a Corrupt Bot

The cannon tracks your movement for 0.38 seconds. When the dotted line turns gold, the bot has locked its aim. Jump or dash out of the line before it fires **six piercing bolts**, spaced 0.075 seconds apart. All six hits cost **four hearts** without shields. Three hits cost two hearts. A fresh three-heart character can be defeated by four hits, so jump as the line turns gold. Each bolt matches your charged shot at 610 pixels per second. It passes through you once and stops at solid terrain.

The jetpack boosts the bot over gaps. The blue bar shows its 105-point shield. It absorbs 35% of incoming damage until it shatters, then all damage goes to health. The six red segments each represent 100 HP. Gold lights beneath the bar count down the rounds in a burst. The bar pulses at one-quarter health. While you retreat across gaps, the bot prioritizes catching up. Up close, its chainblade turns red and revs for 0.6 seconds. Dash behind it or parry the sweep with **L**.

At zero HP the bot stops attacking immediately. Its turbines sputter, the core overloads and the armor flies apart. The explosion is harmless. Bolts already in the air keep moving.

[Watch the Corrupt Bot fight and destruction sequence](CoreBreak.mp4).

[Watch a Corrupt Bot chase across the bridge](BotPursuit.mp4).

[Watch the castle entrance and bridge collapse](DarkCastle.mp4) or [see the Mace Lich and Corrupt Bot fights](CastleGuards.mp4).

## Working on the game

- `world.py` handles terrain generation, movement, collisions, and collectibles. Movement constants are at the top. One terrain block is 16 pixels.
- `adventure.py` defines quest rewards, equipment, and the knight fight. `knight.py` draws the animated armor and hammer. `places.py` draws landmarks and their menus.
- `enemies.py` controls patrols, dives, and enemy contact.
- `frost.py` handles ice spitters, yetis, ice shards, and Rimewing. `winter.py` draws the mountain pass, snow, wildlife, and dragon arena.
- `cinder.py` controls fire skeletons, fire sprites, and their projectiles. `volcano.py` draws Cinder Peaks.
- `keep.py` controls the castle guards and bridges. `castle.py` draws the towers, islands, shields and falling planks.
- `combat.py` handles attacks, projectiles, and practice targets.
- `menus.py` draws the title, inventory and reward banners and handles menu input.
- `main.py` handles input, sound, particles, and the game loop.
- `art.py`, `scenery.py`, and `interface.py` draw the sprites, background, and menus.

Run `.venv/bin/python -m unittest -v` to test the game logic without opening a window. The tests cover repeated running jumps in both directions, returning to previously generated terrain, respawning, variable jump height, jumping just after leaving an edge, dash timing, directional aim, hit combos, upgrades, parries, the inn, both boss encounters, and crossing the pass in both directions.

## License

Copyright © 2026 jasperjajachen. All rights reserved. See [LICENSE](LICENSE).
