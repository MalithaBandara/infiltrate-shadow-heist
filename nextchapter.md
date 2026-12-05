# Chapter 2 planning notes

Running notes for the next chapter (levels 13+). Updated as decisions are made.
Last updated: 2026-11-15.

## Decided

- **Setting: an abandoned city.** The town around the compound from the intro, evacuated and
  sealed off after the night the Copier fired, five years ago.
- **The prisoner is a copy of the player, made by the Copier** (owner's intended story). Chapter 1
  never says so outright; it only hints ("something about him feels familiar", and he is drawn
  with the player's own animation).
- **The town is full of echoes.** The flash did not only copy the player: silhouettes of residents
  loop their last minutes from five years ago. They reuse level 9's replay system as patrols with
  a fixed, readable pattern.
- **The chapter's question:** the player's copy is the only one that ever woke up. Why?
- **The game stays a linear left-to-right side-scroller**, so the setting must read as a journey
  in one direction.
- **Chapter structure (owner, 2026-11-14):**
  1. About two levels escorting the copy into the abandoned city, ending by leaving him in a
     safe place.
  2. Rooftop levels, alone, to reach the hospital for medical supplies.
  3. Several levels inside the hospital.
- **Sparking electrical wires replace lasers** as the chapter's timed hazard.

- **Escort mechanics for the quarantine line (owner, 2026-11-14):**
  1. **Patrol drones** fly left and right overhead, nothing more complex (no charging docks).
     Roofed structures hide you and the copy: wait under cover until the drone has passed, then
     climb the building and go.
  2. **Stop command:** stand near the copy and press interact to make him stop (and go again).
     This replaces the earlier "gated shelters" proposal.
  3. **Portholes:** low openings only the player fits through, leading behind guards, where
     access cards are taken from them.
  4. **Card doors:** buildings block the road with a door that needs an access card. The player
     goes over the roof, gets the card on the far side and opens the door; the copy cannot
     climb, so he goes through the building. The door has a roof over it where he waits out of
     the drones' sight (read from "the prisoner cant stay under before the door" as "can" -
     still to confirm).
  5. **Noise lure:** a sound source the player sets off to pull a guard off his post. The owner's
     version (2026-11-14): throw a stone at a parked car, the glass breaks and the alarm goes off.
  6. **Building interiors are shown** as cutaways while he walks through.
  7. **New animations, to be seen ("we'll see"):** climbing down, and crawling for the portholes.
  - Details still open: taking a card = interact from behind within 52, like switching off a
    rover; doors open from either side; interact priority when the copy and a lever are both in
    reach; a visible sign that he is holding (the demo uses two amber bars over his head); his
    checkpoint rule ("held still and unseen") now triggers when the player parks him under cover.
  - In a side view a lured guard is still on the road, so the lure has to end with him off it.
    The demo puts the loudspeaker on a hoist and lifts him away (level 12's trick); another way
    is a guard who steps into a hut on the back plane. Not decided.
  - Offered, not chosen: a canopy cart the player pushes with the copy walking under it.

## Proposed, not yet confirmed

**Level outline (12 levels, fitted to the decided structure):**
- 13-14: escort the copy through the perimeter and the outskirts to a safe house.
  - 13, the quarantine line: the sealed zone's edge - fence, a gatehouse and a checkpoint office
    on the road in, living guards, a rover and patrol drones, all facing outwards. No echoes yet.
  - 14, the outskirts: past the fence, no guards. Dead streets, abandoned cars, shopfronts, the
    first echoes. Ends at the safe house (suggested: a corner shop or garage with a basement, so
    level 23 can come up underneath it).

**Sketch plan, level 13 "The Quarantine Line" (revised 2026-11-14 for the decided mechanics; the
layout itself is still a proposal).** Escort. This is the plan the demo shows, with a numbered
solution.
1. Road in: quiet start, warning signs. No threat.
2. Gatehouse (teaches card door, roof route, porthole, card, lure):
   - Leave the copy under the porch; the card door stops him and the roof hides him from the
     drone.
   - Wait for the drone, climb the crate and the roof (crate 60 + a 90 mantle to a 150 roof),
     drop behind a crate stack on the far side.
   - Crawl through a concrete pipe (the porthole): hidden from the drone and from the guard, who
     faces away down the road.
   - Take the card from behind him, switch on the loudspeaker, and when he walks onto the hoist
     to check it, raise the hoist. He is off the road.
   - Go back, open the card door from inside; the copy walks through the gatehouse.
3. Drone yard (teaches the stop command): three shelters, two drones whose patrols overlap at
   the last one. Stop him under each roof, release him when the drones turn away.
4. Checkpoint office (combines them): park him under the porch, cross the roof between drone
   passes, crawl under a jammed shutter (second porthole), switch off the rover inside from
   behind, take the card from a guard asleep at the desk, open the card door, then raise the
   shutter and the boom from the wall switch.
5. Wash tunnel: decontamination sprays = steam jets with their lamp tell. Hold him before the
   tunnel, shut the valve, release him.
6. Inner wall: a goods hoist carries both over. Ends looking at the dark city; one echo far off.
- Optional objective idea: never seen by a drone.
- Story point: every guard, camera and drone faces outwards. They keep people out.
- Not checked yet: drone speed (demo: 60 u/s) against his 110 walk and the shelter gaps (180 and
  190 units), reaction windows, soft-locks (e.g. raising the hoist before he is on it), and
  whether the copy's footsteps are heard. Buildings are 150 high so a player on the roof (head
  at world y ~194) and the drone (y 158) both stay on a phone screen.
- Superseded: the first sketch (outer fence with a truck and gate lever, floodlight sweeps, a
  booth guard) and the first art line-up, which had two guards on open ground and no solution
  (owner: "how do you get past that guard?").

**Level 13 draft art and demo (2026-11-14, not reviewed yet).** In `art/chapter2/level13/`,
procedural (Pillow); nothing is loaded by the game.
- Generate with `python tools/art/gen_level13_layout.py` (layout, new props, demo page);
  `tools/art/gen_level13_draft.py` holds the two background layers and the first props.
- `bg13_far.png` (2172x724, tileable, 0.2x): night sky, moon, dead skyline with no lights, pylons.
- `bg13_mid.png` (2172x724, tileable, transparent, 0.5x): the first midground layer - razor-wire
  fence line, floodlight masts, watchtower, portacabins, dead trees, fog.
- New foreground props, power-of-two, stretch-to-box: `road13`, `boom_post13`, `boom_arm13`,
  `barrier13`, `mast13`, `sign13`, `washframe13`, `wall13`, `gatehouse13` and `office13`
  (cutaway buildings with porch, card door and interior), `pipe13`, `canopy13`, `drone13`,
  `speaker13`, `swbox13`.
- **Drone, final look (owner approved 2026-11-14: "good"):** a simple pure-black side view -
  rounded body with a dome on top, two arms with a motor pod each, two splayed legs with a foot
  each, and the camera as a half-sphere dome set straight into the underside (no collar, no
  holes, no lens detail; earlier tries with a lens hole "looked like a flower"). The cone starts
  at the bottom of the dome. `drone13.png` is the body only; `drone13_blade.png` is one rotor
  seen edge-on, placed at (12, 3) and (60, 3) in the body's 72x32 box and spun by scaling its
  width between 1 and ~0.12, the two rotors out of step. `drone13_anim.gif` shows it.
- **Crawl animation, draft 3 (owner asked 2026-11-14):** `art/chapter2/crawl_draft/`, made by
  `python tools/art/gen_crawl_draft.py`. 36 frames at 256x160, 30 fps, a 1.2 s loop on hands and
  knees, moving 60 px/s in frame pixels (about 24 world units a second).
  - Draft 1 (limbs drawn as smooth shapes) **rejected by the owner 2026-11-15**: "not realistic.
    it looks like an alien".
  - Draft 2 (cut-out puppet of his own frames) **rejected by the owner 2026-11-15**: "still its
    not realistic enough. it looks like a beast". My reading of why: head hung low with the
    jacket collar jutting under the chin like a muzzle, no visible neck, a bulky humped body,
    hands like hooves.
  - Draft 3 keeps the puppet (head, jacket, thigh from `idle/0001`; arm, shin and boot from
    `push/0001`; only the flat hand is drawn) and changes the posture: head held up on a visible
    neck, collar removed, slimmer flat back without the hanging arm's bulge, thin flat hands,
    longer stride so the limbs separate. Toes tucked under; planted hands and knees do not
    slide. Not reviewed by the owner yet.
  - The figure is about 44 world units tall, so it fits a hole lower than the 56 of a crouch.
  - It is still a puppet: the pieces turn but do not deform. The route that matches the other
    clips exactly is a `crawl.mp4` from the tool that made `crouchwalk.mp4`, run through the
    usual prep script.
  - Not in the game: no frames in `art/frames/player`, no atlas, no state in `Player`.
- **Art direction for props (owner, 2026-11-15):** "I need more realistic assets inspired by
  real world objects not just generic cartoonish art ... like 75% of the details of a real thing
  to make it convinvingly realistic without making the assets too complicated. as an example look
  at the truck assets used in level 1". What `truck.png` does, and the rule from now on: a pure
  black silhouette of a real, nameable object at true scale (50 units = 1 m); the detail is in
  an accurate outline (mirror bracket, tarp, chassis parts, tyre tread) and in real see-through
  gaps, not in coloured or lighter inner drawing. Helpers for this are in `tools/art/realdraw.py`.
  - Redrawn to that rule on 2026-11-15, not reviewed yet: the car (below) and every level 15
    prop - `acunit15` (packaged rooftop unit on sleepers), `watertank15` (wooden stave tank on a
    steel frame, caged ladder), `antenna15` (cell-site lattice mast with panel antennas and
    microwave drums), `vent_turbine15`, `vent_fan15`, `vent_pipe15`, `bridge15` (scaffold lattice
    beams, boards, guard rail), `windsock15`, `crane15` (hammerhead tower crane: ballast slabs,
    slew ring, cab in the tower head, trolley and hook block), `derrick15` (stiff-leg derrick),
    `billboard15` (derelict billboard with blown panels; two cables hang where lamps were),
    `gondola15` (cleaning cradle), `cradlecrane15` (pedestal building-maintenance unit),
    `cablemast15`, `helicopter15` (Eurocopter EC135 at true size, 592x176 units),
    `roofdoor15`/`stairhead15` (stair bulkhead), `hospitalsign15`.
  - They are drawn from dimensions I know, not traced from photographs.
  - Exceptions kept on purpose: door leaves, the glass panes and the red cross have a tone, so
    they read. A few hairline cuts mark louvres and shut lines.
  - Level 13's own props (gatehouse, office, pipe, canopy and so on) are still in the older
    flat style and have not been redrawn.
- **Car alarm lure art (owner asked 2026-11-14):** a stone breaks a car window and the alarm
  goes off. Made by `python tools/art/gen_car_alarm.py`: `car13.png` (black saloon, windows cut
  out; since 2026-11-15 a Mercedes W124 saloon at true size, 237x72 units, drawn from its
  published dimensions, with seats, head restraints, steering wheel and mirror seen through
  the glass and a 15-hole rim; earlier 190x66 and generic; owner 2026-11-14: detailed and realistic, every part joined - wheels sit
  in the body with only a thin arch line, spoked rims, no panel cut loose by its seams), `car13_glass.png` and `car13_glass_broken.png` (pane overlays),
  `car13_lights.png` (lamps lit, flashed for the alarm), `stone13.png`, and `car13_alarm.gif`
  for review. In the gif the stone arcs in, cracks flash for two frames, shards fall, then the
  lamps flash and sound arcs pulse off the roof. Not in the level 13 demo yet.
  - Open: throwing a stone is a new player action (where the stone comes from, how it is aimed,
    whether it is one fixed throw at a prompt); how long the alarm runs; and the lure still has
    to end with the guard off the copy's road.
- Reused: `fence`, `fence2`, `truck`, `barrel`, `crate`, `elevator`, `steam_nozzle_down`, lever,
  rover, guard and player frames.
- Demo: `level13_preview.html`, served by the `level13-art` entry in `.claude/launch.json`
  (http://localhost:8713/level13_preview.html). Real parallax, animated drones whose cones are
  cut by roofs, layer toggles, and the numbered solution per beat. `level13_preview.png` is the
  static version.
- The game has no midground layer yet: `GameplayScene` needs a second parallax container.
- Signs carry symbols only, so there is no text to translate.
- Style question open: this is flat procedural art; chapter 1's backgrounds are painted. The
  Figma connector's image generator could paint the two layers but costs Figma AI credits.

**Level 15 "Skyline" - the skyscraper-top level (owner asked 2026-11-15: "for one level i was
thinking doing it running on skycrapers tops ... skypcrapers with other mechanics"). Layout, name
and level number are my proposal; not reviewed yet.** Alone, no copy. A draft with art and a
demo, like level 13 - not in the game.
- The camera cannot move up or down, so every roof sits in the band a phone shows: most at the
  usual y 440, taller towers 96 or 144 above it. Height is sold by the backdrop instead: the
  towers rise from below the frame, no street is ever visible, a cloud bank lies below.
- A gap between towers is a fall (restart at the checkpoint), never wider than 70.
- Six beats, 7600 units, with a numbered solution in the demo:
  1. The run: three towers, gaps of 60-70, a 48 step, an air-conditioning unit to hop. No threat.
  2. Wind bridge: a 96 mantle onto a lift room, then a 260 scaffold bridge in a headwind (the fan
     mechanic, as wind between towers; a windsock shows it).
  3. The crane: walk a tower crane's boom over a 450 street. A drone patrols above it; the crane
     cab is the only roof, so wait under it until the drone has passed going back, then run. End
     with a hook swing (150 gap) onto a tower 96 higher than the street roofs.
  4. Glass roof: five 64 panes that crack and fall once stepped on, with 40 steel beams between
     them that stay (so a broken roof can always still be crossed). Two sparking wires hang from
     a dead rooftop sign over panes 2 and 4: 1.2 s live, 1.8 s dead, the second 1.58 s behind
     the first, which is the walk between them at 132.
  5. The cradle: a lever sends a window cleaners' cradle (a two-stop lift) up 144 to the tallest
     tower. On top, crouch behind an air-conditioning unit until the rover turns, switch it off.
  6. The line: a cable slide 690 long down to the hospital roof (helipad, a dead helicopter),
     and the roof door in.
- New here: crumbling glass with fixed beams; the **cable slide**, which is a new move and
  animation and is still only a suggestion in the parkour list; sparking wires; wind as weather.
  Everything else is chapter 1 behaviour with new art (boom walk, hook swing, lift, rover, fans).
- Art in `art/chapter2/level15/`, made by `python tools/art/gen_level15_rooftops.py` (layout,
  backdrops, demo) with the props in `tools/art/gen_level15_props.py`: `bg15_far.png`,
  `bg15_mid.png` (tileable, 2172x724) and the props listed under "Art direction for props"
  below. `level15_props_sheet.png` shows them all. Reused: the approved drone, `hook`, lever,
  rover, player frames.
- The hook the player swings from now hangs from a derrick on the next roof, not from the
  crane (a tower crane has nothing above its jib to hang a hook from).
- Demo: `level15_preview.html`, served by `level15-art` in `.claude/launch.json`
  (http://localhost:8715/level15_preview.html); `level15_preview.png` is the static version.
- Not checked yet: the hook swing's real reach (copy level 5's numbers), whether 150 is
  swingable; the drone at 90 u/s here against 60 in level 13's demo; the cable grab height (85
  above the roof); whether a rover's cone is blocked by a 48-high unit; checkpoints; a time
  target. Nothing was simulated - the numbers come from the rules in the reference section.
- Open: is a fall death or a restart of the section; does the level need a living guard or an
  echo; and whether 16-17 stay rooftops too or this is the only one.

**New parkour moves (owner wants some, 2026-11-14; suggestions, none chosen yet).** All fit the
existing buttons and the fixed-height camera:
- Ledge hang and shimmy: hang below an edge, pipe or balcony and go hand over hand. Hides the
  player from anything above (drones, roof guards). Recommended first.
- Slide: crouch while walking; passes low gaps without stopping, e.g. a closing shutter.
- Cable slide (zipline): jump into a cable like a hook; one-way, downhill, roof to roof.
- Wall kick: jump at a wall and kick off, reaching ledges up to ~150 instead of 115.
- Vault: clear a low obstacle (under ~48) without stopping.
- Balance walk: cross a beam or cable slowly; gusts reuse the wind spam-tap.
- Drop-hang: lower off an edge instead of walking off it.
- Cost: each is a new animation set (climb alone is 224 frames), so pick 2-3. The copy can do
  none of them until he is treated.

**Sketch plan, level 14 "The Outskirts" (proposed 2026-11-14).** Escort. No guards; teaches
echoes and sparking wires one at a time, then together.
1. Dead street: abandoned cars, shopfronts, silence. No threat.
2. First echo: one resident looping between a car and a front door. Safe space to watch the
   loop before walking the copy past it.
3. Downed power line: sparks across the road on a timed cycle. The breaker box is up the pole;
   the copy waits until it is off.
4. Sinkhole: the road has collapsed and he cannot jump. Push a wheeled skip into the hole to
   make it level.
5. Echo crossing: two or three echoes with overlapping loops cross the road. A level-crossing
   barrier is the hold point: keep him behind it, raise it when the loops open.
6. Safe house: a garage. Wind the roller shutter up, he walks in, shutter down. The basement
   hatch is visible (level 23). The player leaves by the fire escape to the roof; the hospital
   is on the skyline (level 15).
- Optional objective idea: never touch an echo.
- Possible story beat: an echo stutters for a moment as the copy passes it.
- Depends on open questions: what an echo does when it meets the player or the copy, and
  whether guards/echoes react to the copy at all.
- 15-17: rooftops to the hospital (cable slides, crumbling roofs, live wires, searchlights). A
  draft of 15 exists: see "Level 15 Skyline" below.
- 18-21: inside the hospital (wards full of echoes, dead lifts, generator, pharmacy).
- 22-24: after the hospital - see "After the hospital" below.

**After the hospital (proposed 2026-11-14; the owner ruled out a trip back over the same
rooftops as boring):**
- 22, the metro: taking the supplies trips an alarm and the patrols head for the safe house. The
  rooftops are too slow, so the player goes under the city: metro tunnels, stalled trains, a live
  third rail (the electricity theme at its hardest), flooded platforms.
- 23, the safe house: come up underneath it and get the copy out while the patrol searches the
  building above.
- 24, the run: treated, the copy can now jump and climb. The two leave the city together in a
  co-op finale that ends at the compound wall (chapter 3).
- Alternatives: (b) the safe house is empty - he has walked off towards the machine, and the last
  levels follow his trail through a new district; (c) the patrol takes him and the player chases
  the convoy (close to chapter 1's rescue, so weakest).

**Possible answer to "why did only he wake up?":** an echo wakes when it meets its original. He
woke because the player came near him in the shipyard; the townspeople's originals never came
back. The hospital can show it - the partner's echo loops in a ward and does not wake for the
player.

**Why medical supplies:** the copy is failing - copies do not last, and he is weakening since he
woke. This gives the errand a clock and ties into "why did only he wake up?".

**Hospital hook:** a patient file in the partner's name dated after the night of the flash - the
partner survived and was treated here.

**Sparking wires:** the laser model (`Laser.kt`) with new art - a broken cable that arcs on a
cycle. The tell must be on screen: the cable twitches and crackles before it arcs, like the steam
nozzles' status lamp. Variants: a wire dangling into a puddle electrifies the whole puddle; a
generator switch cuts a street's wires (level 6's lever curtain).

**Earlier shape, superseded by the decided structure:** forest edge, overgrown suburbs, downtown,
compound gate.

**Story beats:**
- The copy's memory stops at the flash, so he remembers what the player spent five years
  forgetting (the client, the layout, the partner's last words). He knows the way to the town.
- The client's patrols, rovers, cameras and laser fences guard the exclusion zone.
- Possible tension: the copy wants the machine switched on to get the partner back; the player
  wants it destroyed.

**New mechanics:**
- Echoes as patrols on a fixed loop (level 9's replay system).
- Floors that crumble after one crossing.
- Cable slides between rooftops.
- Generators that power a lift but also wake the cameras on that street.
- Two-body puzzles with the copy, who can now jump and climb because he is the player.

## Open questions

- Are the echoes harmless scenery, or can they raise the alarm when they see the player?
- When was the player's copy made? The intro shows the partner vanishing, not the player being
  copied. Explain it in this chapter or leave it for later?
- What happened to the partner?
- What is wrong with the copy, that he needs medical supplies?
- How does the chapter end: back at the safe house, or still in the hospital?
- Do the wires replace lasers everywhere, or do the client's laser fences remain at the perimeter?
- How many levels (12, like chapter 1)?
- Chapter title.

## Considered and set aside

- **A trip back from the hospital over the same rooftops:** boring to see the same things twice
  (owner).

- **Freighter at sea:** closed space about 300 m long; twelve left-to-right levels would keep
  doubling back through decks.
- **Freight train:** linear by nature, but passed over for the abandoned city.
- **Living city:** civilians, traffic and lit windows are a lot of new art; no link to the Copier.
- **Forest:** few believable mechanisms; kept only as the chapter's opening stage.
- **Ancient ruins:** wrong tone for a story about a machine.

---

# Reference: chapter 1 as it ships

Gathered 2026-11-14 from `.junie/guidelines.md`, the intro video and the level text. The
guidelines and the layout doc comments in `src/game/model/LevelData.kt` remain the source of
truth; this is a planning summary.

## The intro video

`intro.mp4`, 59.5s, cold launch only, black-and-white silhouettes, English narration with
subtitles in 17 languages (`src/game/model/LocalizationIntro.kt`).

| time | shot | narration |
| --- | --- | --- |
| 0-10s | Briefing room: a standing man and two seated men under a lamp, plans on the table | "Five years ago, two thieves were hired for one impossible job." |
| 10-15s | Blueprint close-up, morphing into a compound at night | "Their target was a machine no one was supposed to know existed." |
| 15-17s | Two men (one in a cap) watching the compound | |
| 17-30s | Machine room: a tall framed machine with a screen; it lights up and fires a beam at the men | "They called it the Copier." / "No one knew what it was truly capable of." / "Before they could take it, the machine came alive." / "When the light faded, one of them was gone." |
| 30-40s | One man left; the capped partner's silhouette shows on the machine's screen, then it goes dark | "The machine fell silent." / "His partner was gone." / "And for five years, he tried to forget." |
| 40-43s | "FIVE YEARS LATER" on black | |
| 43-53s | The survivor at a desk with a laptop; his phone lights up | "Five years had passed." / "He had left the past behind." / "Until something from that night found him again." |
| 53-59s | A port at night: a ship and container stacks | "The past had one final secret." / "The shipyard held the next clue." |

What the intro leaves open: who hired them, what the message on the phone was, what the Copier
did to the partner, and that the player himself was copied.

## The 12 levels

| # | name | briefing | main objective | optional objective (star 2) |
| --- | --- | --- | --- | --- |
| 1 | Night Arrival | Reach the shipyard under cover of darkness and find a way inside. | Find the Shipyard Entrance | Jump, Climb and Crouch |
| 2 | Cargo Yard | Cross the empty container yard and reach the restricted section. | Find a Way Through the Yard | Never Drop from a Hanging Crate |
| 3 | First Contact | Security is active. Avoid guards and cameras to reach the conveyor belt. | Reach the Conveyor Belt | Stay Completely Unseen |
| 4 | Moving Target | Search the moving conveyor belt for Container 17 while avoiding lasers. | Cross the Conveyor Line | Deploy a Gadget |
| 5 | The Crane Yard | Container 17 is gone. Search the crane yard for signs of where it went. | Cross the Crane Yard | Swing from a Crane Hook |
| 6 | Stolen Manifest | The records revealing Container 17's location are kept in the security building. Find a way in. | Reach the Security Building | Stay Completely Unseen |
| 7 | Service Tunnel | Avoid the heavily guarded security room through the underground service tunnel. | Reach the Security Desk | Shut Down Every Security Bot |
| 8 | Relocation | The guards moved Container 17. Follow the trail to its new location. | Track Down Container 17 | Never Touch a Hanging Crate |
| 9 | Deja Vu | The trail feels strangely familiar, as if you've done this before. | Follow the Figure Without Touching the Ground | Stay Out of the Figure's Sight |
| 10 | Below the Yard | Follow the underground tunnels in search of the person you were tracking. | Find the Prisoner in the Holding Cells | Use Each Switch Only Once |
| 11 | The Prisoner | Rescue the prisoner and escort him to safety. Something about him feels familiar. | Escort the Prisoner to the Exit | Keep the Prisoner Out of Sight |
| 12 | Final Escape | Guards are closing in. Get the prisoner out of the shipyard before it's too late. | Escort the Prisoner Out of the Shipyard | Stay Completely Unseen |

**What each level plays like:**
- 1: tutorial. Crate, three-tier truck, a hanging crate to crouch under, barrels. Every rise is 48.
  No working guard.
- 2: rain and lightning. Jumps across three static hanging crates, then moving containers; a fall
  is never fatal (rescue barrels lead back up).
- 3: first guards and cameras. A roof guard taught by crouching behind a crate, an overwatch pair
  on hung crates with torches tilted down, a sweeping beam camera, a pole camera, a timed jump
  to a hanging crate. Ends at a conveyor.
- 4: 172 m indoor conveyor running against the player (net walk 87 u/s), riding floor crates,
  crouch-slides under hanging crates, eight timed lasers, darkness vignette, no climbing, falling
  off the belt restarts. The chapter's difficulty wall: of 127 players who cleared 3 levels, 116
  failed a level right after and only 31 cleared another.
- 5: short, no guards. Barrel wall and a swing from a crane hook over a gap.
- 6: five sections. Lever-moved crate, a pit under an overwatch guard, walking a crane's boom, a
  climb gated by a sweeping gantry crate that crushes, a hanging platform with a switch that cuts
  a three-beam laser curtain, a patrolling guard who hears landings.
- 7: 120 m vent duct. Fans (headwind beaten by spam-tapping forward), timed steam jets with a
  green/amber/red lamp, patrol rovers switched off from behind. Seven manual checkpoints, a
  measured difficulty curve. Ends at the security desk.
- 8: the suspended-load yard on the ground. Push a cart as a step, climb past a sweeping crate,
  the squeeze between two loads, push an empty cart under a chain of bobbing crushers, drop a
  hook crate into the cart with a lever, a pole camera, a deck crate, a long laser course with
  rovers under a table. Ends at Container 17. The run is recorded.
- 9: the same yard in the rain, never touching the ground: hop along the loads, swing from the
  travelling hook, run the top of the table. The "figure" is the player's own level 8 run replayed
  (the bundled run if none is saved); it has a vision cone, works the carts and lever itself, and
  the level is about staying behind it.
- 10: level 7's hazards in harder combinations, plus rooms above the duct reached by shafts
  (guards in the rooms, walls passed above, guards passed below), a door, a lift, and the cell with
  a pacing figure at the end.
- 11: escort through the tunnels. Doors, colour-tagged switches, lifts, catwalks, rovers, steam.
  The player clears the way, then releases him. No tutorial.
- 12: outdoor escort along the top of a container row, 144 up. Five lifts, an overwatch guard, a
  hook swing over a shaft, a rover, a lever-cut laser curtain behind a gated course, a lever
  ferry with a cart and rover on the dock floor, moving crates, a road guard trapped by lifting
  him away on a lift. Ends at the shipyard exit with both in the trigger.

**How the story is told:** only the intro video, the one-line briefings and the objective text.
There are no in-level cutscenes or dialogue. The Copier theme lives in the mechanics: level 9's
figure is the player's own run, and the prisoner is drawn fully black with the player's own
animation frames. Nothing in chapter 1 states that he is a copy.

## Mechanics

**Scale and screen**
- 50 world units = 1 metre (level 4's wall stencils). Ground at y 440.
- Authored canvas 1040x480; a phone shows about 770 units of world width.
- The camera never moves vertically. A phone's top edge is world y ~124-130, so nothing to watch
  goes above ~150. This caps all "up": hooks, tall climbs, cameras.
- Landscape only. Controls: left/right, jump, crouch, interact, gadget tray.

**The player**
- Body 36 wide, 96 tall (crouched 56). Walk 132 u/s, crouch crawl slower.
- Jump: clears ~48.5 up, about 84 across at a run (keep gaps to ~72). Walking off an edge drops.
- Climb (mantle): a jump press against a face; the canonical ledge is 96, cap about 115. A climb
  takes 1.95s. Some climbs end crouched where there is no standing room.
- Crouch: under low loads, silent to guards.
- Swing: walk into a hook and press jump; needs level ground on the far side; reach window 75-97.
- Push/pull: grab a cart with interact, the cart is pinned to the body, facing locked.
- Wind stance: in a fan's airflow walking cannot win; spam-tapping forward does.
- Interact: levers, switches, switching off a rover from behind (within 52).

**Detection**
- Guards: 96 tall, see along the torch beam (range ~180-220), walk 35-55 u/s with pauses. They
  hear footsteps within 180 with line of sight; sound carries along a floor and down, not up.
  Overwatch guards stand on hung crates with the torch tilted 25 degrees down; directly underneath
  is hidden.
- Cameras: sweep between two angles and stop while they see the player.
- Rovers (camera bots): patrol with a forward cone (range 120, 40 degrees), hold still when they
  see the player, can be switched off from behind for good.
- The echo (level 9): a pure replay with a 230-range, 60-degree cone; it never turns or hears.
- Sight is blocked by platforms, boxes, crates, moving loads, carts, door panels and lifts. Poles
  and hooks block nothing.
- A sighting fills an alert meter (pip over the watcher: "!" for noise, a filling clock for sight);
  full means Mission Failed. One steady cone colour, no ramp.
- The prisoner is looked for but never looks; seeing him fills the same meter.

**Hazards**
- Lasers: timed or lever-cut beams, upright or slanted up to 45 degrees; only the drawn core kills.
- Steam jets: timed, full corridor height, lamp tell; contact kills.
- Crushers: loads that kill from below, falling crates, the squeeze between two loads.
- Fans: headwind zones. Conveyor: carries the player back; falling off restarts (level 4).
- Level 9 only: touching the ground fails the run.

**Mechanisms**
- Hanging crates (static, sweeping, bobbing), moving containers, a travelling hook rig.
- Hook crates with real box physics: dropped by a lever, caught by an empty cart.
- Push carts (loaded as a step, empty as a catcher).
- Levers (one-shot or re-arming), switches, roll-up doors, two-stop lifts that carry riders and
  never come down on a body, a crane boom to walk, catwalks to grab, a conveyor.

**The escort (levels 11-12)**
- He walks right at 110 once freed and stops only at a shut door, a wall, a deep lip (over 30), a
  raised lift's shaft, a live laser, or a moving lift. He never jumps, climbs or crouches.
- Steam and lasers kill him; a crushing load loses him; being seen fills the shared meter.
- The level ends only when he and the player are both in the exit.
- Checkpoints are his: taken when he is held still and unseen; a respawn restores doors, lifts,
  guards and levers.
- Design rules: the player gets ahead only by a bypass or by overtaking; he goes nowhere the
  player cannot; switches stand beside their lifts; no soft-locks from out-of-order presses.

**Stars, checkpoints, failure**
- Star 1: finish. Star 2: the optional objective. Star 3: beat the time target (clean autopilot
  run x 1.6 + tutorial reading time, rounded up to 5s; not shown on the HUD).
- Checkpoints: automatic every 250 units on fixed footing (levels 1-4, 8, 9) or manual (5, 6, 7,
  10, 11, 12). No death replays more than 45s of a clean run.
- Mission Failed offers CONTINUE (a rewarded ad, 2 per run), RETRY, MAIN MENU.

**Gadgets (bought with coins, used from the HUD tray)**
- Camera Jammer (10s), Guard Shield (absorbs one hit), Invisibility Cloak (10s), Stealth Boots
  (silent for the level), Checkpoints (respawn at the last checkpoint with no fail screen, for the
  mission), Remote Trigger (throws the nearest lever). A sixth, "Prototype", is an unused
  placeholder with no effect yet.

**Tutorials:** short prompts tied to an action, on levels 1, 3, 4, 5, 7, 8, 9, 10. Levels 2, 6,
11, 12 have none.

## Rules and limits that carry into chapter 2

- **New chapters may use new art and new mechanics.** Chapter 1's "reuse existing mechanisms and
  identical prop sizes" rule was for chapter 1 only.
- Nothing may visibly float with no structure under it.
- Every timed challenge must be judged from what is on screen, with waves at the player's walking
  pace and a measured reaction window.
- No soft-locks: test out-of-order presses and exploring alone, not just the clean run.
- Crate-drawn boxes are wider than tall.
- Every level needs a clean autopilot walkthrough test, checkpoint coverage and a time target.
- Art: black silhouettes over painted parallax backgrounds; new art is sized at 3x its drawn size
  and rounded to a power of two; detailed art is never flipped at run time (pre-mirror it).
- Player animation frames are the biggest memory cost; a new move means a new clip group loaded
  only on the levels that use it. Low-memory Android phones already crashed once on this.
- `GameplayScene.sceneMain` is near the JVM's 64KB method limit; new setup code goes into its own
  functions or files.
- The model (`src/game/model/`) must stay pure Kotlin.
- Guards on levels 6+ still collide at half height in places; rain exists as a level flag
  (`hasRain`).
- The Missions screen already shows three locked "Coming Soon" chapter cards (chapters 2-4).
- Level text and tutorials must be written in all 17 languages.

## Systems chapter 2 can build on

- **Run recording and replay** (`RunRecording.kt`, `EchoRunner`): records position, stance and
  sprite frame every 0.05s plus events, and replays it with a vision cone. This is the base for
  the town's echoes. Today it replays only the player's frames and a level 8 run; resident echoes
  would need authored recordings and their own silhouettes.
- **The prisoner** (`Prisoner.kt`): a player body driven by a rule. A copy who can jump and climb
  is new behaviour, not a setting.
- **Lasers** (`Laser.kt`): timed cycles, lever-cut groups, slanted beams - the base for sparking
  wires.
- **Steam pipes' lamp tell**, **fans**, **lifts**, **doors and switches**, **levers**, **hook
  swing**, **carts**, **box physics**, **rain**: all reusable with new art.
- **Per-level backdrops** with a brightness setting, room backdrops and wall decals.
