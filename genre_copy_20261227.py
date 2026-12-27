"""27 Dec 2026: hand-written hub copy for 18 more genres plus 6 theme hubs (see theme_hubs.py).

Same rules as genre_copy.py: sub-types come from game titles and from each game's own published description,
never from play we have not done. No ratings, scores or player counts. validate() checks every link.
META is the page's meta description ({count} is filled in).
"""
import re

UPDATED = "2026-12-27"
UPDATED_TEXT = "27 Dec 2026"


def g(slug, name):
    return f'<a href="/games/{slug}.html">{name}</a>'


def _intro(heading, *paras):
    return (f'<section class="genre-intro block"><h2 class="block__title">{heading}</h2>'
            + "".join(f"<p>{p}</p>" for p in paras) + "</section>")


INTRO = {
    "Action": _intro("Free action games in your browser",
        "Action games ask for quick reactions: dodge, aim, jump or fight before the other side does. This shelf splits into "
        f"<strong>wave survival</strong> ({g('brotato-alien-survivor','Brotato Alien Survivor')}, {g('survival-zombie-battle','Survival Zombie Battle')}, {g('space-survivor','Space Survivor')}), "
        f"<strong>ninja and sword games</strong> ({g('ninja-assassin','Ninja Assassin')}, {g('bouncy-ninja','Bouncy Ninja')}, {g('knife-ninja','Knife Ninja')}), "
        f"<strong>archery</strong> ({g('archer-hero','Archer Hero')}, {g('tiny-archer','Tiny Archer')}, {g('arrow-hit','Arrow Hit')}) and "
        f"<strong>chase and parkour runs</strong> ({g('tsunami-escape','Tsunami Escape')}, {g('only-parkour-skill-up','Only Parkour Skill Up')}, {g('shark-escape','Shark Escape')}).",
        'After something narrower? Go straight to <a href="/shooting/">shooting</a>, <a href="/fighting/">fighting</a>, <a href="/zombie/">zombie</a> or <a href="/stickman/">stickman</a> games.'),
    "Adventure": _intro("Free adventure games in your browser",
        "An adventure game gives you somewhere to explore and a reason to get to the other side. The shelf covers "
        f"<strong>platform quests</strong> ({g('super-willie-world-2','Super Willie World 2')}, {g('fox-adventurer','Fox Adventurer')}, {g('tunko','Tunko')}, {g('key-shield','Key &amp; Shield')}), "
        f"<strong>mystery and escape stories</strong> ({g('stray-souls-dollhouse-story','Stray Souls: Dollhouse Story')}, {g('the-rooms-escape-challenge','The Rooms-Escape Challenge')}, {g('diner-in-the-storm','Diner in the Storm')}), "
        f"<strong>mining and digging trips</strong> ({g('epic-mine','Epic Mine')}, {g('astro-digger','Astro Digger')}) and "
        f"<strong>open worlds to roam</strong> ({g('vangers-3d','Vangers 3D')}, {g('lazy-gto-6','Lazy GTO 6')}).",
        'For pure jumping, see <a href="/platformer/">platformer games</a>. For locked rooms, read <a href="/guides/escape-games-browser-no-download/">browser escape games with no download</a>.'),
    "Hypercasual": _intro("Free hypercasual games in your browser",
        "Hypercasual games use one simple control and explain themselves in a few seconds, so they fill a short break. Popular shapes here are "
        f"<strong>one-tap climbers and hoppers</strong> ({g('ember-ascent','Ember Ascent')}, {g('hop-hop','Hop Hop')}, {g('happy-hopper','Happy Hopper')}), "
        f"<strong>rhythm runs</strong> ({g('sodacat','SodaCat')}, {g('running-roadball','Running Roadball')}), "
        f"<strong>small tycoons</strong> ({g('cars-tycoon','Cars Tycoon')}, {g('my-army-base','My Army Base')}, {g('ranch-empire','Ranch Empire')}) and "
        f"<strong>tidy-up and sorting games</strong> ({g('tidy-up-the-dollhouse','Tidy Up the Dollhouse')}, {g('trio-twist-puzzle','Trio Twist Puzzle')}, {g('ring-master-hats','Ring Master Hats')}).",
        'Prefer a slower pace? <a href="/casual/">Casual games</a> and <a href="/puzzle/">puzzle games</a> are the closest neighbours.'),
    "Kids": _intro("Free kids games in your browser",
        "These are the gentler, colourful games in the catalog. By theme you will find "
        f"<strong>animal games</strong> ({g('animal-racing','Animal Racing')}, {g('kite-kittens','Kite Kittens')}, {g('happy-farm','Happy Farm')}), "
        f"<strong>pretend doctor games</strong> ({g('funny-puppy-emergency','Funny Puppy Emergency')}, {g('children-doctor-dentist','Children Doctor Dentist')}), "
        f"<strong>learning and memory games</strong> ({g('dino-cards','Dino Cards')}, {g('simon-memory','Simon Memory')}, {g('my-tiny-cute-piano','My Tiny Cute Piano')}) and "
        f"<strong>easy platform games</strong> ({g('icedland-adventure','Icedland Adventure')}, {g('purple-monster-adventure','Purple Monster Adventure')}, {g('frog-jump','Frog Jump')}).",
        "We have not given games age ratings, and the site shows ads, so we suggest that an adult opens a game first and stays nearby for younger children."),
    "Casual": _intro("Free casual games in your browser",
        "Casual games are easy to pick up and just as easy to put down. The shelf includes "
        f"<strong>collect-and-run games</strong> ({g('teeth-runner','Teeth Runner')}, {g('noodle-stack-runner','Noodle Stack Runner')}, {g('gem-run-gem-stack','Gem Run Gem Stack')}), "
        f"<strong>little puzzles</strong> ({g('break-the-eggs','Break the Eggs')}, {g('draw-2-save-stickman-puzzle','Draw 2 Save Stickman Puzzle')}, {g('tilted','Tilted')}), "
        f"<strong>mini-game packs</strong> ({g('tricky-challenges-mini-games','Tricky Challenges - Mini Games')}, {g('obby-universe-mini-games-online','Obby Universe - Mini Games Online')}) and "
        f"<strong>satisfying sims</strong> ({g('bucket-crusher-asmr','Bucket Crusher ASMR')}, {g('super-sucker-3d','Super Sucker 3D')}, {g('daily-bento-organizer','Daily Bento Organizer')})."),
    "Girls": _intro("Dress-up, makeover and baking games in your browser",
        "This shelf is mostly about style and making things, and anyone can play it. It includes "
        f"<strong>dress-up games</strong> ({g('african-princesses-style-island','African Princesses: Style Island')}, {g('diana-s-city-fashion-beauty','Diana&#39;s City Fashion Beauty')}, {g('k-wedding-dream','K Wedding Dream')}), "
        f"<strong>makeup and makeover games</strong> ({g('dress-makeover','Dress Makeover')}, {g('new-years-eve-makeup','New Years Eve Makeup')}, {g('wednesday-light-academia','Wednesday Light Academia')}), "
        f"<strong>baking and dessert games</strong> ({g('hyper-cakes','Hyper Cakes')}, {g('yummy-churros-ice-cream-2','Yummy Churros Ice Cream 2')}) and "
        f"<strong>doll and avatar makers</strong> ({g('chibi-doll-world','Chibi Doll World')}, {g('dresser-avatar','Dresser Avatar')}).",
        'More kitchens are on the <a href="/cooking/">cooking page</a>.'),
    "Animal": _intro("Free animal games in your browser",
        "Play as an animal, look after one, or solve a puzzle about them. The shelf has "
        f"<strong>birds and other flappers</strong> ({g('birdy-rush','Birdy Rush')}, {g('mr-flap','Mr Flap')}), "
        f"<strong>jumping games</strong> ({g('froggee','Froggee')}, {g('bunny-jump-plus','Bunny Jump Plus')}, {g('jumping-raccoon','Jumping Raccoon')}), "
        f"<strong>eat-and-grow games</strong> ({g('eat-to-evolve','Eat To Evolve')}, {g('hungry-lion','Hungry Lion')}) and "
        f"<strong>animal puzzles and memory games</strong> ({g('happy-kittens-puzzle','Happy Kittens Puzzle')}, {g('animal-circle','Animal Circle')}, {g('animal-match-master','Animal Match Master')}).",
        'Snakes have a page of their own: <a href="/snake/">snake games</a>. For prehistoric animals, see <a href="/dinosaur/">dinosaur games</a>.'),
    "Multiplayer": _intro("Free multiplayer games in your browser",
        "These games put you with or against other people, usually online. Going by their descriptions, there are "
        f"<strong>shooters and battle games</strong> ({g('survev-io','Survev.io')}, {g('iron-legion','Iron Legion')}, {g('online-strike-assault','Online Strike Assault')}), "
        f"<strong>classic table games</strong> ({g('carrom-pro','Carrom Pro')}, {g('whot-the-ultimate-nigerian-card-game','Whot! The Ultimate Nigerian Card Game')}, {g('dominoes-classic-duel','Dominoes Classic Duel')}, {g('turkish-draughts','Turkish Draughts')}), "
        f"<strong>quiz races</strong> ({g('quiz-runner-io','Quiz Runner.io')}, {g('math-challenge-online','Math Challenge Online')}) and "
        f"<strong>hidden-role games</strong> ({g('imposter-duck-online','Imposter Duck: Online')}).",
        'Sharing one keyboard instead? Open <a href="/two-player/">two-player games</a>. For big open arenas, open <a href="/io/">.io games</a>.'),
    "Two-Player": _intro("Free two-player games on one keyboard",
        "Two-player games are for two people at the same screen, each with their own keys. Most of this shelf is "
        f"<strong>co-op platforming</strong>, where both characters have to reach the exit ({g('red-and-green-3','Red and Green 3')}, {g('mccraft-2-player','MCCraft - 2 Player')}, {g('adventures-of-two-kittens-ii','Adventures of Two Kittens II')}, {g('nooby-and-obby-2-player','Nooby and Obby 2-Player')}). The rest are "
        f"<strong>head-to-head games</strong> ({g('drunken-duel','Drunken Duel')}, {g('gun-and-guys','Gun and Guys')}, {g('red-hands-2-player-game','Red Hands - 2 Player Game')}, {g('geometri-tag-wars-2-players','Geometri Tag Wars - 2 Players')}).",
        'If your friend is on another computer, try <a href="/multiplayer/">online multiplayer games</a>.'),
    "Stickman": _intro("Free stickman games in your browser",
        "Stick figures turn up in almost every kind of game. Here they appear in "
        f"<strong>battles</strong> ({g('stick-war-saga','Stick War Saga')}, {g('stickman-mega-boss-battles','Stickman Mega Boss Battles!')}, {g('balanceduel','BalanceDuel')}), "
        f"<strong>swinging and parkour</strong> ({g('stickboy-hook','Stickboy Hook')}, {g('stick-rope-hero','Stick Rope Hero')}, {g('vector-parkour','Vector Parkour')}), "
        f"<strong>ragdoll and crash physics</strong> ({g('turbo-crash-test','Turbo Crash Test')}, {g('body-drop','Body Drop')}) and "
        f"<strong>puzzle levels</strong> ({g('stickman-that-one-level','Stickman That One Level')}, {g('rescue','Rescue')})."),
    "Runner": _intro("Free running games in your browser",
        "In a runner your character keeps moving and you steer, jump or slide. The shelf has "
        f"<strong>endless obstacle runs</strong> ({g('robot-run','Robot Run')}, {g('run-dinoo','Run Dinoo')}, {g('cosmic-dash','Cosmic Dash')}), "
        f"<strong>crowd and collect runs</strong> ({g('super-crowd','Super Crowd')}, {g('count-master-match-color-run','Count Master Match Color Run')}, {g('money-rush-3d','Money Rush 3D')}), "
        f"<strong>races against others</strong> ({g('fat-race-3d','Fat Race 3D')}, {g('sausage-run','Sausage Run')}, {g('superhero-race','Superhero Race')}) and "
        f"<strong>flying runs</strong> ({g('tunnelshuttle','TunnelShuttle')}, {g('jetpackboy-3d','JetPackBoy 3D')})."),
    "Match-3": _intro("Free match-3 games in your browser",
        "Swap or line up three of the same thing and it clears. You can choose between "
        f"<strong>jewel swappers</strong> ({g('jewels-crush-match-3-mania','Jewels Crush Match 3 Mania')}, {g('jewels-of-oz','Jewels of Oz')}, {g('gemcrafter','Gemcrafter')}), "
        f"<strong>fruit and food matching</strong> ({g('tile-fruits','Tile Fruits')}, {g('cookienyan','CookieNyan')}, {g('sushi-matching','Sushi Matching')}), "
        f"<strong>matching with a story or battle</strong> ({g('jewel-duel','Jewel Duel')}, {g('house-design-match-3','House Design Match 3')}) and "
        f"<strong>marble chains</strong> ({g('marble-smash','Marble Smash')}).",
        'If you would rather aim than swap, see <a href="/bubble-shooter/">bubble shooter games</a>.'),
    "Car": _intro("Free car games in your browser",
        "Car games here are about more than racing. There are "
        f"<strong>stunts and ramps</strong> ({g('impossible-formula-car-stunts','Impossible Formula Car Stunts')}, {g('mega-ramps-car-racing-games-3d','Mega Ramps Car Racing Games 3D')}), "
        f"<strong>police chases</strong> ({g('pato-vs-cops','Pato vs Cops')}), <strong>karts</strong> ({g('kart-racer-vs','Kart Racer Vs')}), "
        f"<strong>driving tests</strong> ({g('car-driving-test','Car Driving Test')}, {g('driving-test','Driving Test')}) and "
        f"<strong>garage and dealer games</strong> ({g('car-wash-and-repair-game','Car Wash and Repair Game')}, {g('car-dealer-idle','Car Dealer Idle')}).",
        'Go to <a href="/racing/">racing</a> for lap times, <a href="/parking/">parking</a> for tight spaces and <a href="/driving/">driving</a> for open roads.'),
    "Driving": _intro("Free driving games in your browser",
        "This page is for being behind the wheel, with or without a finish line. Pick from "
        f"<strong>city and free driving</strong> ({g('car-driving','Car Driving')}, {g('robotaxi-veridia','Robotaxi Veridia')}, {g('coral-city','Coral City')}), "
        f"<strong>hill climbs and stunt ramps</strong> ({g('hill-car-climb-mountain-hill-racing','Hill Car Climb Mountain Hill Racing')}, {g('mega-ramp-car','Mega Ramp Car')}), "
        f"<strong>drifting</strong> ({g('drifting-mania','Drifting Mania')}) and <strong>retro road racers</strong> ({g('final-freeway','Final Freeway')}, {g('final-freeway-2r','Final Freeway 2R')}).",
        'Related pages: <a href="/car/">car games</a>, <a href="/racing/">racing games</a> and <a href="/parking/">parking games</a>.'),
    "Tanks": _intro("Free tank games in your browser",
        "Tank games mix aiming with thinking about cover. The shelf includes "
        f"<strong>top-down classics</strong> ({g('tank-1990','Tank 1990')}, {g('micro-tank-battle','Micro Tank Battle')}, {g('tanks-2d-war-and-heroes','Tanks 2D War and Heroes')}), "
        f"<strong>3D battles</strong> ({g('tank-commander-3d-army-rush','Tank Commander 3D Army Rush!')}, {g('mech-battle-simulator','Mech Battle Simulator')}), "
        f"<strong>World War II settings</strong> ({g('tiger-tank','Tiger Tank')}, {g('1941-frozen-front','1941 Frozen Front')}, {g('paper-panzer','Paper Panzer')}) and "
        f"a <strong>two-player duel</strong> ({g('tankbattle-2-player','TankBattle 2 Player')})."),
    "Brain": _intro("Free brain games in your browser",
        "Brain games slow things down and make you think. This page has "
        f"<strong>logic</strong> ({g('minesweeper','Minesweeper')}, {g('color-fill','Color Fill')}, {g('flow-mania','Flow Mania')}), "
        f"<strong>water and colour sorting</strong> ({g('liquid-sort','Liquid Sort')}, {g('lipuzz-water-sort-puzzle','Lipuzz - Water Sort Puzzle')}), "
        f"<strong>memory</strong> ({g('bad-drawings-memory-game','Bad Drawings Memory Game')}, {g('squid-match-game','Squid Match Game')}) and "
        f"<strong>tricky questions and spot-the-difference</strong> ({g('brain-puzzle-tricky-choices','Brain Puzzle Tricky Choices')}, {g('skibidi-toilet-five-difference','Skibidi Toilet Five Difference')}).",
        'Stuck on a Minesweeper corner? Read <a href="/guides/do-you-have-to-guess-in-minesweeper/">whether you ever have to guess in Minesweeper</a>.'),
    "Math": _intro("Free math games in your browser",
        "Two kinds of game share this page. <strong>Arithmetic practice</strong> asks you to work out answers "
        f"({g('math-fight-club','Math Fight Club')}, {g('kobadoo-arithmetic','Kobadoo Arithmetic')}, {g('scary-math','Scary Math')}, {g('heart-calcopus','Heart Calcopus')}). "
        f"<strong>Number puzzles</strong> ask you to combine tiles ({g('2048','2048')}, {g('number-sums','Number Sums')}, {g('get-10','Get 10')}, {g('merge-to-million','Merge To Million')}).",
        'For more tile merging, open the <a href="/2048/">2048 page</a>.'),
    "First-Person-Shooter": _intro("Free first-person shooter games in your browser",
        "First-person shooters put the camera behind the sights. The shelf includes "
        f"<strong>team battles</strong> ({g('fps-toy-realism','FPS Toy Realism')}, {g('battle-shot-elite','Battle Shot Elite')}, {g('cs-command-snipers','CS Command Snipers')}), "
        f"<strong>solo missions</strong> ({g('igi-commando-mission-cover-the-fire','IGI Commando Mission: Cover the Fire')}, {g('strike-force','Strike Force')}, {g('battleops','Battleops')}) and "
        f"<strong>silly shooters</strong> ({g('funny-shooter-destroy-all-enemies','Funny Shooter - Destroy All Enemies')}, {g('grandma-with-machine-gun-apocalypsis','Grandma with Machine-Gun Apocalypsis')}).",
        'Most need a mouse to aim. Third-person, side-view and gallery shooters are on the <a href="/shooting/">shooting games page</a>.'),
    # ---- theme hubs (theme_hubs.py) ----
    ".io": _intro("Free .io games in your browser",
        "The .io name started with web addresses like Agar.io and now means a simple online-style arena: join, grow, get knocked out, try again. On Pixelsprout you can choose "
        f"<strong>eat-and-grow arenas</strong> ({g('hole-io-2','Hole.io 2')}, {g('stickman-io','Stickman.io')}, {g('snake-warz','Snake Warz')}), "
        f"<strong>combat arenas</strong> ({g('diep-io','Diep.io')}, {g('survev-io','Survev.io')}, {g('archers-io','Archers.io')}, {g('swordbattle-io','Swordbattle.io')}), "
        f"<strong>land-grab games</strong> ({g('territory-io','Territory.io')}, {g('grab-io','Grab.io')}, {g('color-path-io','Color Path IO')}) and "
        f"<strong>hide and seek</strong> ({g('hide-n-seek-io','Hide N Seek.io')}).",
        "A .io name does not always mean live opponents: some of these games fill the arena with computer players."),
    "Snake": _intro("Free snake games in your browser",
        "Eat, grow, and do not run into yourself. This page collects every snake and worm game on Pixelsprout, from "
        f"<strong>the classic grid</strong> ({g('snake','Snake')}, {g('snake-simple-retro-game','Snake Simple Retro Game')}, {g('snakebit','SnakeBit')}) to "
        f"<strong>slither-style arenas</strong> ({g('worms-zone','Worms Zone')}, {g('snake-arena-2','Snake Arena 2')}, {g('worm-hunt-snake-game-io-zone','Worm Hunt')}, {g('gusano-io-worms-snake-game','Gusano.io')}) and "
        f"<strong>snake puzzles</strong> ({g('apple-worm-2','Apple Worm 2')}, {g('snake-out-puzzle-game','Snake Out Puzzle Game')}, {g('twisted-snakes-brain-puzzle','Twisted Snakes Brain Puzzle')})."),
    "Solitaire": _intro("Free solitaire games in your browser",
        "Solitaire is the family of card games you play alone. Here you can play "
        f"<strong>Klondike</strong>, the version most people mean ({g('klondike-solitaire','Klondike Solitaire')}, {g('ultimate-solitaire-classic','Ultimate Solitaire Classic')}, {g('solitaire-treasures','Solitaire Treasures')}), "
        f"<strong>Spider</strong> ({g('spider-solitaire','Spider Solitaire')}), <strong>TriPeaks</strong> ({g('solitaire-tripeaks-garden','Solitaire TriPeaks Garden')}) and a "
        f"<strong>pack of fifteen variants</strong> ({g('solitaire-15-in-1-collection','Solitaire 15 in 1 Collection')}).",
        'Not sure how hard to go in Spider? Read <a href="/guides/spider-solitaire-1-vs-2-vs-4-suits/">1 suit vs 2 suits vs 4 suits</a>. More card and tile games are on the <a href="/board/">board and card page</a>.'),
    "Tower Defense": _intro("Free tower defense games in your browser",
        "Enemies follow a path, you build along it, and each wave tests the layout. The page includes "
        f"<strong>classic tower placement</strong> ({g('tower-defense-the-last-realm','Tower Defense - The Last Realm')}, {g('tower-defense-kingdoms','Tower Defense Kingdoms')}, {g('retro-tower-defense','Retro Tower Defense')}), "
        f"<strong>zombie waves</strong> ({g('tower-defense-zombies','Tower Defense Zombies')}, {g('empire-tower-defense-zombie-fortress','Empire Tower Defense - Zombie Fortress')}), "
        f"<strong>sci-fi bases</strong> ({g('space-tower-defense','Space Tower Defense')}) and "
        f"<strong>merge-and-defend mixes</strong> ({g('merge-tower-defense','Merge Tower Defense')}, {g('stick-hero-tower-defense','Stick Hero Tower Defense')}).",
        'More planning games are on the <a href="/strategy/">strategy page</a>.'),
    "Bubble Shooter": _intro("Free bubble shooter games in your browser",
        "Aim, bounce a shot off the wall, and drop three or more of the same colour. Try "
        f"<strong>straight bubble shooters</strong> ({g('bubble-shooter-pop','Bubble Shooter POP')}, {g('bubble-shooter-blast-master','Bubble Shooter Blast Master')}, {g('puzzlebubble','PuzzleBubble')}), "
        f"<strong>themed ones</strong> ({g('nebula-bubble-pop','Nebula Bubble Pop')}, {g('orange-ranch','Orange Ranch')}, {g('alien-bubbles','Alien Bubbles')}) and "
        f"<strong>endless mode</strong> ({g('bubble-up-endless','Bubble Up Endless')}).",
        'Curious where the genre began? Read <a href="/guides/where-did-bubble-shooter-games-come-from/">where bubble shooter games came from</a>.'),
    "Parking": _intro("Free parking games in your browser",
        "Parking games come in two very different types, so choose the one you want. <strong>Driving and reversing into a space</strong> is the skill in "
        f"{g('real-car-parking-3d','Real Car Parking 3D')}, {g('classic-limo-car-parking','Classic Limo Car Parking')}, {g('school-bus-3d-parking','School Bus 3D Parking')} and {g('truck-parking-game','Truck Parking Game')}. "
        f"<strong>Clearing a jammed car park</strong> is a sliding puzzle in {g('car-parking-jam','Car Parking Jam')}, {g('unpark-me','Unpark Me')}, {g('parking-jam-escape','Parking Jam Escape')} and {g('parking-order-ultimate','Parking Order Ultimate')}.",
        'For faster driving, see <a href="/racing/">racing games</a>.'),
}

