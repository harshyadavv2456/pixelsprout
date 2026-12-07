# Sprout buddy (`assets/buddy/buddy.js`)

An animated pixel-art mascot that lives at the bottom of every page: a grass
block with a sprout on top, like the logo. One self-contained file (pixel art
drawn in code, CSS injected, no images). It is loaded after first paint by
`pixelsprout-features.js` together with the redesign, Sprout XP and
engagement layers, so no HTML page needs to change.

## What it does

* **Lives on the page.** It walks, hops, sits, looks around, naps after 45 s
  without input (Zzz), and wakes up when you move. On desktop its eyes follow
  the cursor and it wanders toward the cursor when you hover near the bottom.
* **Physical.** Drag it and let go to throw it: gravity, wall bounces,
  squash and stretch, and it gets dizzy after a hard landing. Stroke the cursor
  back and forth over it to pet it (hearts).
* **Dresses and plays by genre.** The mode comes from `data-genre` (game and
  guide pages) or the URL folder (category pages):

| Mode | Genres (examples) | Outfit | Click |
|---|---|---|---|
| puzzle | Puzzle, Brain, Match 3, 2048, Board, Word | glasses | riddle, tap again for the answer |
| racing | Racing, Car, Bike, Driving, Flight | helmet | revs, zooms a lap across the screen, lap-time record |
| shooter | Shooting, Shooter, FPS, Sniper, War, Tanks | bandana | 5-target, 6-second target practice, best score |
| sports | Sports, Soccer, Basketball, Ball, Golf | sweatband | spawns a ball; tap it for keepy-uppies (best saved) |
| arcade | Arcade, Retro, Hypercasual, Casual, Skill | 3D glasses | score + combo multiplier, rainbow power-up, high score |
| clicker | Clicker, Idle, Money, Tycoon | top hat | coins with milestones; golden leaves at 50 coins |
| platformer | Platformer, Runner, Parkour, Stickman | cap | jump, double and triple jump flips |
| fighting | Fighting, Action, Boxing, Ninja | headband | strikes with hit combos |
| adventure | Adventure, RPG, Escape, Survival | explorer hat | digs up 1 of 8 collectibles (collection saved) |
| spooky | Horror, Zombie, Monster, Halloween | vampire cape | shivers, lights flicker, bats fly past |
| cute | Kids, Animal, Cats, Dinosaur | cat ears | hearts, meows (Dinosaur: "RAWR") |
| style | Girls, Dress-Up, Fashion, Coloring | flower crown | cycles 7 leaf colour looks (saved) |
| builder | Strategy, Simulation, Building, Farming | hard hat | stacks blocks; the 7th click topples the tower |
| cooking | Cooking, Restaurant | chef hat | pancake flips (sometimes burnt) |
| music | Music | headphones | dance with notes |
| multi | Multiplayer, Two Player, .io | none | a second Sprout joins and high-fives |
| default | home, lists, other pages | Santa hat in December, cape in October | hop/spin, game facts, Surprise me |

* **Talks about the page** (once per page view, at most 10 unprompted lines per
  session): Surprise me on the homepage, a real pick from the genre on
  category pages (`/assets/redesign/cat/<genre>.json`), "Play it" on guides,
  a short "click the game to start" hint on game pages, and "GG, try this next"
  after 40+ seconds of play. Also a late-night line, a "you're back" line after
  the tab was away, a streak line (`PixelsproutEngage.getStreak()`), and a
  scroll-to-the-bottom pick.
* **Reacts to the site:** `pixelsprout:favorite` (hearts), `pixelsprout:xp`
  (new, dispatched by `sprout.js` when XP is awarded: "+N XP", confetti on level
  up), and `pixelsprout:engagement` (`game_over`, `run_complete`,
  `continue_accept` from original games).
* **Grows with the player.** Friendship points come from daily visits (+6),
  clicks and throws (+1), petting (+3), using a suggestion (+2) and real play
  (+4), capped at 40 a day from interactions. Stages: Seedling (0), Sprout (25),
  Sapling (80), Budding (180), In bloom (350, with a flower). Growing up gets a
  celebration. Progress shows in the footer of click bubbles.

## Staying out of the way

* Never over the game frame or ad slots (`.embed-frame-wrap`, `.ad`,
  `ins.adsbygoogle`, `.pse-offer`), or over the Sprout XP toasts: it walks to
  free floor space or, when there is none (a full-width game on mobile), sinks
  into the floor and cannot be tapped until there is room. It shows no bubbles
  while sunk.
* While the player is in the game iframe it sits and watches, with no
  speech and no sound.
* Hidden in fullscreen and in print. Respects `prefers-reduced-motion` (no
  walking or physics, only blinking).
* Bubble footer: sound on/off (**off by default**), quiet mode (talks only
  when clicked), and hide. When hidden, a small tab in the bottom-right corner
  brings it back.
* Not loaded inside iframes. `z-index: 59`: below the sticky top bar, menus,
  search palette and modals.

## Data

`localStorage.pixelsprout_buddy_v1` holds friendship points and stage,
hidden/quiet/sound settings, and mini-game records (coins, arcade high score,
juggles, targets, lap, finds, flips, tower, look). Per-tab counters live in
`sessionStorage.pixelsprout_buddy_s1`. Nothing is sent anywhere.

## Analytics (GA4, only when `gtag` is on the page)

`buddy_interact` (`buddy_action`: intro, first_click, click, throw, tickle,
grow, targets_done), `buddy_cta` (`buddy_cta`: surprise, rec, new, rewards,
guide_play), `buddy_hide`. Parameters: `buddy_mode`, `page_type`, and for
growth/targets `buddy_stage`/`value`. No IDs. At most 26 events per page view.