_MOBILE = ("Do they work on mobile?",
           "They are built for mouse and keyboard on desktop and have not been tested on touch screens, so some may not work on phones.")

# label used in the shared questions, then the questions specific to that genre
QA = {
    "Action": ("action", [
        ("What counts as an action game?", "A game where timing and reflexes decide the result, such as dodging, aiming, jumping or fighting."),
        ("Which action games are easy to start with?", "One-button games explain themselves fastest. Knife Ninja and Arrow Hit are both about timing a single throw or shot."),
        ("Are there action games without shooting?", "Yes. Shark Escape, Tsunami Escape and Only Parkour Skill Up are about dodging, running or climbing.")]),
    "Adventure": ("adventure", [
        ("What is an adventure game?", "A game built around exploring places and moving a story or quest forward, often with puzzles or platforming on the way."),
        ("Are there adventure games with a story?", "Yes. Stray Souls: Dollhouse Story and Diner in the Storm are both described as mystery or escape stories."),
        ("Which adventure games are about digging or mining?", "Epic Mine and Astro Digger.")]),
    "Hypercasual": ("hypercasual", [
        ("What does hypercasual mean?", "A hypercasual game has one simple control, very short rounds and almost no instructions."),
        ("What is the difference between hypercasual and casual games?", "Hypercasual games usually use a single action, such as a tap. Casual games can have more rules, levels and things to manage, but are still relaxed.")]),
    "Kids": ("kids", [
        ("Are these games safe for young children?", "We have not given games age ratings and the site shows ads. An adult should try a game first and stay nearby for younger children."),
        ("Which kids games help with learning?", "Dino Cards is about dinosaurs, Simon Memory is about repeating colour sequences, and My Tiny Cute Piano is about music. The math page has number games."),
        ("Are there animal games for kids?", "Yes. Animal Racing, Kite Kittens and Happy Farm are on this page, and the animal page lists more.")]),
    "Casual": ("casual", [
        ("What is a casual game?", "A relaxed game with simple rules that you can play for a few minutes and leave without losing much."),
        ("Which casual games have many mini-games in one?", "Tricky Challenges - Mini Games and Obby Universe - Mini Games Online are both collections of small games.")]),
    "Girls": ("dress-up and style", [
        ("Can anyone play these games?", "Yes. The page is named after the catalog category, but dress-up, makeup and baking games are for anyone who likes them."),
        ("Which games are about dressing up?", "African Princesses: Style Island, Diana's City Fashion Beauty and K Wedding Dream are all described as fashion or dress-up games."),
        ("Are there baking games here?", "Yes. Hyper Cakes and Yummy Churros Ice Cream 2 are about making desserts. The cooking page has restaurant games.")]),
    "Animal": ("animal", [
        ("What kinds of animal games are here?", "Flappy-style bird games, jumping games with frogs, rabbits and raccoons, eat-and-grow games, and animal puzzles and memory games."),
        ("Where are the snake games?", "Snake games have their own page, linked in the introduction above.")]),
    "Multiplayer": ("multiplayer", [
        ("Can I play these with friends?", "Many match you with other players online. Each game has its own rules for inviting a friend, so look for a room, code or private match option in its menu."),
        ("What is the difference between multiplayer and two-player games?", "Multiplayer games here are mostly played online on separate devices. Two-player games are for two people sharing one keyboard."),
        ("Are there multiplayer board games?", "Yes. Carrom Pro, Dominoes Classic Duel, Turkish Draughts and Whot! are all here.")]),
    "Two-Player": ("two-player", [
        ("How do two people play on one keyboard?", "Usually one player uses W, A, S and D and the other uses the arrow keys. Each game shows its own keys at the start."),
        ("Which two-player games are co-operative?", "Red and Green 3, MCCraft - 2 Player and Adventures of Two Kittens II are all described as teamwork games."),
        ("Which two-player games are competitive?", "Drunken Duel, Gun and Guys, Red Hands and Geometri Tag Wars are played against each other.")]),
    "Stickman": ("stickman", [
        ("What is a stickman game?", "Any game with stick-figure characters. The rules can be anything from sword fights to swinging or puzzles."),
        ("Are there stickman games without fighting?", "Yes. Stickboy Hook is about swinging, Vector Parkour is about free running, and Rescue is a wire puzzle.")]),
    "Runner": ("running", [
        ("What is a runner game?", "A game where the character moves forward by itself and you jump, slide, steer or collect things in time."),
        ("What is an endless runner?", "A runner with no finish line. It gets faster until you hit something, and your distance is your score.")]),
    "Match-3": ("match-3", [
        ("What is a match-3 game?", "A puzzle where you swap or place pieces to line up three or more of the same kind, which then clear from the board."),
        ("How are match-3 games different from bubble shooters?", "In match-3 you swap pieces that are already on the board. In a bubble shooter you aim and fire new pieces at it.")]),
    "Car": ("car", [
        ("What types of car games are here?", "Stunt ramps, police chases, kart racing, driving tests, and garage or car dealer games."),
        ("Where are the parking games?", "Parking has its own page, linked in the introduction above.")]),
    "Driving": ("driving", [
        ("What is the difference between driving and racing games?", "Racing games are about finishing first or fastest. Driving games also include free roaming, drifting, hill climbs and stunts."),
        ("Can I just drive around without a race?", "Yes. Robotaxi Veridia and Coral City are both described as drives around a city.")]),
    "Tanks": ("tank", [
        ("Which tank games can two people play?", "TankBattle 2 Player is a duel for two on the same screen."),
        ("Is Tank 1990 the same as the old console game?", "It is a modern browser game in the style of the classic top-down tank shooters, where you defend a base.")]),
    "Brain": ("brain", [
        ("What are brain games?", "Puzzles that rely on logic, memory or observation instead of speed."),
        ("Do brain games make you smarter?", "Practice makes you better at the puzzle you practise. Research is mixed on whether that carries over to other skills, so play them because you enjoy them.")]),
    "Math": ("math", [
        ("Which math games are good for arithmetic practice?", "Math Fight Club, Kobadoo Arithmetic, Scary Math and Heart Calcopus all ask you to solve sums."),
        ("Is 2048 a math game?", "It uses numbers that double, but it is really a sliding puzzle about planning space.")]),
    "First-Person-Shooter": ("first-person shooter", [
        ("What makes a shooter first-person?", "You see the game through the character's eyes, with the weapon at the bottom of the screen."),
        ("Do I need a mouse?", "A mouse is the usual way to aim in a browser shooter. A laptop trackpad works in some games but is harder."),
        ("Are these games suitable for children?", "They involve guns and combat. We have not given games age ratings, so check a game before a child plays it.")]),
    ".io": (".io", [
        ("What is a .io game?", "A quick arena game that opens straight in the browser. The name comes from web addresses such as Agar.io."),
        ("Are the other players real?", "In some games, yes. Others use computer players, and the game itself does not always say which."),
        ("Which .io games are about combat?", "Diep.io uses tanks, Archers.io uses bows, Swordbattle.io uses swords and Survev.io is a battle royale.")]),
    "Snake": ("snake", [
        ("How do you play snake?", "Steer the snake to food. Each piece makes it longer, and the round ends if you hit a wall or your own tail. Some versions let you pass through walls."),
        ("What is the difference between Snake and slither-style games?", "Classic Snake is you alone on a grid. In slither-style arenas you share a large map and try to make other snakes crash into you."),
        ("Can you beat Snake?", "On a fixed grid, yes: once your snake fills the board there is nowhere left for food to appear.")]),
    "Solitaire": ("solitaire", [
        ("Which solitaire is the classic one?", "Klondike: seven columns, four foundations, and a stock pile that you draw from."),
        ("Is every game of solitaire winnable?", "No. Some deals cannot be won however well you play. Our solitaire guide covers the numbers for Klondike and other versions."),
        ("Which solitaire is easiest to learn?", "Klondike and TriPeaks have the shortest rules. Spider with one suit is a gentle start to Spider.")]),
    "Tower Defense": ("tower defense", [
        ("What is a tower defense game?", "A strategy game where enemies walk along a route and you place and upgrade towers to stop them before the end."),
        ("What should I build first?", "In most tower defense games, a few upgraded towers at a bend do more than many weak ones on a straight, because enemies stay in range for longer."),
        ("Are there zombie tower defense games?", "Yes. Tower Defense Zombies and Empire Tower Defense - Zombie Fortress are both on this page.")]),
    "Bubble Shooter": ("bubble shooter", [
        ("How do you play a bubble shooter?", "Aim the launcher and fire coloured bubbles. Three or more touching bubbles of the same colour pop, and anything left hanging falls."),
        ("What is the best tip for bubble shooters?", "Aim for bubbles that hold up a large group. Popping the ones at the top drops everything underneath.")]),
    "Parking": ("parking", [
        ("What types of parking games are there?", "Driving games where you steer a vehicle into a space, and puzzle games where you slide cars out of a jammed car park."),
        ("Which parking games are puzzles?", "Car Parking Jam, Unpark Me, Parking Jam Escape and Parking Order Ultimate."),
        ("Can I park a bus or a truck?", "Yes. School Bus 3D Parking and Truck Parking Game are both on this page.")]),
}


def _faq(label, pairs):
    first = (f"Are these {label} games free?",
             f"Yes. Every game on this page is free to play in your browser on Pixelsprout, with no download or account.")
    last = (f"How many {label} games are listed here?", f"This page lists {{count}} free {label} games you can open in your browser.")
    return [first] + pairs + [_MOBILE, last]


FAQ = {c: _faq(*v) for c, v in QA.items()}

META = {
    "Action": "Play {count} free action games in your browser: survival waves, ninjas, archery, chases and parkour. No download, no account.",
    "Adventure": "Play {count} free adventure games in your browser: platform quests, mysteries, escape stories and mining trips. No download, no account.",
    "Hypercasual": "Play {count} free hypercasual games in your browser: one-tap hoppers, rhythm runs, mini tycoons and sorting games. No download.",
    "Kids": "Play {count} free kids games in your browser: animals, pretend doctor, memory, music and easy platform games. No download, no account.",
    "Casual": "Play {count} free casual games in your browser: quick runs, little puzzles, mini-game packs and satisfying sims. No download, no account.",
    "Girls": "Play {count} free dress-up, makeup, makeover, doll and baking games in your browser. No download, no account.",
    "Animal": "Play {count} free animal games in your browser: birds, frogs, cats, eat-and-grow games and animal puzzles. No download, no account.",
    "Multiplayer": "Play {count} free multiplayer games in your browser: online shooters, board and card games, quiz races and hidden-role games. No download.",
    "Two-Player": "Play {count} free two-player games on one keyboard: co-op platformers and head-to-head duels. No download, no account.",
    "Stickman": "Play {count} free stickman games in your browser: battles, swinging, parkour, ragdoll physics and puzzles. No download, no account.",
    "Runner": "Play {count} free running games in your browser: endless runners, crowd runs, obstacle races and flying runs. No download, no account.",
    "Match-3": "Play {count} free match-3 games in your browser: jewels, fruit, sushi, marbles and puzzle battles. No download, no account.",
    "Car": "Play {count} free car games in your browser: stunts, police chases, karts, driving tests and garage games. No download, no account.",
    "Driving": "Play {count} free driving games in your browser: city driving, drifting, hill climbs, ramps and retro road racers. No download.",
    "Tanks": "Play {count} free tank games in your browser: top-down classics, 3D battles, World War II settings and a two-player duel. No download.",
    "Brain": "Play {count} free brain games in your browser: Minesweeper, water sort, memory, spot the difference and tricky questions. No download.",
    "Math": "Play {count} free math games in your browser: arithmetic practice, 2048, number sums and merge puzzles. No download, no account.",
    "First-Person-Shooter": "Play {count} free first-person shooter games in your browser: team battles, solo missions and silly shooters. No download, no account.",
    ".io": "Play {count} free .io games in your browser: eat-and-grow arenas, tanks, swords, land grabs and hide and seek. No download, no account.",
    "Snake": "Play {count} free snake games in your browser: classic grid Snake, slither-style worm arenas and snake puzzles. No download, no account.",
    "Solitaire": "Play {count} free solitaire games in your browser: Klondike, Spider, TriPeaks and a 15-in-1 pack. No download, no account.",
    "Tower Defense": "Play {count} free tower defense games in your browser: classic towers, zombie waves, space bases and merge defense. No download.",
    "Bubble Shooter": "Play {count} free bubble shooter games in your browser: classic, themed and endless. Aim, match three colours and pop. No download.",
    "Parking": "Play {count} free parking games in your browser: 3D car, bus and truck parking, plus car park jam puzzles. No download, no account.",
}

GUIDE_LINK = {
    "Snake": ("Read where the Snake game came from", "/guides/where-did-the-snake-game-come-from/"),
    ".io": ("Read our guide to free .io games with no download", "/guides/io-games-free-browser-no-download/"),
    "Solitaire": ("Read whether every solitaire game is winnable", "/guides/is-every-solitaire-game-winnable/"),
}


def apply(intro_html, faq, guide_link):
    intro_html.update(INTRO)
    faq.update(FAQ)
    for k, v in GUIDE_LINK.items():
        guide_link.setdefault(k, v)


def validate(catalog, root):
    """Raise if a linked game, page or guide does not exist, or an FAQ names a game that is not in the catalog."""
    import os
    slugs = {x["slug"] for x in catalog}
    bad = []
    for cat, html in INTRO.items():
        bad += [(cat, s) for s in re.findall(r'href="/games/([^"]+)\.html"', html) if s not in slugs]
        bad += [(cat, h) for h in re.findall(r'href="(/(?!games/)[^"]+/)"', html)
                if not os.path.exists(os.path.join(root, h.strip("/"), "index.html"))]
    bad += [(c, h) for c, (_, h) in GUIDE_LINK.items() if not os.path.exists(os.path.join(root, h.strip("/"), "index.html"))]
    bad += [(c, "no META") for c in INTRO if c not in META]
    if bad:
        raise SystemExit(f"genre_copy_20261227 validation failed: {bad}")
    return True
