/*
 * Sprout: the Pixelsprout buddy.
 *
 * A small pixel-art mascot (a grass block with a sprout on top, like the logo)
 * that lives at the bottom of every page. It walks, hops, naps, watches the
 * cursor, can be dragged and thrown, and reacts to the site: XP awards,
 * favourites, game overs, streaks. On game, guide and category pages it
 * dresses for the genre and its click action changes (riddles for puzzle
 * games, laps for racing, target practice for shooters, keepy-uppies for
 * sports, coins for clickers and so on).
 *
 * Loaded (deferred, after first paint) by pixelsprout-features.js on every
 * page. No dependencies, no network requests except the genre pick list that
 * already exists (/assets/redesign/cat/<genre>.json) when a recommendation
 * is shown. Everything it remembers stays in localStorage.
 *
 * Polite by design:
 *  - never sits over the game frame or an ad slot: it walks to free space or
 *    sinks into the floor until there is room;
 *  - goes still and silent while the player is in the game iframe;
 *  - hidden in fullscreen and in print; one tap hides it (a small tab brings
 *    it back); "quiet" mode stops unprompted chatter; sound is off until the
 *    player turns it on;
 *  - prefers-reduced-motion: it stays put and only blinks.
 *
 * GA4 (only if gtag is already on the page): buddy_interact, buddy_cta,
 * buddy_hide. Parameters carry mode/page context only, never IDs.
 */
(function () {
  'use strict';
  if (window.__pixelsproutBuddy) return;
  window.__pixelsproutBuddy = true;
  try { if (window.self !== window.top) return; } catch (e) { return; }
  var body = document.body;
  if (!body || !window.requestAnimationFrame || !document.createElement('canvas').getContext) return;

  // ------------------------------------------------------------ storage --

  var STORE = 'pixelsprout_buddy_v1';
  var SESS = 'pixelsprout_buddy_s1';
  function readJSON(store, key, fb) { try { var v = store.getItem(key); return v ? JSON.parse(v) : fb; } catch (e) { return fb; } }
  function writeJSON(store, key, v) { try { store.setItem(key, JSON.stringify(v)); } catch (e) { /* storage off */ } }
  var LS = null, SS = null;
  try { LS = window.localStorage; SS = window.sessionStorage; } catch (e) { /* blocked */ }
  var DEF = { v: 1, seen: 0, hidden: 0, quiet: 0, sound: 0, fp: 0, stage: 0, day: '', days: 0, cd: '', cn: 0,
    coins: 0, arcade: 0, juggle: 0, targets: 0, lap: 0, finds: {}, look: 0, flips: 0, tower: 0, gp: '' };
  var S = readJSON(LS, STORE, {}) || {};
  Object.keys(DEF).forEach(function (k) { if (S[k] === undefined) S[k] = DEF[k]; });
  function persist() { if (LS) writeJSON(LS, STORE, S); }
  var sess = (SS && readJSON(SS, SESS, null)) || { lines: 0, pages: 0, gameHint: 0, streakShown: '' };
  sess.pages++;
  function persistSess() { if (SS) writeJSON(SS, SESS, sess); }
  persistSess();

  function today() { var d = new Date(); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }
  var TODAY = today();
  var firstVisitEver = !S.seen;
  var newDay = S.day !== TODAY;
  if (newDay) { S.day = TODAY; S.days++; if (!firstVisitEver) S.fp += 6; }
  if (S.cd !== TODAY) { S.cd = TODAY; S.cn = 0; }
  persist();

  // ------------------------------------------------------------ helpers --

  function rnd(a, b) { return a + Math.random() * (b - a); }
  function ri(a, b) { return Math.floor(rnd(a, b + 1)); }
  function pick(arr) { return arr[Math.floor(Math.random() * arr.length)]; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  function now() { return (window.performance && performance.now) ? performance.now() : Date.now(); }
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function fmt(n) { return Number(n).toLocaleString('en-US'); }
  var mqReduce = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function reduced() { return !!mqReduce.matches; }
  var fine = window.matchMedia ? window.matchMedia('(hover: hover) and (pointer: fine)').matches : true;
  function vw() { return document.documentElement.clientWidth || window.innerWidth; }
  function vh() { return window.innerHeight || document.documentElement.clientHeight; }
  function small() { return vw() < 640; }

  var gaCount = 0;
  function track(name, p) {
    if (gaCount > 25) return;
    try { if (typeof window.gtag === 'function') { gaCount++; window.gtag('event', name, p || {}); } } catch (e) { /* ignore */ }
  }

  // ------------------------------------------------------------ context --

  var PAGE = body.getAttribute('data-page') || (body.getAttribute('data-tool-slug') ? 'tool' : (location.pathname === '/' ? 'home' : 'other'));
  var GAME_SLUG = body.getAttribute('data-slug') || body.getAttribute('data-game-slug') || '';
  var GAME_TITLE = body.getAttribute('data-title') || body.getAttribute('data-game-title') || '';
  var GENRE_RAW = body.getAttribute('data-genre') || '';
  if (!GENRE_RAW && PAGE === 'category') GENRE_RAW = (location.pathname.split('/')[1] || '');
  function slugify(s) { return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
  var GENRE = slugify(GENRE_RAW);
  function prettyGenre(s) {
    var m = { 'two-player': 'Two Player', '2-player': 'Two Player', 'io': '.io', 'first-person-shooter': 'FPS', 'games-for-girls': 'Girls', 'hyper-casual': 'Hypercasual', 'match-3': 'Match 3', '3d': '3D', '2048': '2048' };
    if (m[s]) return m[s];
    return s.split('-').map(function (w) { return w.charAt(0).toUpperCase() + w.slice(1); }).join(' ');
  }
  var GENRE_NAME = GENRE ? prettyGenre(GENRE) : '';

  var MODE_OF = {};
  var MODE_LIST = {
    puzzle: 'puzzle brain math match-3 2048 memory trivia board chess checkers mahjong jigsaw-puzzles tetris block bejeweled jewel word solitaire card educational hidden-object bubble-shooter',
    racing: 'racing car driving bike dirt-bike truck parking drifting offroad skateboard flight airplane',
    shooter: 'shooting shooter first-person-shooter sniper gun war tanks battle battle-royale archery hunting naval police gangster',
    sports: 'sports soccer basketball ball baseball golf bowling cricket world-cup pool',
    arcade: 'arcade retro pixel classics flash hypercasual hyper-casual tap casual fun addictive crazy mobile spinner skill 3d snake worm anime',
    clicker: 'clicker idle money tycoon mining',
    platformer: 'platformer runner jumping parkour stickman mario fire-and-water',
    fighting: 'fighting boxing ninja wrestling sword ninja-turtle action boys',
    adventure: 'adventure rpg pirates survival dragons escape minecraft',
    spooky: 'horror zombie monster scary halloween granny skibidi-toilet',
    cute: 'kids animal cats dinosaur baby baby-hazel sharks mermaid',
    style: 'girls games-for-girls dress-up fashion makeup princess hair-salon coloring drawing',
    builder: 'strategy simulation building farming management fishing surgery robots',
    cooking: 'cooking restaurant',
    music: 'music',
    multi: 'multiplayer two-player 2-player io',
    festive: 'christmas'
  };
  Object.keys(MODE_LIST).forEach(function (m) { MODE_LIST[m].split(' ').forEach(function (g) { MODE_OF[g] = m; }); });
  var MODE = MODE_OF[GENRE] || 'default';
  var MONTH = new Date().getMonth();
  var HOUR = new Date().getHours();
  var DECEMBER = MONTH === 11;
  var OCTOBER = MONTH === 9;

  // ------------------------------------------------------------ palette --

  var C = {
    k: '#0E0A18', x: '#0E0A18', w: '#F6F7EE', W: '#C9CBD6', r: '#E5484D', R: '#A62B35', b: '#4C8DFF', B: '#2F5BB8',
    o: '#FF9F43', y: '#FFD84A', Y: '#FFF3A6', O: '#D9A520', n: '#7A4E2D', N: '#5A3820', t: '#D9B27C', T: '#B8915B',
    c: '#5FE3F0', m: '#E45CF0', a: '#8A8FA3', A: '#4A4E60', v: '#7B4CC2', V: '#4B2A7E', p: '#F58FC0', P: '#FFC2DE',
    h: '#6B7F3A', H: '#4C5A26', e: '#7CC233', s: '#9AA3B5', z: '#2B2440'
  };
  var LEAF_LOOKS = [
    { name: 'Spring Lime', g: '#B6F23F', G: '#E2FF9A', d: '#6FA521', s: '#7CC233' },
    { name: 'Rose', g: '#FF8FB8', G: '#FFD0E2', d: '#C9487A', s: '#7CC233' },
    { name: 'Lavender', g: '#B79CFF', G: '#E3D8FF', d: '#7452D6', s: '#7CC233' },
    { name: 'Ocean', g: '#5FD3F0', G: '#C4F3FF', d: '#2A8DB3', s: '#7CC233' },
    { name: 'Sunset', g: '#FFAA4A', G: '#FFE0A8', d: '#D2632A', s: '#7CC233' },
    { name: 'Midnight', g: '#4F6BFF', G: '#A9B8FF', d: '#2A35A8', s: '#5FA626' },
    { name: 'Gold', g: '#FFD84A', G: '#FFF3A6', d: '#C9961C', s: '#7CC233' }
  ];
  function basePal() {
    return {
      g: '#B6F23F', G: '#E2FF9A', d: '#6FA521', s: '#7CC233',
      gl: '#D9FF8A', gm: '#B6F23F', gd: '#86C02A',
      dirt: '#8B5A3C', dirtD: '#6E4430', dirtL: '#A8724C',
      eye: '#F6F7EE', pupil: '#0E0A18', cheek: '#F08FB0', mouth: '#3B1420', tongue: '#F07A8A', foot: '#4A3222'
    };
  }
  function applyLook(p, i) { var L = LEAF_LOOKS[i % LEAF_LOOKS.length]; p.g = L.g; p.G = L.G; p.d = L.d; p.s = L.s; return p; }
  function hsl(h, s, l) { return 'hsl(' + Math.round(h) + ',' + s + '%,' + l + '%)'; }

  // ------------------------------------------------------------ sprites --

  var W = 32, H = 36;
  var LEAF = {
    up: ['kkkk....', 'kGGgkk..', 'kgGgggkk', '.kkdgggk', '...kkkkk'],
    mid: ['..kkkk..', '.kGGggkk', 'kgGggggk', '.kkddggk', '...kkkkk'],
    down: ['...kkkkk', '.kkgggGk', 'kgggGGgk', 'kGGgkkkk', 'kkkk....'],
    sup: ['kk...', 'kGkk.', 'kgggk', '.kkkk'],
    smid: ['.kkk.', 'kGggk', '.kkkk'],
    sdown: ['.kkkk', 'kgggk', 'kGkk.', 'kk...']
  };
  function mirror(rows) { return rows.map(function (r) { return r.split('').reverse().join(''); }); }

  function drawMap(c, rows, x, y, pal) {
    for (var j = 0; j < rows.length; j++) {
      var row = rows[j];
      for (var i = 0; i < row.length; i++) {
        var ch = row.charAt(i);
        if (ch === '.' || ch === ' ') continue;
        c.fillStyle = (pal && pal[ch]) || C[ch] || ch;
        c.fillRect(x + i, y + j, 1, 1);
      }
    }
  }
  function R(c, x, y, w, h, col) { c.fillStyle = col; c.fillRect(x, y, w, h); }

  // accessory painters: (c, oy, f, pal) ; "back" layer is drawn before the body.
  var ACC = {
    glasses: { front: function (c, oy) {
      var f = '#1B1430';
      [10, 17].forEach(function (x) { R(c, x, 24 + oy, 5, 1, f); R(c, x, 28 + oy, 5, 1, f); R(c, x, 24 + oy, 1, 5, f); R(c, x + 4, 24 + oy, 1, 5, f); });
      R(c, 15, 25 + oy, 2, 1, f); R(c, 13, 25 + oy, 1, 1, 'rgba(255,255,255,.85)'); R(c, 20, 25 + oy, 1, 1, 'rgba(255,255,255,.85)');
    } },
    helmet: { top: function (c, oy) {
      drawMap(c, [
        '....kkkkkkkk....',
        '..kkrrrrrrrrkk..',
        '.krrrrrwwrrrrrk.',
        'krrrrrrwwrrrrrrk',
        'krrrrrrwwrrrrrrk',
        'kRccccccccccccRk',
        'kRcwccccccccccRk',
        'kkkkkkkkkkkkkkkk'
      ], 8, 16 + oy);
    }, hat: 16 },
    bandana: { front: function (c, oy, f) {
      drawMap(c, ['kkkkkkkkkkkkkkkk', 'khhHhhhhHhhhHhhk', 'khHhhhHhhhhHhhhk', 'kkkkkkkkkkkkkkkk'], 8, 20 + oy);
      drawMap(c, f.t % 2 ? ['kk..', 'khkk', 'kHhk', '.kk.'] : ['kkk.', 'khhk', '.kHk', '..kk'], 23, 20 + oy);
      R(c, 11, 28 + oy, 3, 1, '#2E3A18'); R(c, 18, 28 + oy, 3, 1, '#2E3A18');
    } },
    sweatband: { front: function (c, oy) {
      drawMap(c, ['kkkkkkkkkkkkkkkk', 'kwwwwwwwwwwwwwwk', 'krrrrrrrrrrrrrrk', 'kkkkkkkkkkkkkkkk'], 8, 20 + oy);
      R(c, 11, 28 + oy, 3, 1, '#2A1A12'); R(c, 18, 28 + oy, 3, 1, '#2A1A12');
    } },
    glasses3d: { front: function (c, oy) {
      var f = '#F6F7EE';
      R(c, 9, 24 + oy, 14, 1, f); R(c, 9, 28 + oy, 14, 1, f);
      R(c, 9, 24 + oy, 1, 5, f); R(c, 14, 24 + oy, 1, 5, f); R(c, 17, 24 + oy, 1, 5, f); R(c, 22, 24 + oy, 1, 5, f); R(c, 15, 25 + oy, 2, 1, f);
      c.globalAlpha = 0.6; R(c, 10, 25 + oy, 4, 3, '#FF3B5C'); R(c, 18, 25 + oy, 4, 3, '#2FE3FF'); c.globalAlpha = 1;
    } },
    tophat: { top: function (c, oy) {
      drawMap(c, ['.kkkkkk.', '.kxxxxk.', '.kxxxxk.', '.kxxxxk.', '.kyyyyk.', '.kxxxxk.', 'kkkkkkkk', 'kAAAAAAk', 'kkkkkkkk'], 5, 11 + oy, { x: '#221B33' });
    } },
    cap: { top: function (c, oy) {
      drawMap(c, ['..kkkkk....', '.kbbbbbk...', 'kbbwbbbbk..', 'kbbbbbbbkkk', 'kkkkkkkBBBk', '.......kkkk'], 18, 15 + oy);
    } },
    headband: { front: function (c, oy, f) {
      drawMap(c, ['kkkkkkkkkkkkkkkk', 'krrrrrrrrrrrrrrk', 'kRrrrrrrrrrrrrRk', 'kkkkkkkkkkkkkkkk'], 8, 20 + oy);
      drawMap(c, f.t % 2 ? ['kkkk....', 'krrrkk..', '.kkrrrkk', '...kkkk.'] : ['..kkkk..', 'kkrrrrk.', 'krrkkk..', 'kk......'], 1, 19 + oy);
      R(c, 12, 24 + oy, 2, 1, C.k); R(c, 18, 24 + oy, 2, 1, C.k);
    } },
    explorer: { top: function (c, oy) {
      drawMap(c, [
        '......kkkkkkkk......',
        '.....kttttttttk.....',
        '.....kttttttttk.....',
        '.....kNNNNNNNNk.....',
        '..kkkkttttttttkkkk..',
        'kkTTTTTTTTTTTTTTTTkk',
        'kkkkkkkkkkkkkkkkkkkk'
      ], 6, 13 + oy);
    }, hat: 13 },
    cape: { back: function (c, oy, f) {
      var sway = f.t % 2;
      drawMap(c, [
        '..kk..............kk..',
        '.kVVk............kVVk.',
        'kVVVVk..........kVVVVk',
        'kVVVVVkkkkkkkkkkVVVVVk',
        'kVVVVVVVVVVVVVVVVVVVVk',
        'kVRVVVVVVVVVVVVVVVVRVk',
        'kVRVVVVVVVVVVVVVVVVRVk',
        'kVRVVVVVVVVVVVVVVVVRVk',
        'kVRVVVVVVVVVVVVVVVVRVk',
        'kVRVVVVVVVVVVVVVVVVRVk',
        'kVVRVVVVVVVVVVVVVVRVVk',
        sway ? '.kVVVVVVVVVVVVVVVVVVk.' : 'kVVVVVVVVVVVVVVVVVVVVk',
        sway ? '..kkkVVkkkkkkkkVVkkk..' : '.kkkkVVkkkkkkkkVVkkkk.',
        '.....kk........kk.....'
      ], 5, 18 + oy);
    } },
    ears: { top: function (c, oy, f, pal) {
      drawMap(c, ['k...', 'kk..', 'kPk.', 'kPgk'], 9, 16 + oy, pal);
      drawMap(c, mirror(['k...', 'kk..', 'kPk.', 'kPgk']), 19, 16 + oy, pal);
    } },
    crown: { front: function (c, oy) {
      var cols = ['p', 'y', 'b', 'p'];
      for (var i = 0; i < 4; i++) {
        var x = 10 + i * 4, col = C[cols[i]];
        R(c, x, 18 + oy, 1, 1, col); R(c, x - 1, 19 + oy, 1, 1, col); R(c, x + 1, 19 + oy, 1, 1, col); R(c, x, 20 + oy, 1, 1, col);
        R(c, x, 19 + oy, 1, 1, C.Y);
        if (i < 3) R(c, x + 2, 19 + oy, 1, 1, '#4E8A1C');
      }
    } },
    hardhat: { top: function (c, oy) {
      drawMap(c, [
        '.....kkkkkkkk.....',
        '...kkyyyyYyyyykk..',
        '..kyyyyyyYyyyyyyk.',
        '..kyyyyyyYyyyyyyk.',
        'kkkkkkkkkkkkkkkkkk',
        'kOOOOOOOOOOOOOOOOk',
        'kkkkkkkkkkkkkkkkkk'
      ], 7, 14 + oy);
    }, hat: 14 },
    chef: { top: function (c, oy) {
      drawMap(c, [
        '..kkkkkkkkkk..',
        '.kwwwwwwwwwwk.',
        'kwwwWwwwwWwwwk',
        'kwwwwwwwwwwwwk',
        '.kwwwwwwwwwwk.',
        '..kwwwwwwwwk..',
        '..kwWwWwWwWk..',
        '..kwWwWwWwWk..',
        '..kwWwWwWwWk..',
        '.kkkkkkkkkkkk.',
        'kWWWWWWWWWWWWk'
      ], 9, 9 + oy);
    }, hat: 9 },
    headphones: { front: function (c, oy) {
      drawMap(c, ['...kkkkkkkkkkkkkk...', '..kAAAAAAAAAAAAAAk..', '.kAk............kAk.', '.kAk............kAk.'], 6, 15 + oy);
      R(c, 6, 18 + oy, 3, 4, C.A);
      R(c, 23, 18 + oy, 3, 4, C.A);
      drawMap(c, ['kkkk', 'kvmk', 'kvvk', 'kvvk', 'kvmk', 'kkkk'], 5, 22 + oy);
      drawMap(c, ['kkkk', 'kmvk', 'kvvk', 'kvvk', 'kmvk', 'kkkk'], 23, 22 + oy);
    } },
    santa: { top: function (c, oy) {
      drawMap(c, [
        '.........kkkkkkk.....',
        '.......kkrrrrrrrkk...',
        '.kkk.kkrrrrrrrrrrrk..',
        'kwwwkrrrrrrrrrrrrrrk.',
        'kwWwkkrrrrrrrrrrrrrrk',
        'kwwwkkkkkkkkkkkkkkkkk',
        '.kkkkwwwWwwwwWwwwwWwk',
        '.....kkkkkkkkkkkkkkkk'
      ], 3, 13 + oy);
    }, hat: 13 }
  };
  var MODE_ACC = { puzzle: 'glasses', racing: 'helmet', shooter: 'bandana', sports: 'sweatband', arcade: 'glasses3d', clicker: 'tophat',
    platformer: 'cap', fighting: 'headband', adventure: 'explorer', spooky: 'cape', cute: 'ears', style: 'crown', builder: 'hardhat',
    cooking: 'chef', music: 'headphones', festive: 'santa', multi: '', default: '' };

  // eyes at x 11..13 / 18..20, y 25..27 ; mouth around x 14..17, y 29..30
  function drawEyes(c, type, oy, look, pal) {
    [11, 18].forEach(function (x) {
      var y = 25 + oy;
      switch (type) {
        case 'blink': case 'sleep':
          R(c, x, y + 1, 3, 1, pal.pupil); break;
        case 'happy':
          R(c, x, y + 1, 1, 1, pal.pupil); R(c, x + 1, y, 1, 1, pal.pupil); R(c, x + 2, y + 1, 1, 1, pal.pupil); break;
        case 'dizzy':
          R(c, x, y, 1, 1, pal.pupil); R(c, x + 2, y, 1, 1, pal.pupil); R(c, x + 1, y + 1, 1, 1, pal.pupil); R(c, x, y + 2, 1, 1, pal.pupil); R(c, x + 2, y + 2, 1, 1, pal.pupil); break;
        case 'love':
          R(c, x, y, 1, 1, C.r); R(c, x + 2, y, 1, 1, C.r); R(c, x, y + 1, 3, 1, C.r); R(c, x + 1, y + 2, 1, 1, C.r); break;
        case 'star':
          R(c, x + 1, y, 1, 3, C.y); R(c, x, y + 1, 3, 1, C.y); R(c, x + 1, y + 1, 1, 1, C.Y); break;
        case 'wide':
          R(c, x, y, 3, 3, pal.eye); R(c, x + 1, y + 1, 1, 1, pal.pupil); break;
        case 'angry':
          R(c, x, y, 3, 3, pal.eye); R(c, x + (x < 15 ? 1 : 0), y + 1, 2, 2, pal.pupil);
          R(c, x, y - 1, 3, 1, pal.pupil); break;
        default:
          R(c, x, y, 3, 3, pal.eye);
          R(c, x + clamp(look.x, 0, 1), y + clamp(look.y, 0, 1), 2, 2, pal.pupil);
      }
    });
  }
  function drawMouth(c, type, oy, pal) {
    var y = 29 + oy, m = pal.mouth;
    switch (type) {
      case 'open': R(c, 15, y, 2, 2, m); R(c, 15, y + 1, 2, 1, pal.tongue); break;
      case 'grin': R(c, 13, y, 6, 1, m); R(c, 14, y + 1, 4, 1, m); R(c, 15, y + 1, 2, 1, pal.tongue); break;
      case 'flat': R(c, 14, y + 1, 4, 1, m); break;
      case 'wavy': R(c, 13, y + 1, 1, 1, m); R(c, 14, y, 1, 1, m); R(c, 15, y + 1, 1, 1, m); R(c, 16, y, 1, 1, m); R(c, 17, y + 1, 1, 1, m); break;
      case 'o': R(c, 15, y, 2, 2, m); break;
      case 'cat': R(c, 13, y, 1, 1, m); R(c, 14, y + 1, 1, 1, m); R(c, 15, y, 2, 1, m); R(c, 17, y + 1, 1, 1, m); R(c, 18, y, 1, 1, m); break;
      case 'fang': R(c, 14, y, 4, 1, m); R(c, 14, y + 1, 1, 1, C.w); R(c, 17, y + 1, 1, 1, C.w); break;
      case 'sleep': R(c, 15, y + 1, 2, 1, m); break;
      default: R(c, 14, y, 1, 1, m); R(c, 15, y + 1, 2, 1, m); R(c, 17, y, 1, 1, m);
    }
  }

  function render(a) {
    var c = a.ctx, f = a.f, pal = a.pal, oy = f.oy;
    c.clearRect(0, 0, W, H);
    var acc = ACC[a.acc] || null;
    var stemTop = [17, 15, 13, 12, 11][a.stage] || 15;
    if (acc && acc.hat) stemTop = Math.min(stemTop, acc.hat - 3);
    if (acc && acc.back) acc.back(c, oy, f, pal);
    // feet
    var lf = f.feet === 1 ? -1 : 0, rf = f.feet === 2 ? -1 : 0;
    if (f.feet === 3) { lf = 1; rf = 1; }
    R(c, 10, 32 + lf, 5, 4, pal.pupil); R(c, 11, 33 + lf, 3, 2, pal.foot);
    R(c, 17, 32 + rf, 5, 4, pal.pupil); R(c, 18, 33 + rf, 3, 2, pal.foot);
    // body outline + grass + dirt
    R(c, 8, 19 + oy, 16, 15, pal.pupil);
    R(c, 9, 20 + oy, 14, 1, pal.gl);
    R(c, 9, 21 + oy, 14, 2, pal.gm);
    R(c, 9, 24 + oy, 14, 9, pal.dirt);
    var drip = 'gdggdgdggdgggd';
    for (var i = 0; i < 14; i++) R(c, 9 + i, 23 + oy, 1, 1, drip.charAt(i) === 'g' ? pal.gd : pal.dirt);
    R(c, 9, 24 + oy, 1, 9, pal.dirtL); R(c, 22, 24 + oy, 1, 9, pal.dirtD);
    [[12, 32], [19, 32], [16, 31], [10, 31], [21, 30], [13, 24]].forEach(function (p) { R(c, p[0], p[1] + oy, 1, 1, pal.dirtD); });
    R(c, 11, 21 + oy, 1, 1, pal.gl); R(c, 19, 22 + oy, 1, 1, pal.gd);
    // face
    drawEyes(c, f.eyes, oy, f.look, pal);
    if (f.blush) { R(c, 9, 29 + oy, 2, 1, pal.cheek); R(c, 21, 29 + oy, 2, 1, pal.cheek); }
    drawMouth(c, f.mouth, oy, pal);
    // stem, lower leaves, then the hat over them, then the top leaves and flower
    var st = stemTop + oy, sh = 19 + oy - st;
    R(c, 14, st, 4, sh, pal.pupil); R(c, 15, st, 2, sh, pal.s); R(c, 15, st, 1, sh, pal.gl);
    if (a.stage >= 2) {
      drawMap(c, LEAF.smid, 10, st + 3, pal);
      drawMap(c, mirror(LEAF.smid), 17, st + 4, pal);
    }
    if (acc && acc.top) acc.top(c, oy, f, pal);
    // leaves
    var big = a.stage > 0;
    var pose = f.leaf;
    var lm = big ? LEAF[pose] : LEAF['s' + pose];
    var lw = lm[0].length, lh = lm.length, ly = st - lh + 2 + (pose === 'down' ? 1 : 0);
    drawMap(c, lm, 15 - lw, ly, pal);
    var rp = f.leafR || pose;
    var rm = big ? LEAF[rp] : LEAF['s' + rp];
    drawMap(c, mirror(rm), 17, st - rm.length + 2 + (rp === 'down' ? 1 : 0), pal);
    if (a.stage === 3) drawMap(c, ['.kk.', 'kppk', 'kpPk', '.kk.'], 14, st - 3, { p: '#F58FC0', P: '#FFD0E2' });
    if (a.stage >= 4) drawMap(c, ['..kkk..', '.kpppk.', 'kppyppk', 'kpyYypk', 'kppyppk', '.kpppk.', '..kkk..'], 12, st - 6, { p: a.flower || '#F58FC0' });
    if (acc && acc.front) acc.front(c, oy, f, pal);
  }

  // Particle and prop sprites, drawn once to data URLs.
  var SPR = {
    heart: ['.kk.kk.', 'kPpkppk', 'kpppppk', '.kpppk.', '..kpk..', '...k...'],
    spark: ['..y..', '..Y..', 'yYwYy', '..Y..', '..y..'],
    star: ['...k...', '..kyk..', 'kkkYkkk', 'kyYYYyk', '.kyyyk.', 'kyykyyk', 'kk...kk'],
    coin: ['.kkkk.', 'kyYYyk', 'kYyOyk', 'kYyOyk', 'kyyyyk', '.kkkk.'],
    note: ['..kkk', '..kvk', '..kvk', '..kk.', 'kkk..', 'kvk..', 'kkk..'],
    z: ['kkkkk', 'kwwwk', '..kwk', '.kwk.', 'kwwwk', 'kkkkk'],
    dust: ['.ss.', 'ssss', 'ssss', '.ss.'],
    dirt: ['nn', 'nN'],
    leaf: ['.kk', 'kek', 'kk.'],
    snow: ['.w.', 'wWw', '.w.'],
    q: ['.kkk.', 'kwwwk', 'k.kwk', '..kwk', '..kk.', '.....', '..kk.', '..kk.'],
    bang: ['kk', 'yk', 'yk', 'yk', 'kk', '..', 'kk', 'yk'],
    bulb: ['.kkk.', 'kYyYk', 'kyYyk', 'kYyYk', '.kak.', '.kAk.', '..k..'],
    bat: ['k.......k', 'kk.kkk.kk', 'kzzkzkzzk', '.kz.k.zk.', '..k...k..'],
    ball: ['..kkkk..', '.kwwkwk.', 'kwkkwwwk', 'kwwkwwkk', 'kkwwwkwk', 'kwwwkkwk', '.kwkwwk.', '..kkkk..'],
    block: ['kkkkkkkk', 'keeeeeek', 'knnnnnnk', 'knNnnnnk', 'knnnnNnk', 'knnnnnnk', 'kNnnnnnk', 'kkkkkkkk'],
    pancake: ['.kkkkkk.', 'koyyyyok', 'kOOOOOOk', '.kkkkkk.'],
    burnt: ['.kkkkkk.', 'kAzAAzAk', 'kzzzzzzk', '.kkkkkk.'],
    target: ['...kkkkk...', '..kwwwwwk..', '.kwrrrrrwk.', 'kwrwwwwwrwk', 'kwrwrrrwrwk', 'kwrwrkrwrwk', 'kwrwrrrwrwk', 'kwrwwwwwrwk', '.kwrrrrrwk.', '..kwwwwwk..', '...kkkkk...'],
    key: ['.kkk...', 'kyYyk..', 'kykyk..', 'kyYykkk', '.kkkyyk', '....kyk', '....kk.'],
    map: ['kkkkkkk', 'ktTttTk', 'ktrttTk', 'kTtkttk', 'kttTtrk', 'ktTttTk', 'kkkkkkk'],
    ruby: ['.kkkkk.', 'kRrrrRk', 'kRrwrRk', '.kRrRk.', '..kRk..', '...k...'],
    sapphire: ['.kkkkk.', 'kBbbbBk', 'kBbwbBk', '.kBbBk.', '..kBk..', '...k...'],
    acorn: ['..kk..', '.kNNk.', 'kNNNNk', 'kttttk', 'ktTttk', '.kttk.', '..kk..'],
    bone: ['kk...kk', 'kwk.kwk', '.kwwwk.', 'kwk.kwk', 'kk...kk'],
    clover: ['.kk.kk.', 'keekeek', '.keeek.', 'keekeek', '.kk.kk.', '...k...'],
    pearl: ['.kkk.', 'kwWwk', 'kWwWk', 'kwWwk', '.kkk.']
  };
  var sprCache = {};
  function sprite(name) {
    if (sprCache[name]) return sprCache[name];
    var rows = SPR[name], cv = document.createElement('canvas');
    cv.width = rows[0].length; cv.height = rows.length;
    drawMap(cv.getContext('2d'), rows, 0, 0);
    sprCache[name] = { url: cv.toDataURL(), w: cv.width, h: cv.height };
    return sprCache[name];
  }

  // ------------------------------------------------------------- styles --

  var CSS = [
    '.psb{position:fixed;left:0;top:0;width:0;height:0;z-index:59;pointer-events:none}',
    '.psb-actor{position:absolute;left:0;top:0;will-change:transform;pointer-events:none}',
    '.psb-body{display:block;margin:0;padding:0;border:0;background:none;cursor:grab;pointer-events:auto;touch-action:none;-webkit-tap-highlight-color:transparent;-webkit-user-select:none;user-select:none;border-radius:12px}',
    '.psb-body:active{cursor:grabbing}',
    '.psb-body:focus-visible{outline:2px solid var(--accent,#B6F23F);outline-offset:2px}',
    '.psb-body canvas{display:block;image-rendering:pixelated;image-rendering:crisp-edges;transform-origin:50% 100%;pointer-events:none}',
    '.psb-shadow{position:absolute;left:50%;bottom:-3px;height:6px;border-radius:50%;background:rgba(0,0,0,.45);transform:translateX(-50%);pointer-events:none}',
    '.psb-bubble{position:fixed;left:0;top:0;z-index:59;max-width:min(260px,calc(100vw - 24px));padding:10px 12px;background:#F6F7EE;color:#14101F;border:3px solid #0E0A18;box-shadow:0 0 0 2px rgba(182,242,63,.55),6px 6px 0 rgba(0,0,0,.35);font:600 13px/1.4 var(--f-ui,system-ui,sans-serif);border-radius:3px;pointer-events:auto;opacity:0;transform:translateY(6px) scale(.96);transition:opacity .16s ease,transform .16s ease;visibility:hidden}',
    '.psb-bubble.is-on{opacity:1;transform:none;visibility:visible}',
    '.psb-bubble p{margin:0}',
    '.psb-bubble b{font-weight:800}',
    '.psb-bubble .psb-mono{font:700 12px/1.4 var(--f-mono,ui-monospace,monospace);letter-spacing:.02em}',
    '.psb-acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}',
    '.psb-act{display:inline-flex;align-items:center;gap:4px;min-height:30px;padding:5px 10px;border:2px solid #0E0A18;border-radius:0;background:#B6F23F;color:#0B1404;font:700 12px/1.2 var(--f-ui,system-ui,sans-serif);text-decoration:none;cursor:pointer;box-shadow:2px 2px 0 #0E0A18}',
    '.psb-act:hover{background:#C9F76E}',
    '.psb-act:active{transform:translate(1px,1px);box-shadow:1px 1px 0 #0E0A18}',
    '.psb-act--2{background:#fff}',
    '.psb-act--2:hover{background:#ECEFF6}',
    '.psb-act img{width:22px;height:22px;object-fit:cover;border:1px solid #0E0A18}',
    '.psb-foot{display:flex;gap:4px;align-items:center;margin-top:8px;padding-top:6px;border-top:2px dashed rgba(14,10,24,.18)}',
    '.psb-foot span{flex:1;font:700 10px/1.2 var(--f-mono,ui-monospace,monospace);color:#5A566B;letter-spacing:.04em;text-transform:uppercase}',
    '.psb-ico{min-width:30px;height:28px;padding:0 6px;border:2px solid transparent;border-radius:6px;background:none;color:#14101F;font:600 13px/1 system-ui,sans-serif;cursor:pointer}',
    '.psb-ico:hover,.psb-ico:focus-visible{border-color:#0E0A18;background:#fff}',
    '.psb-ico[aria-pressed="true"]{background:#14101F;color:#F6F7EE}',
    '.psb-tail{position:absolute;bottom:-11px;width:14px;height:8px;background:#0E0A18;clip-path:polygon(0 0,100% 0,50% 100%)}',
    '.psb-tail::after{content:"";position:absolute;left:3px;top:0;width:8px;height:4px;background:#F6F7EE;clip-path:polygon(0 0,100% 0,50% 100%)}',
    '.psb-fx{position:fixed;inset:0;z-index:59;pointer-events:none;overflow:hidden}',
    '.psb-p{position:absolute;left:0;top:0;background-size:100% 100%;image-rendering:pixelated;will-change:transform,opacity}',
    '.psb-txt{position:absolute;left:0;top:0;white-space:nowrap;font:800 13px/1 var(--f-mono,ui-monospace,monospace);color:#F6F7EE;text-shadow:2px 0 #0E0A18,-2px 0 #0E0A18,0 2px #0E0A18,0 -2px #0E0A18,2px 2px #0E0A18;will-change:transform,opacity}',
    '.psb-line{position:absolute;left:0;top:0;height:3px;background:rgba(246,247,238,.7)}',
    '.psb-prop{position:fixed;left:0;top:0;z-index:59;background-size:100% 100%;image-rendering:pixelated;pointer-events:none;will-change:transform}',
    '.psb-prop.is-hit{pointer-events:auto;cursor:pointer;touch-action:manipulation}',
    '.psb-target{position:fixed;left:0;top:0;z-index:59;padding:0;border:0;background-color:transparent;background-size:100% 100%;image-rendering:pixelated;cursor:crosshair;animation:psb-pop .25s steps(4) both}',
    '@keyframes psb-pop{from{transform:scale(0)}to{transform:scale(1)}}',
    '.psb-flicker{position:fixed;inset:0;z-index:58;pointer-events:none;background:radial-gradient(circle at 50% 60%,transparent 20%,rgba(5,3,12,.88) 75%);opacity:0}',
    '.psb-tab{position:fixed;right:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));z-index:59;width:40px;height:40px;padding:0;border:2px solid #0E0A18;border-radius:10px;background:#1C1730;box-shadow:0 0 0 2px rgba(182,242,63,.5),0 8px 18px rgba(0,0,0,.4);cursor:pointer;display:grid;place-items:center;opacity:.75;transition:opacity .15s,transform .15s}',
    '.psb-tab:hover,.psb-tab:focus-visible{opacity:1;transform:translateY(-2px)}',
    '.psb-tab canvas{width:32px;height:36px;image-rendering:pixelated}',
    '.psb-sr{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}',
    '@media print{.psb,.psb-fx,.psb-bubble,.psb-tab,.psb-prop,.psb-target{display:none!important}}'
  ].join('\n');

  // --------------------------------------------------------------- actor --

  var ROOT, FX, BUBBLE, SR, TAB;
  var actors = [];

  function Actor(opts) {
    this.main = !!opts.main;
    this.scale = opts.scale;
    this.acc = opts.acc || '';
    this.stage = opts.stage || 0;
    this.pal = opts.pal || basePal();
    this.flower = opts.flower;
    this.x = opts.x; this.y = opts.y || 0; this.vx = 0; this.vy = 0;
    this.dir = opts.dir || -1;
    this.air = false;
    this.sink = 0; this.sinkTo = 0;
    this.act = null;
    this.mood = null; this.moodUntil = 0;
    this.blinkAt = now() + rnd(1500, 4000); this.blinkUntil = 0;
    this.look = { x: 0, y: 0 };
    this.t = 0; this.walkT = 0; this.rot = 0; this.sx = 1; this.sy = 1; this.shake = 0; this.tilt = 0;
    this.f = { oy: 0, feet: 0, eyes: 'open', mouth: 'smile', blush: false, leaf: 'mid', leafR: '', look: this.look, t: 0 };
    this.key = '';
    this.wrap = el('div', 'psb-actor');
    this.shadow = el('div', 'psb-shadow');
    this.btn = el(opts.main ? 'button' : 'div', 'psb-body');
    this.cv = document.createElement('canvas');
    this.cv.width = W; this.cv.height = H;
    this.ctx = this.cv.getContext('2d');
    this.btn.appendChild(this.cv);
    if (opts.main) {
      this.btn.type = 'button';
      this.btn.setAttribute('aria-label', 'Sprout, your Pixelsprout buddy. Press to play with Sprout.');
    } else {
      this.btn.style.pointerEvents = 'none';
    }
    this.wrap.appendChild(this.shadow);
    this.wrap.appendChild(this.btn);
    ROOT.appendChild(this.wrap);
    this.resize();
  }
  Actor.prototype.resize = function () {
    this.scale = small() ? 2 : 3;
    var s = this.scale;
    this.cv.style.width = W * s + 'px';
    this.cv.style.height = H * s + 'px';
    this.btn.style.width = W * s + 'px';
    this.btn.style.height = H * s + 'px';
    this.shadow.style.width = 14 * s + 'px';
  };
  Actor.prototype.w = function () { return W * this.scale; };
  Actor.prototype.h = function () { return H * this.scale; };
  Actor.prototype.setMood = function (m, ms) { this.mood = m; this.moodUntil = now() + (ms || 1200); };
  Actor.prototype.screenRect = function () {
    var s = this.scale, left = this.x - W * s / 2, top = groundY() - this.y - H * s + this.sink;
    return { left: left + 8 * s, right: left + 24 * s, top: top + 10 * s, bottom: top + H * s, cx: this.x, headY: top + 12 * s };
  };
  Actor.prototype.hop = function (v) { if (!this.air) { this.vy = v || 420; this.air = true; this.sy = 1.15; this.sx = 0.9; } };

  // Face/leaf/feet for the current state.
  Actor.prototype.frame = function (tm) {
    var f = this.f, a = this.act, moving = Math.abs(this.vx) > 5 && !this.air;
    f.t = Math.floor(tm / 260) % 2;
    f.oy = 0; f.feet = 0; f.leaf = 'mid'; f.leafR = ''; f.blush = false; f.eyes = 'open'; f.mouth = 'smile';
    if (moving) {
      var ph = Math.floor(this.walkT * 8) % 4;
      f.feet = ph === 1 ? 1 : ph === 3 ? 2 : 0;
      f.oy = ph % 2 ? -1 : 0;
      f.leaf = ph < 2 ? 'up' : 'mid';
    } else if (!this.air) {
      f.oy = Math.floor(tm / 700) % 2 ? 0 : 0;
      f.leaf = Math.floor(tm / 1400) % 2 ? 'mid' : 'up';
    }
    if (this.air) { f.leaf = this.vy > 0 ? 'down' : 'up'; f.feet = 3; f.eyes = 'wide'; f.mouth = 'open'; }
    if (a && a.type === 'drag') { f.feet = f.t ? 1 : 2; f.leaf = f.t ? 'up' : 'down'; f.eyes = 'wide'; f.mouth = 'open'; }
    if (a && a.type === 'sleep') { f.eyes = 'sleep'; f.mouth = 'sleep'; f.leaf = 'down'; f.oy = Math.floor(tm / 1100) % 2; }
    if (a && a.type === 'sit') { f.oy = 1; }
    if (a && a.type === 'watch') { f.oy = 1; f.mouth = 'smile'; }
    if (a && a.type === 'dance') { f.oy = f.t; f.leaf = f.t ? 'up' : 'down'; f.leafR = f.t ? 'down' : 'up'; f.eyes = 'happy'; f.mouth = 'grin'; f.feet = f.t ? 1 : 2; }
    if (a && a.type === 'dig') { f.oy = f.t; f.eyes = 'angry'; f.mouth = 'flat'; f.leaf = f.t ? 'up' : 'down'; }
    if (a && a.type === 'shiver') { f.eyes = 'wide'; f.mouth = 'wavy'; f.leaf = 'down'; }
    if (a && a.type === 'zoom') { f.eyes = 'angry'; f.mouth = 'grin'; f.leaf = 'down'; f.leafR = 'down'; }
    // mood overrides face
    if (this.mood && tm < this.moodUntil) {
      var M = {
        happy: ['happy', 'grin', true], love: ['love', 'grin', true], dizzy: ['dizzy', 'wavy', false], wow: ['wide', 'o', false],
        star: ['star', 'grin', true], proud: ['happy', 'smile', true], angry: ['angry', 'flat', false], cat: ['happy', 'cat', true],
        scared: ['wide', 'wavy', false], think: ['open', 'flat', false], fang: ['angry', 'fang', false], sleepy: ['blink', 'o', false]
      }[this.mood];
      if (M) { f.eyes = M[0]; f.mouth = M[1]; f.blush = M[2]; }
      if (this.mood === 'think') { this.look.x = 1; this.look.y = 0; }
    } else if (this.mood) this.mood = null;
    if (MODE === 'spooky' && f.mouth === 'smile') f.mouth = 'fang';
    if (MODE === 'cute' && f.mouth === 'smile') f.mouth = 'cat';
    // blink
    if (f.eyes === 'open') {
      if (tm > this.blinkAt) { this.blinkUntil = tm + 120; this.blinkAt = tm + rnd(2200, 5200); }
      if (tm < this.blinkUntil) f.eyes = 'blink';
    }
    f.look = this.look;
  };
  Actor.prototype.draw = function (tm) {
    this.frame(tm);
    var f = this.f;
    var key = [f.oy, f.feet, f.eyes, f.mouth, f.blush, f.leaf, f.leafR, this.look.x, this.look.y, f.t, this.stage, this.acc, this.palKey || ''].join('|');
    if (key !== this.key) { this.key = key; render(this); }
    var s = this.scale, w = W * s, h = H * s;
    var gx = this.x - w / 2, gy = groundY() - this.y - h + this.sink;
    var shakeX = this.shake > 0 ? (Math.random() - 0.5) * 4 : 0;
    this.wrap.style.transform = 'translate3d(' + Math.round(gx + shakeX) + 'px,' + Math.round(gy) + 'px,0)';
    this.cv.style.transform = 'scale(' + (this.dir > 0 ? -1 : 1) * this.sx.toFixed(3) + ',' + this.sy.toFixed(3) + ') rotate(' + (this.rot * (this.dir > 0 ? -1 : 1)).toFixed(1) + 'deg)';
    var sh = clamp(1 - this.y / 300, 0.25, 1);
    this.shadow.style.transform = 'translateX(-50%) translateY(' + Math.round(this.y - this.sink) + 'px) scale(' + sh.toFixed(2) + ')';
    this.shadow.style.opacity = this.sink > 10 ? '0' : String(sh * 0.9);
  };

  // ------------------------------------------------------------- world --

  function groundY() { return vh() - (small() ? 6 : 10); }

  var blockers = [];
  var blockersAt = 0;
  function refreshBlockers() {
    blockers = [];
    var list = document.querySelectorAll('.embed-frame-wrap, .stage iframe, .ad[data-ad], .ad, ins.adsbygoogle, .pse-offer, .sp-toasts, .toast.is-on, .toast.show');
    var gy = groundY(), band = gy - (main ? main.h() * 0.75 : 80);
    for (var i = 0; i < list.length; i++) {
      var r = list[i].getBoundingClientRect();
      if (!r.width || !r.height) continue;
      if (r.bottom > band && r.top < gy + 10 && r.right > 0 && r.left < vw()) blockers.push([r.left - 10, r.right + 10]);
    }
    blockersAt = now();
  }
  function freeRanges(hw) {
    var W0 = vw(), edge = 6, ranges = [[edge + hw, W0 - edge - hw]];
    blockers.forEach(function (b) {
      var next = [];
      ranges.forEach(function (r) {
        var lo = b[0] - hw, hi = b[1] + hw;
        if (hi <= r[0] || lo >= r[1]) { next.push(r); return; }
        if (lo > r[0]) next.push([r[0], lo]);
        if (hi < r[1]) next.push([hi, r[1]]);
      });
      ranges = next;
    });
    return ranges.filter(function (r) { return r[1] - r[0] >= 0; });
  }
  function nearestFree(x, hw) {
    var rs = freeRanges(hw), best = null, bd = 1e9;
    rs.forEach(function (r) { var cx = clamp(x, r[0], r[1]), d = Math.abs(cx - x); if (d < bd) { bd = d; best = cx; } });
    return best;
  }
  function randomFree(hw, near, span) {
    var rs = freeRanges(hw);
    if (!rs.length) return null;
    if (near != null) {
      var opts = rs.map(function (r) { var lo = Math.max(r[0], near - span), hi = Math.min(r[1], near + span); return hi >= lo ? [lo, hi] : null; }).filter(Boolean);
      if (opts.length) { var o = pick(opts); return rnd(o[0], o[1]); }
    }
    var tot = rs.reduce(function (t, r) { return t + (r[1] - r[0]) + 1; }, 0), k = Math.random() * tot;
    for (var i = 0; i < rs.length; i++) { var len = rs[i][1] - rs[i][0] + 1; if (k < len) return rs[i][0] + k; k -= len; }
    return rs[0][0];
  }

  // ----------------------------------------------------------- particles --

  var parts = [];
  function particle(name, x, y, o) {
    if (!FX || parts.length > 90) return null;
    o = o || {};
    var sp = name ? sprite(name) : null, sc = o.scale || (small() ? 2 : 3), e;
    if (o.text != null) { e = el('span', 'psb-txt'); e.textContent = o.text; if (o.color) e.style.color = o.color; if (o.size) e.style.fontSize = o.size + 'px'; }
    else if (o.line) { e = el('span', 'psb-line'); e.style.width = o.line + 'px'; }
    else if (o.color && !sp) { e = el('span', 'psb-p'); e.style.width = (o.w || 3) * sc + 'px'; e.style.height = (o.h || 3) * sc + 'px'; e.style.background = o.color; }
    else { e = el('span', 'psb-p'); e.style.width = sp.w * sc + 'px'; e.style.height = sp.h * sc + 'px'; e.style.backgroundImage = 'url(' + sp.url + ')'; }
    FX.appendChild(e);
    var p = { e: e, x: x, y: y, vx: o.vx || 0, vy: o.vy || 0, g: o.g == null ? 0 : o.g, life: 0, max: o.life || 1, rot: o.rot || 0, vr: o.vr || 0, fade: o.fade !== false, sway: o.sway || 0, drag: o.drag || 0, orbit: o.orbit };
    parts.push(p);
    return p;
  }
  function burst(name, x, y, n, o) {
    o = o || {};
    for (var i = 0; i < n; i++) {
      var ang = o.up ? rnd(-Math.PI * 0.9, -Math.PI * 0.1) : rnd(0, Math.PI * 2), sp = rnd(o.min || 120, o.max || 320);
      particle(name, x, y, { vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp, g: o.g == null ? 600 : o.g, life: rnd(0.6, o.life || 1.1), vr: rnd(-360, 360), scale: o.scale, color: o.color && (typeof o.color === 'string' ? o.color : pick(o.color)), w: o.w, h: o.h });
    }
  }
  function floatText(t, x, y, color, size) { particle(null, x, y, { text: t, vy: -70, life: 1.3, color: color, size: size }); }
  function confetti(x, y, n) { burst(null, x, y, n || 24, { up: true, min: 220, max: 520, g: 900, color: ['#B6F23F', '#FFD84A', '#F58FC0', '#5FE3F0', '#B79CFF', '#FF9F43'], w: 2, h: 3, life: 1.6 }); }
  function updateParticles(dt) {
    for (var i = parts.length - 1; i >= 0; i--) {
      var p = parts[i];
      p.life += dt;
      if (p.life >= p.max) { p.e.remove(); parts.splice(i, 1); continue; }
      if (p.orbit) {
        var o = p.orbit, ang = o.a + p.life * o.s;
        p.x = o.cx() + Math.cos(ang) * o.r; p.y = o.cy() + Math.sin(ang) * o.r * 0.35;
      } else {
        p.vy += p.g * dt; if (p.drag) { p.vx *= (1 - p.drag * dt); p.vy *= (1 - p.drag * dt); }
        p.x += p.vx * dt + (p.sway ? Math.sin(p.life * 5) * p.sway * dt : 0); p.y += p.vy * dt;
      }
      p.rot += p.vr * dt;
      var k = p.life / p.max;
      p.e.style.transform = 'translate3d(' + Math.round(p.x) + 'px,' + Math.round(p.y) + 'px,0) rotate(' + Math.round(p.rot) + 'deg)';
      if (p.fade) p.e.style.opacity = k > 0.65 ? String(1 - (k - 0.65) / 0.35) : '1';
    }
  }

  // --------------------------------------------------------------- sound --

  var AC = null;
  function tone(freq, dur, type, vol, when, slide) {
    if (!S.sound || playing) return;
    try {
      if (!AC) { var A = window.AudioContext || window.webkitAudioContext; if (!A) return; AC = new A(); }
      if (AC.state === 'suspended') AC.resume();
      var t0 = AC.currentTime + (when || 0), o = AC.createOscillator(), g = AC.createGain();
      o.type = type || 'square'; o.frequency.setValueAtTime(freq, t0);
      if (slide) o.frequency.exponentialRampToValueAtTime(slide, t0 + dur);
      g.gain.setValueAtTime(vol || 0.035, t0); g.gain.exponentialRampToValueAtTime(0.0005, t0 + dur);
      o.connect(g); g.connect(AC.destination); o.start(t0); o.stop(t0 + dur + 0.02);
    } catch (e) { /* audio blocked */ }
  }
  function sfx(name) {
    switch (name) {
      case 'boop': tone(520, 0.08); tone(780, 0.1, 'square', 0.03, 0.07); break;
      case 'jump': tone(300, 0.18, 'square', 0.03, 0, 900); break;
      case 'coin': tone(988, 0.07); tone(1319, 0.22, 'square', 0.03, 0.07); break;
      case 'pop': tone(660, 0.06, 'triangle', 0.06, 0, 1200); break;
      case 'hit': tone(180, 0.12, 'sawtooth', 0.04, 0, 60); break;
      case 'up': [523, 659, 784, 1047].forEach(function (f, i) { tone(f, 0.12, 'square', 0.03, i * 0.08); }); break;
      case 'vroom': tone(90, 0.5, 'sawtooth', 0.035, 0, 320); break;
      case 'spooky': tone(220, 0.6, 'triangle', 0.04, 0, 140); break;
      case 'dig': tone(140, 0.06, 'triangle', 0.05); break;
      case 'note': tone(pick([523, 587, 659, 784, 880]), 0.16, 'triangle', 0.05); break;
      case 'bonk': tone(140, 0.15, 'square', 0.03, 0, 90); break;
    }
  }

  // -------------------------------------------------------------- bubble --

  var bubbleTimer = 0, bubbleHold = false, bubbleUser = false, bubbleUntil = 0, bubbleActs = [];
  function say(html, o) {
    o = o || {};
    if (!BUBBLE || hiddenNow()) return false;
    if (main && main.sinkTo > 0) return false; // sunk to make room for the game: no bubble over it
    if (!o.user && (S.quiet || playing || (bubbleUser && now() < bubbleUntil))) return false;
    var acts = o.actions || [];
    bubbleActs = acts;
    var h = '<p>' + html + '</p>';
    if (acts.length) {
      h += '<div class="psb-acts">' + acts.map(function (a, i) {
        var cls = 'psb-act' + (a.secondary ? ' psb-act--2' : '');
        var img = a.img ? '<img src="' + esc(a.img) + '" alt="" width="22" height="22" loading="lazy">' : '';
        if (a.href) return '<a class="' + cls + '" href="' + esc(a.href) + '" data-i="' + i + '"' + (a.surprise ? ' data-surprise' : '') + '>' + img + esc(a.label) + '</a>';
        return '<button type="button" class="' + cls + '" data-i="' + i + '">' + img + esc(a.label) + '</button>';
      }).join('') + '</div>';
    }
    if (o.foot) {
      h += '<div class="psb-foot"><span>' + esc(friendLabel()) + '</span>' +
        '<button type="button" class="psb-ico" data-ctl="sound" aria-pressed="' + (S.sound ? 'true' : 'false') + '" title="Sound effects" aria-label="Sound effects">' + (S.sound ? '🔊' : '🔈') + '</button>' +
        '<button type="button" class="psb-ico" data-ctl="quiet" aria-pressed="' + (S.quiet ? 'true' : 'false') + '" title="Quiet mode: Sprout only talks when you click" aria-label="Quiet mode">🤫</button>' +
        '<button type="button" class="psb-ico" data-ctl="hide" title="Hide Sprout" aria-label="Hide Sprout">✕</button></div>';
    }
    h += '<span class="psb-tail" aria-hidden="true"></span>';
    BUBBLE.innerHTML = h;
    BUBBLE.classList.add('is-on');
    bubbleUser = !!o.user;
    var ms = o.ms || (2600 + html.replace(/<[^>]+>/g, '').length * 45 + (acts.length ? 4500 : 0) + (o.foot ? 2500 : 0));
    bubbleUntil = now() + ms;
    clearTimeout(bubbleTimer);
    bubbleTimer = setTimeout(hideBubbleSoon, ms);
    if (o.user && SR) SR.textContent = html.replace(/<[^>]+>/g, '');
    if (!o.user) { sess.lines++; persistSess(); }
    positionBubble();
    return true;
  }
  function hideBubbleSoon() { if (bubbleHold) { bubbleTimer = setTimeout(hideBubbleSoon, 800); return; } hideBubble(); }
  function hideBubble() { if (!BUBBLE) return; BUBBLE.classList.remove('is-on'); bubbleUser = false; clearTimeout(bubbleTimer); }
  function positionBubble() {
    if (!BUBBLE || !main || !BUBBLE.classList.contains('is-on')) return;
    var r = main.screenRect(), bw = BUBBLE.offsetWidth, bh = BUBBLE.offsetHeight;
    var x = clamp(r.cx - bw / 2, 8, vw() - bw - 8), y = r.headY - bh - 16;
    var below = false;
    if (y < 8) { y = r.bottom + 14; below = true; }
    BUBBLE.style.transform = '';
    BUBBLE.style.left = Math.round(x) + 'px';
    BUBBLE.style.top = Math.round(y) + 'px';
    var tail = BUBBLE.querySelector('.psb-tail');
    if (tail) {
      tail.style.left = Math.round(clamp(r.cx - x - 7, 10, bw - 24)) + 'px';
      tail.style.display = below ? 'none' : '';
    }
  }

  // -------------------------------------------------------- friendship --

  var STAGES = [0, 25, 80, 180, 350];
  var STAGE_NAMES = ['Seedling', 'Sprout', 'Sapling', 'Budding', 'In bloom'];
  function stageFor(fp) { var s = 0; while (s + 1 < STAGES.length && fp >= STAGES[s + 1]) s++; return s; }
  function friendLabel() {
    var s = stageFor(S.fp), next = STAGES[s + 1];
    return STAGE_NAMES[s] + (next ? ' · ' + Math.max(0, next - S.fp) + ' to grow' : ' · fully grown');
  }
  function addFriend(n, capped) {
    if (capped) { if (S.cn >= 40) return; S.cn += n; }
    var before = stageFor(S.fp);
    S.fp += n;
    var after = stageFor(S.fp);
    persist();
    if (after > before && main) {
      S.stage = after; persist();
      setTimeout(function () { growUp(after); }, 700);
    }
  }
  function growUp(st) {
    main.stage = st; main.key = '';
    main.hop(560); main.setMood('star', 2200);
    var r = main.screenRect();
    confetti(r.cx, r.headY, 34); burst('leaf', r.cx, r.headY, 10, { up: true, g: 300 });
    sfx('up');
    say('I grew! I\'m now <b>' + STAGE_NAMES[st] + '</b>. 🌿 Thanks for hanging out with me.', { user: true, ms: 6000 });
    track('buddy_interact', { buddy_action: 'grow', buddy_stage: st, buddy_mode: MODE, page_type: PAGE });
  }

  // ------------------------------------------------------------ recs ----

  var catCache = {};
  function catList(slug) {
    if (!slug || !window.fetch) return Promise.resolve([]);
    if (!catCache[slug]) {
      catCache[slug] = fetch('/assets/redesign/cat/' + slug + '.json', { credentials: 'same-origin' })
        .then(function (r) { if (!r.ok) throw r.status; return r.json(); })
        .then(function (d) { return Array.isArray(d) ? d : []; })
        .catch(function () { return []; });
    }
    return catCache[slug];
  }
  function recommend() {
    var slug = GENRE || pick(['puzzle', 'arcade', 'action', 'racing', 'sports', 'adventure']);
    return catList(slug).then(function (list) {
      if (!list.length && GENRE) return catList('arcade');
      return list;
    }).then(function (list) {
      var pool = list.filter(function (g) { return g && g.s && g.s !== GAME_SLUG; }).slice(0, 24);
      return pool.length ? pick(pool) : null;
    });
  }
  function surpriseAct(label) { return { label: label || '🎲 Surprise me', href: '/all-games/', surprise: true, cta: 'surprise' }; }
  function gameAct(g, label) { return { label: label || ('Play ' + g.t), href: '/games/' + g.s + '.html', img: g.i, cta: 'rec' }; }

  // ---------------------------------------------------------- state ----

  var main = null, twin = null;
  var playing = false, playStart = 0, playedSec = 0, afterPlayShown = false;
  var lastActivity = now(), lastScrollY = window.scrollY || 0, scrollSpeed = 0;
  var pointer = { x: -1, y: -1, t: 0 };
  var clicks = [];
  var drag = null, suppressClick = false;
  var props = [];
  var running = false, lastT = 0, raf = 0;
  var hidden = !!S.hidden;
  var interacted = false;
  function hiddenNow() { return hidden || !!document.fullscreenElement || !!document.webkitFullscreenElement; }

  // ------------------------------------------------------------- actions --

  function startAct(a, type, o) {
    a.act = { type: type, t: 0 };
    if (o) for (var k in o) a.act[k] = o[k];
    return a.act;
  }
  function walkTo(a, x, speed) { startAct(a, 'walk', { tx: x, speed: speed || rnd(55, 85) }); }

  function brain(a, dt) {
    if (a.act || a.air) return;
    if (reduced()) { startAct(a, 'idle', { dur: 999 }); return; }
    var hw = a.scale * 8;
    if (a !== main) { // twin
      var tx = randomFree(hw, main.x, 220);
      if (tx != null && Math.random() < 0.6) walkTo(a, tx, rnd(70, 110)); else startAct(a, 'idle', { dur: rnd(0.8, 2) });
      return;
    }
    if (playing) { startAct(a, 'watch', { dur: 4 }); return; }
    var idleFor = (now() - lastActivity) / 1000;
    if (idleFor > 45 && !bubbleUser) { startAct(a, 'sleep', { dur: 9999 }); a.setMood('sleepy', 900); return; }
    var r = Math.random(), mobile = small();
    if (fine && pointer.t && now() - pointer.t < 1500 && pointer.y > groundY() - 220 && Math.abs(pointer.x - a.x) > 60 && r < 0.5) {
      var px = nearestFree(pointer.x, hw);
      if (px != null) { walkTo(a, px, 95); return; }
    }
    if (r < (mobile ? 0.18 : 0.42)) {
      var tx2 = randomFree(hw, mobile ? a.x : null, mobile ? 90 : 0);
      if (tx2 != null) { walkTo(a, tx2); return; }
    }
    if (r < 0.5) { a.hop(rnd(260, 380)); sfx('jump'); return; }
    if (r < 0.62) { startAct(a, 'sit', { dur: rnd(3, 6) }); return; }
    if (r < 0.7) { flourish(a); return; }
    startAct(a, 'idle', { dur: rnd(1.6, 4), lookAround: Math.random() < 0.6 });
  }

  function flourish(a) {
    var r = a.screenRect();
    switch (MODE) {
      case 'puzzle': a.setMood('think', 1800); particle('q', r.cx + 18, r.headY - 10, { vy: -40, life: 1.4 }); break;
      case 'music': startAct(a, 'dance', { dur: 2 }); break;
      case 'spooky': startAct(a, 'shiver', { dur: 0.8 }); break;
      case 'cute': a.setMood('cat', 1500); particle('heart', r.cx, r.headY - 6, { vy: -50, life: 1.2, sway: 30 }); break;
      case 'sports': a.hop(300); break;
      case 'festive': burst('snow', r.cx, r.headY - 20, 6, { up: true, g: 80, min: 30, max: 90, life: 2 }); break;
      default:
        if (DECEMBER && Math.random() < 0.5) { burst('snow', r.cx, r.headY - 20, 6, { up: true, g: 80, min: 30, max: 90, life: 2 }); break; }
        a.setMood('happy', 1200); startAct(a, 'idle', { dur: 1.4, lookAround: true });
    }
  }

  // ----------------------------------------------------------- props ----

  function addProp(kind, x, y, o) {
    var sp = sprite(kind), sc = small() ? 2 : 3, e = el('div', 'psb-prop');
    e.style.width = sp.w * sc + 'px'; e.style.height = sp.h * sc + 'px'; e.style.backgroundImage = 'url(' + sp.url + ')';
    document.body.appendChild(e);
    var p = { kind: kind, e: e, x: x, y: y, vx: 0, vy: 0, w: sp.w * sc, h: sp.h * sc, rot: 0, born: now(), touched: now(), ground: false };
    if (o) for (var k in o) p[k] = o[k];
    props.push(p);
    return p;
  }
  function removeProp(p) { p.e.remove(); var i = props.indexOf(p); if (i >= 0) props.splice(i, 1); }
  function updateProps(dt) {
    var gy = groundY(), W0 = vw(), tm = now();
    for (var i = props.length - 1; i >= 0; i--) {
      var p = props[i];
      if (p.kind === 'ball') {
        p.vy += 1500 * dt; p.x += p.vx * dt; p.y += p.vy * dt;
        if (p.x < 0) { p.x = 0; p.vx = Math.abs(p.vx) * 0.7; }
        if (p.x + p.w > W0) { p.x = W0 - p.w; p.vx = -Math.abs(p.vx) * 0.7; }
        if (p.y + p.h >= gy) {
          p.y = gy - p.h;
          if (p.vy > 120) { if (p.juggles > 1) endJuggle(p); p.juggles = 0; sfx('bonk'); }
          p.vy = p.vy > 120 ? -p.vy * 0.55 : 0; p.vx *= 0.985; p.ground = Math.abs(p.vy) < 1;
        } else p.ground = false;
        p.rot += p.vx * dt * 3;
        if (main && p.ground && Math.abs(p.vx) < 40 && !main.act && !main.air && tm - p.kicked > 1500) {
          var bx = p.x + p.w / 2;
          if (Math.abs(bx - main.x) > 24) walkTo(main, bx - Math.sign(bx - main.x) * 22, 120);
          else { p.vy = -rnd(520, 700); p.vx = (vw() / 2 - bx) > 0 ? rnd(80, 200) : -rnd(80, 200); p.kicked = tm; main.hop(240); sfx('pop'); }
        }
        if (tm - p.touched > 25000) { p.e.style.transition = 'opacity .4s'; p.e.style.opacity = '0'; if (tm - p.touched > 25500) removeProp(p); }
      } else if (p.kind === 'block' || p.kind === 'pancake' || p.kind === 'burnt' || p.free) {
        if (p.fall) {
          p.vy += 1600 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.rot += p.vr * dt;
          if (p.land && p.y >= p.land) { p.y = p.land; p.fall = false; p.vx = 0; p.vy = 0; p.rot = 0; if (p.onLand) p.onLand(p); }
          if (p.y > gy + 40) { removeProp(p); continue; }
        }
        if (p.ttl && tm - p.born > p.ttl) { removeProp(p); continue; }
      }
      p.e.style.transform = 'translate3d(' + Math.round(p.x) + 'px,' + Math.round(p.y) + 'px,0) rotate(' + Math.round(p.rot) + 'deg)';
    }
  }

  // ----------------------------------------------------------- genre ----

  var RIDDLES = [
    ['What has keys but can\'t open locks?', 'A keyboard (or a piano).'],
    ['The more you take, the more you leave behind. What are they?', 'Footsteps.'],
    ['What has a head and a tail but no body?', 'A coin.'],
    ['What gets wetter the more it dries?', 'A towel.'],
    ['I have cities, but no houses. Forests, but no trees. What am I?', 'A map.'],
    ['What can you catch but not throw?', 'A cold.'],
    ['What has one eye but can\'t see?', 'A needle.'],
    ['What goes up but never comes down?', 'Your age.'],
    ['What has many teeth but can\'t bite?', 'A comb.'],
    ['What runs but never walks?', 'A river (or water).'],
    ['What has hands but can\'t clap?', 'A clock.'],
    ['What word is spelled wrong in every dictionary?', '"Wrong". Got you!']
  ];
  var FACTS = [
    'Fun fact: <b>Tetris</b> was created in 1984 by Alexey Pajitnov.',
    'Fun fact: <b>Pong</b> (1972) was Atari\'s first big arcade hit.',
    'Fun fact: one of the first video game Easter eggs was hidden in <b>Adventure</b> (1980) by Warren Robinett.',
    'Fun fact: <b>Pac-Man</b> was called <b>Puck Man</b> when it first came out in Japan.',
    'Fun fact: the <b>Game Boy</b> launched in 1989.',
    'Fun fact: <b>Spacewar!</b> (1962) is one of the earliest computer games.',
    'Fun fact: sprites got their name because they float above the background, like little spirits. Like me!',
    'Fun fact: a <b>pixel</b> is short for "picture element". I\'m made of 400 of them.'
  ];
  var FINDS = [
    { id: 'clover', name: 'Lucky Clover', w: 22 }, { id: 'acorn', name: 'Golden Acorn', w: 20 }, { id: 'bone', name: 'Dino Fossil', w: 16 },
    { id: 'key', name: 'Old Key', w: 14 }, { id: 'map', name: 'Treasure Map', w: 11 }, { id: 'pearl', name: 'Moon Pearl', w: 8 },
    { id: 'sapphire', name: 'Sapphire', w: 6 }, { id: 'ruby', name: 'Ruby', w: 3 }
  ];
  function weighted(list) { var t = list.reduce(function (s, x) { return s + x.w; }, 0), k = Math.random() * t; for (var i = 0; i < list.length; i++) { k -= list[i].w; if (k <= 0) return list[i]; } return list[0]; }

  var combo = { n: 0, at: 0 }, arcadeScore = 0, jumpChain = 0, strikeN = 0, strikeAt = 0, tower = [], shoot = null, riddleIdx = -1;

  var MODE_INFO = {
    default: { line: 'Hi! Click me, drag me, throw me. I bounce.' },
    puzzle: { name: 'Puzzle' }, racing: { name: 'Racing' }, shooter: { name: 'Shooter' }, sports: { name: 'Sports' },
    arcade: { name: 'Arcade' }, clicker: { name: 'Clicker' }, platformer: { name: 'Platformer' }, fighting: { name: 'Action' },
    adventure: { name: 'Adventure' }, spooky: { name: 'Spooky' }, cute: { name: 'Cute' }, style: { name: 'Style' },
    builder: { name: 'Builder' }, cooking: { name: 'Cooking' }, music: { name: 'Music' }, multi: { name: 'Multiplayer' }, festive: { name: 'Festive' }
  };

  function genreClick(a) {
    var r = a.screenRect(), cx = r.cx, hy = r.headY, tm = now();
    switch (MODE) {
      case 'puzzle': {
        if (riddleIdx >= 0) {
          var rd = RIDDLES[riddleIdx]; riddleIdx = -1;
          a.setMood('happy', 1600); particle('bulb', cx - 4, hy - 30, { vy: -40, life: 1.2 }); sfx('up');
          say('<b>' + esc(rd[1]) + '</b>', { user: true, foot: true, actions: [{ label: 'Another riddle', fn: function () { genreClick(main); } }] });
          return;
        }
        riddleIdx = Math.floor(Math.random() * RIDDLES.length);
        a.setMood('think', 1600); particle('q', cx + 14, hy - 14, { vy: -50, life: 1.3 }); sfx('boop');
        say('Riddle time! 🧩 ' + esc(RIDDLES[riddleIdx][0]), { user: true, foot: true, actions: [{ label: 'Show answer', fn: function () { genreClick(main); } }] });
        return;
      }
      case 'racing': {
        if (a.act && a.act.type === 'zoom') return;
        a.setMood('angry', 600); sfx('vroom');
        burst('dust', cx - a.dir * 20, groundY() - 6, 8, { up: true, g: 200, min: 40, max: 120 });
        var dir = Math.random() < 0.5 ? -1 : 1;
        a.dir = dir;
        startAct(a, 'zoom', { rev: 0.45, speed: rnd(1150, 1500), dir: dir, startX: a.x, wrapped: false, t0: 0 });
        say('Vroom! Timing my lap… 🏁', { user: true, ms: 2600 });
        return;
      }
      case 'shooter': {
        if (shoot) return;
        say('Target practice? <b>5 targets, 6 seconds.</b> 🎯', { user: true, foot: true, actions: [{ label: 'Start', fn: startTargets }, { label: 'Nah', secondary: true, fn: hideBubble }] });
        a.setMood('angry', 1000); sfx('boop');
        return;
      }
      case 'sports': {
        var ball = props.filter(function (p) { return p.kind === 'ball'; })[0];
        if (!ball) {
          ball = addProp('ball', cx - 12, hy - 30, { vx: rnd(-60, 60), vy: -650, juggles: 0, kicked: tm });
          ball.e.classList.add('is-hit');
          ball.e.addEventListener('pointerdown', function (ev) { ev.preventDefault(); kickBall(ball, ev); });
          a.hop(300); sfx('pop');
          say('Keepy-uppy! Tap the ball to keep it in the air. ⚽' + (S.juggle ? ' Best: <b>' + S.juggle + '</b>' : ''), { user: true, foot: true });
        } else { ball.vy = -700; ball.vx = rnd(-200, 200); ball.touched = tm; a.hop(260); sfx('pop'); }
        return;
      }
      case 'arcade': {
        if (tm - combo.at < 1000) combo.n = Math.min(combo.n + 1, 8); else combo.n = 1;
        combo.at = tm;
        var pts = 100 * combo.n; arcadeScore += pts;
        floatText('+' + pts + (combo.n > 1 ? ' x' + combo.n : ''), cx - 20, hy - 20, combo.n > 3 ? '#FFD84A' : '#B6F23F');
        burst('spark', cx, hy, 4 + combo.n, { g: 0, min: 80, max: 200, life: 0.6 });
        sfx('coin');
        if (!a.power || tm > a.power) { a.power = tm + 3200; a.hop(380); }
        else a.power = tm + 3200;
        var hi = arcadeScore > S.arcade;
        if (hi) { S.arcade = arcadeScore; persist(); }
        say('<span class="psb-mono">SCORE ' + fmt(arcadeScore) + (hi ? ' · NEW HIGH!' : ' · HI ' + fmt(S.arcade)) + '</span><br>Click fast for combos! ⚡', { user: true, ms: 2600 });
        return;
      }
      case 'clicker': {
        var n = ri(3, 6);
        burst('coin', cx, hy, n, { up: true, min: 180, max: 380, g: 1100, life: 1.2 });
        S.coins++; persist(); sfx('coin');
        a.hop(160); a.sy = 0.85; a.sx = 1.12;
        floatText('+1', cx + 10, hy - 16, '#FFD84A');
        var ms = { 10: 'Ten coins! Shiny. ✨', 50: 'Fifty! <b>Golden leaves unlocked.</b> 🌟', 100: 'A hundred coins! I\'m rich. (They buy nothing. Still rich.)', 250: '250! Is this a tycoon game now?', 500: 'FIVE HUNDRED. You are a professional clicker.', 1000: '1,000 coins. Legendary. 🏆' }[S.coins];
        if (S.coins === 50) { goldLeaves(a); }
        if (ms) { confetti(cx, hy, 30); sfx('up'); a.setMood('star', 1800); }
        say(ms || ('🪙 <b>' + fmt(S.coins) + '</b> Sprout coins'), { user: true, ms: ms ? 4200 : 1800 });
        return;
      }
      case 'platformer': {
        if (!a.air) { jumpChain = 1; a.hop(640); a.spin = 360; sfx('jump'); floatText('JUMP!', cx - 18, hy - 20); }
        else if (jumpChain < 3) { jumpChain++; a.vy = 560; a.spin += 360; sfx('jump'); floatText(jumpChain === 2 ? 'DOUBLE!' : 'TRIPLE!', cx - 24, hy - 20, '#FFD84A'); burst('dust', cx, r.bottom, 6, { g: 300, min: 60, max: 140 }); }
        return;
      }
      case 'fighting': {
        if (tm - strikeAt < 900) strikeN++; else strikeN = 1;
        strikeAt = tm;
        startAct(a, 'strike', { dur: 0.28, from: a.x });
        a.setMood('angry', 700); sfx('hit');
        var word = pick(['HI-YA!', 'POW!', 'WHAM!', 'HYAH!', 'KA-POW!']);
        burst('star', cx + a.dir * 40, hy + 10, 5, { g: 0, min: 60, max: 180, life: 0.5, scale: 2 });
        floatText(strikeN > 1 ? strikeN + ' HIT COMBO!' : word, cx - 30, hy - 26, strikeN > 2 ? '#FFD84A' : '#F6F7EE', strikeN > 2 ? 15 : 13);
        if (strikeN === 5) { confetti(cx, hy, 24); say('<b>5-hit combo!</b> Flawless. 🥋', { user: true, ms: 2500 }); }
        return;
      }
      case 'adventure': {
        if (a.act && a.act.type === 'dig') return;
        startAct(a, 'dig', { dur: 1.1 });
        say('Digging… ⛏️', { user: true, ms: 1300 });
        return;
      }
      case 'spooky': {
        startAct(a, 'shiver', { dur: 1.2 });
        flicker(); sfx('spooky');
        for (var b = 0; b < 3; b++) particle('bat', -30 - b * 40, rnd(80, vh() * 0.5), { vx: rnd(380, 520), vy: rnd(-40, 40), life: (vw() + 120) / 400, sway: 120, scale: small() ? 2 : 3 });
        say(pick(['D-d-did you hear that?!', 'I\'m not scared. <i>You\'re</i> scared.', 'Boo! …did that work?', 'Something\'s behind you. Kidding! Probably.', 'Leave the lights on, okay?']), { user: true, foot: true });
        return;
      }
      case 'cute': {
        a.setMood('love', 1600); a.hop(240);
        burst('heart', cx, hy, 6, { up: true, g: -60, min: 60, max: 160, life: 1.3 });
        sfx('boop');
        say(GENRE === 'dinosaur' ? 'RAWR! 🦖 (that means "you\'re awesome")' : pick(['Meow? 🐾', 'Purrrr…', 'Boop! You found my favourite spot.', 'I\'m 100% fluff. And dirt.']), { user: true, foot: true });
        return;
      }
      case 'style': {
        S.look = (S.look + 1) % LEAF_LOOKS.length; persist();
        applyLook(a.pal, S.look); a.palKey = 'look' + S.look; a.key = '';
        burst('spark', cx, hy, 12, { g: 0, min: 60, max: 220, life: 0.8 });
        a.setMood('star', 1400); a.spin = 360; a.hop(260); sfx('up');
        say('New look: <b>' + LEAF_LOOKS[S.look].name + '</b>! 💅', { user: true, foot: true });
        return;
      }
      case 'builder': {
        if (tower.length >= 6) {
          tower.forEach(function (p) { p.fall = true; p.vx = rnd(-160, 160); p.vy = -rnd(150, 380); p.vr = rnd(-400, 400); p.land = null; p.ttl = 0; });
          tower = []; a.setMood('wow', 1500); sfx('bonk');
          say('TIMBER! 🧱 Six blocks. Let\'s build it again.', { user: true, ms: 2600 });
          return;
        }
        var sc = small() ? 2 : 3, bs = 8 * sc, bx = a.x + a.dir * -1 * (W * sc / 2 + 4) - (a.dir > 0 ? -0 : bs);
        bx = clamp(a.x + 14 * sc, 4, vw() - bs - 4);
        if (bx + bs > vw() - 4 || a.x > vw() - 80) bx = a.x - 14 * sc - bs;
        var land = groundY() - bs * (tower.length + 1);
        var blk = addProp('block', bx, land - 120, { fall: true, vx: 0, vy: 0, vr: 0, land: land, free: true, ttl: 40000 });
        blk.onLand = function () { sfx('dig'); burst('dust', bx + bs / 2, land + bs, 4, { up: true, g: 300, min: 30, max: 90 }); };
        tower.push(blk); a.hop(200);
        S.tower = Math.max(S.tower, tower.length); persist();
        say('Block ' + tower.length + ' placed! 🏗️' + (tower.length === 5 ? ' One more…' : ''), { user: true, ms: 1800 });
        return;
      }
      case 'cooking': {
        var burnt = Math.random() < 0.15, sc2 = small() ? 2 : 3;
        var pk = addProp(burnt ? 'burnt' : 'pancake', a.x - 4 * sc2, r.headY - 10, { fall: true, vx: 0, vy: -720, vr: 720, land: r.headY - 14, free: true, ttl: 2600 });
        pk.onLand = function () { sfx('pop'); };
        S.flips++; persist(); a.hop(180); sfx('jump');
        say(burnt ? 'Oops… extra crispy. 🔥' : 'Flip #' + fmt(S.flips) + '! 🥞 Perfectly golden.', { user: true, ms: 2000 });
        return;
      }
      case 'music': {
        startAct(a, 'dance', { dur: 2.4 });
        [0, 0.25, 0.5, 0.75].forEach(function (d, i) { tone([523, 659, 784, 1047][i], 0.14, 'square', 0.03, d); });
        say(pick(['♪ Feel the beat!', '♫ Drop it!', '♪ Dance break!', '♫ Turn it up! (Sound is in the menu below.)']), { user: true, foot: true });
        return;
      }
      case 'multi': {
        if (twin) { highFive(); return; }
        spawnTwin();
        return;
      }
      case 'festive': default: {
        var opt = Math.random();
        a.setMood('happy', 1400);
        if (DECEMBER || MODE === 'festive') burst('snow', cx, hy - 10, 12, { up: true, g: 120, min: 60, max: 200, life: 2.2 });
        if (opt < 0.35) { a.spin = 360; a.hop(480); confetti(cx, hy, 16); sfx('jump'); }
        else { a.hop(260); burst('heart', cx, hy, 4, { up: true, g: -40, min: 50, max: 120 }); sfx('boop'); }
        defaultLine();
      }
    }
  }

  function defaultLine() {
    var lines = [];
    if (PAGE === 'home') lines.push(['5,000+ games here and I can\'t pick. Want me to choose for you?', [surpriseAct()]]);
    if (PAGE === 'game' && GAME_TITLE) lines.push(['Good choice. <b>' + esc(GAME_TITLE) + '</b> is a fun one. Tap the ♡ to save it.', []]);
    lines.push([pick(FACTS), [surpriseAct()]]);
    lines.push(['Drag me and let go. I\'m very bouncy. 🌱', []]);
    lines.push(['Each day you visit, I grow a little. Come back tomorrow!', [{ label: 'My progress', href: '/rewards/', secondary: true, cta: 'rewards' }]]);
    var l = pick(lines);
    say(l[0], { user: true, foot: true, actions: l[1] });
  }

  function goldLeaves(a) { a.pal.g = '#FFD84A'; a.pal.G = '#FFF3A6'; a.pal.d = '#C9961C'; a.palKey = 'gold'; a.key = ''; }

  function kickBall(ball, ev) {
    var tm = now();
    var px = ev.clientX, bx = ball.x + ball.w / 2;
    ball.vy = -rnd(620, 760); ball.vx = (bx - px) * 6 + rnd(-60, 60);
    ball.touched = tm;
    if (!ball.ground) {
      ball.juggles = (ball.juggles || 0) + 1;
      floatText(String(ball.juggles), bx - 4, ball.y - 10, ball.juggles >= 10 ? '#FFD84A' : '#F6F7EE', 15);
      if (ball.juggles > S.juggle) { S.juggle = ball.juggles; persist(); }
    } else ball.juggles = 0;
    sfx('pop'); interacted = true; lastActivity = tm;
    if (main) main.setMood('star', 600);
  }
  function endJuggle(ball) {
    var n = ball.juggles;
    if (n >= 3) say((n >= 10 ? '🔥 ' : '') + '<b>' + n + '</b> keepy-uppies!' + (n >= S.juggle ? ' New best!' : ' Best: ' + S.juggle), { user: true, ms: 2400 });
  }

  function startTargets() {
    if (shoot) return;
    hideBubble();
    var sc = small() ? 4 : 5, n = 5, hits = 0, t0 = now(), els = [];
    var sp = sprite('target'), sz = sp.w * sc;
    refreshBlockers();
    var frame = document.querySelector('.embed-frame-wrap');
    var fr = frame ? frame.getBoundingClientRect() : null;
    for (var i = 0; i < n; i++) {
      var tx, ty, tries = 0;
      do {
        tx = rnd(12, vw() - sz - 12); ty = rnd(90, vh() - sz - 140); tries++;
      } while (tries < 30 && fr && tx + sz > fr.left && tx < fr.right && ty + sz > fr.top && ty < fr.bottom);
      var b = el('button', 'psb-target');
      b.type = 'button'; b.setAttribute('aria-label', 'Target ' + (i + 1));
      b.style.width = sz + 'px'; b.style.height = sz + 'px'; b.style.backgroundImage = 'url(' + sp.url + ')';
      b.style.left = Math.round(tx) + 'px'; b.style.top = Math.round(ty) + 'px';
      b.style.animationDelay = (i * 0.12) + 's';
      (function (btn, x, y) {
        btn.addEventListener('click', function (ev) {
          ev.preventDefault(); ev.stopPropagation();
          hits++; btn.remove(); sfx('hit');
          burst(null, x + sz / 2, y + sz / 2, 10, { color: ['#E5484D', '#F6F7EE'], g: 500, min: 80, max: 260, w: 2, h: 2, life: 0.7 });
          floatText('+1', x + sz / 2 - 8, y, '#FFD84A');
          if (main) main.setMood('star', 500);
          if (hits === n) end();
        });
      })(b, tx, ty);
      document.body.appendChild(b); els.push(b);
    }
    var timer = setTimeout(end, 6000);
    function onKey(e) { if (e.key === 'Escape') end(); }
    document.addEventListener('keydown', onKey);
    shoot = { end: end };
    if (main) { main.setMood('angry', 6000); }
    function end() {
      if (!shoot) return;
      clearTimeout(timer); document.removeEventListener('keydown', onKey);
      els.forEach(function (e) { e.remove(); });
      var secs = ((now() - t0) / 1000).toFixed(1);
      shoot = null;
      var best = hits > S.targets; if (best) { S.targets = hits; persist(); }
      if (main) { main.setMood(hits >= 4 ? 'star' : 'proud', 2000); if (hits === n) { confetti(main.x, main.screenRect().headY, 30); sfx('up'); } }
      say(hits === n ? '🎯 <b>Perfect 5/5</b> in ' + secs + 's! Sharpshooter.' : '🎯 <b>' + hits + '/5</b> hits.' + (best ? ' New best!' : ' Best: ' + S.targets + '/5'), { user: true, foot: true, actions: [{ label: 'Again', fn: startTargets }] });
      track('buddy_interact', { buddy_action: 'targets_done', buddy_mode: MODE, page_type: PAGE, value: hits });
    }
  }

  function flicker() {
    if (reduced()) return;
    var f = el('div', 'psb-flicker'); document.body.appendChild(f);
    var seq = [0.9, 0, 0.7, 0, 0.5, 0], i = 0;
    (function step() { if (i >= seq.length) { f.remove(); return; } f.style.opacity = String(seq[i++]); setTimeout(step, 90); })();
  }

  function digFind(a) {
    var r = a.screenRect(), item = weighted(FINDS), isNew = !S.finds[item.id];
    S.finds[item.id] = (S.finds[item.id] || 0) + 1; persist();
    var have = FINDS.filter(function (f) { return S.finds[f.id]; }).length;
    particle(item.id, r.cx - 10, r.headY - 4, { vy: -260, g: 380, life: 1.6, scale: small() ? 3 : 4 });
    burst('spark', r.cx, r.headY - 20, 6, { g: 0, min: 40, max: 140, life: 0.7 });
    a.setMood(isNew ? 'star' : 'happy', 1800); sfx(isNew ? 'up' : 'coin');
    var msg = 'Found: <b>' + item.name + '</b>!' + (isNew ? ' ✨ New!' : '') + ' <span class="psb-mono">(' + have + '/' + FINDS.length + ')</span>';
    if (isNew && have === FINDS.length) { msg += '<br>Collection complete! You\'re a true explorer. 🗺️'; confetti(r.cx, r.headY, 40); }
    else if (item.id === 'ruby' && isNew) msg += '<br>Rare find! Only 1 in 30 digs.';
    say(msg, { user: true, foot: true, actions: [{ label: 'Dig again', fn: function () { genreClick(main); } }] });
  }

  function spawnTwin() {
    var sc = small() ? 2 : 3;
    var fromRight = main.x < vw() / 2;
    var pal = basePal(); applyLook(pal, 4); pal.dirt = '#6C5A8E'; pal.dirtD = '#54456F'; pal.dirtL = '#8573A8';
    twin = new Actor({ main: false, scale: sc, x: fromRight ? vw() + 60 : -60, dir: fromRight ? -1 : 1, pal: pal, stage: Math.max(1, main.stage), acc: '' });
    twin.palKey = 'twin';
    twin.leaveAt = now() + 22000;
    var tx = clamp(main.x + (fromRight ? 46 : -46) * (sc / 2), 30, vw() - 30);
    walkTo(twin, tx, 220);
    twin.act.onDone = function () { highFive(); };
    say('Player 2 has joined! 🎮', { user: true, ms: 2400 });
    sfx('up');
  }
  function highFive() {
    if (!twin) return;
    main.dir = twin.x > main.x ? 1 : -1; twin.dir = -main.dir;
    main.hop(420); twin.hop(420);
    main.setMood('happy', 1600); twin.setMood('happy', 1600);
    setTimeout(function () {
      if (!twin) return;
      var mx = (main.x + twin.x) / 2, my = main.screenRect().headY - 30;
      burst('star', mx, my, 6, { g: 200, min: 80, max: 220, scale: 2 });
      floatText('HIGH FIVE!', mx - 40, my - 10, '#FFD84A', 14); sfx('coin');
    }, 220);
    twin.leaveAt = now() + 22000;
  }

  // ------------------------------------------------------------ clicks ----

  function onActivate(viaKey) {
    if (!main) return;
    interacted = true; lastActivity = now();
    var tm = now();
    if (main.act && main.act.type === 'sleep') {
      main.act = null; main.setMood('wow', 900); main.hop(380); sfx('boop');
      particle('bang', main.x - 3, main.screenRect().headY - 26, { vy: -40, life: 0.9 });
      say(pick(['Huh?! I wasn\'t sleeping. I was… photosynthesizing.', 'Five more minutes…', 'Oh hi! I was dreaming about pixels.']), { user: true, ms: 2600 });
      return;
    }
    clicks.push(tm); clicks = clicks.filter(function (c) { return tm - c < 2500; });
    addFriend(1, true);
    var rapidOk = MODE === 'clicker' || MODE === 'arcade' || MODE === 'fighting' || MODE === 'platformer' || MODE === 'sports' || MODE === 'builder';
    if (!rapidOk && clicks.length >= 7) {
      clicks = [];
      main.setMood('dizzy', 2400); main.spin = 720; sfx('bonk');
      startDizzyStars(main, 2.4);
      say('Okay okay, I\'m dizzy! 😵 That tickles.', { user: true, ms: 2400 });
      track('buddy_interact', { buddy_action: 'tickle', buddy_mode: MODE, page_type: PAGE });
      return;
    }
    if (firstClick) { firstClick = false; track('buddy_interact', { buddy_action: 'first_click', buddy_mode: MODE, page_type: PAGE }); }
    else track('buddy_interact', { buddy_action: 'click', buddy_mode: MODE, page_type: PAGE });
    if (main.act && (main.act.type === 'sit' || main.act.type === 'idle' || main.act.type === 'watch' || main.act.type === 'walk')) main.act = null;
    genreClick(main);
  }
  var firstClick = true;

  function startDizzyStars(a, secs) {
    for (var i = 0; i < 3; i++) {
      particle('spark', 0, 0, { life: secs, fade: true, orbit: { cx: function () { return a.x - 6; }, cy: function () { return a.screenRect().headY - 14; }, r: 22, a: i * 2.1, s: 6 } });
    }
  }

  function onBubbleClick(e) {
    var t = e.target.closest ? e.target.closest('[data-i],[data-ctl]') : null;
    if (!t) return;
    lastActivity = now();
    var ctl = t.getAttribute('data-ctl');
    if (ctl === 'sound') { S.sound = S.sound ? 0 : 1; persist(); t.setAttribute('aria-pressed', S.sound ? 'true' : 'false'); t.textContent = S.sound ? '🔊' : '🔈'; if (S.sound) sfx('boop'); return; }
    if (ctl === 'quiet') { S.quiet = S.quiet ? 0 : 1; persist(); t.setAttribute('aria-pressed', S.quiet ? 'true' : 'false'); if (SR) SR.textContent = S.quiet ? 'Quiet mode on. Sprout only talks when you click.' : 'Quiet mode off.'; return; }
    if (ctl === 'hide') { e.preventDefault(); hideBuddy(); return; }
    var a = bubbleActs[+t.getAttribute('data-i')];
    if (!a) return;
    if (a.cta) { addFriend(2, true); track('buddy_cta', { buddy_cta: a.cta, buddy_mode: MODE, page_type: PAGE }); }
    if (a.fn) { e.preventDefault(); a.fn(); }
  }

  // ------------------------------------------------------- show / hide ----

  function hideBuddy() {
    hidden = true; S.hidden = 1; persist();
    hideBubble();
    if (shoot) shoot.end();
    props.slice().forEach(removeProp);
    if (twin) { twin.wrap.remove(); actors.splice(actors.indexOf(twin), 1); twin = null; }
    ROOT.style.display = 'none';
    showTab();
    track('buddy_hide', { buddy_mode: MODE, page_type: PAGE });
    if (SR) SR.textContent = 'Sprout is hidden. Use the Sprout button in the corner to bring Sprout back.';
  }
  function showTab() {
    if (!TAB) {
      TAB = el('button', 'psb-tab');
      TAB.type = 'button';
      TAB.setAttribute('aria-label', 'Bring back Sprout');
      TAB.title = 'Bring back Sprout';
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H;
      TAB.appendChild(cv);
      var fake = { ctx: cv.getContext('2d'), f: { oy: 0, feet: 0, eyes: 'blink', mouth: 'smile', blush: true, leaf: 'up', leafR: '', look: { x: 0, y: 0 }, t: 0 }, pal: basePal(), acc: '', stage: Math.max(1, stageFor(S.fp)) };
      render(fake);
      TAB.addEventListener('click', function () { showBuddy(); });
      document.body.appendChild(TAB);
    }
    TAB.style.display = '';
  }
  function showBuddy() {
    hidden = false; S.hidden = 0; persist();
    if (TAB) TAB.style.display = 'none';
    ROOT.style.display = '';
    main.x = clamp(vw() - 70, 40, vw() - 40); main.y = 0;
    emerge(main);
    setTimeout(function () { say('I\'m back! 🌱 Missed me?', { user: true, ms: 2400 }); }, 650);
    main.btn.focus({ preventScroll: true });
  }

  function emerge(a) {
    a.sink = a.h(); a.sinkTo = 0;
    startAct(a, 'emerge', { dur: 0.7 });
    var gy = groundY();
    setTimeout(function () { burst('dirt', a.x, gy - 4, 12, { up: true, g: 900, min: 120, max: 300, scale: small() ? 3 : 4 }); sfx('dig'); }, 120);
  }

  // ----------------------------------------------------------- update ----

  function updateActor(a, dt, tm) {
    var act = a.act, hw = a.scale * 8, W0 = vw();
    a.t += dt;
    // spring back squash/stretch
    a.sx += (1 - a.sx) * Math.min(1, dt * 12); a.sy += (1 - a.sy) * Math.min(1, dt * 12);
    if (a.spin) { var step = Math.min(a.spin, 900 * dt); a.rot += step; a.spin -= step; if (a.spin <= 0.5) { a.spin = 0; a.rot = 0; } }
    else if (!drag || drag.a !== a) a.rot += (a.tilt - a.rot) * Math.min(1, dt * 10);
    if (a.shake > 0) a.shake -= dt;
    // sinking (no room) and emerge
    a.sink += (a.sinkTo - a.sink) * Math.min(1, dt * 6);

    if (drag && drag.a === a) {
      a.x += (drag.x - a.x) * Math.min(1, dt * 25);
      a.y = clamp(groundY() - drag.y - drag.offY, 0, vh());
      a.tilt = clamp(drag.vx * 0.04, -30, 30); a.rot = a.tilt;
      return;
    }

    // physics
    if (a.air || a.y > 0 || a.vy !== 0) {
      a.air = true;
      a.vy -= 1700 * dt;
      a.y += a.vy * dt; a.x += a.vx * dt;
      var top = vh() - a.h() - 4;
      if (a.y > top) { a.y = top; a.vy = -Math.abs(a.vy) * 0.4; }
      if (a.x < hw) { a.x = hw; a.vx = Math.abs(a.vx) * 0.6; sfx('bonk'); }
      if (a.x > W0 - hw) { a.x = W0 - hw; a.vx = -Math.abs(a.vx) * 0.6; sfx('bonk'); }
      if (a.y <= 0) {
        var impact = -a.vy;
        a.y = 0;
        if (impact > 500 && a.thrown) {
          a.vy = impact * 0.42; a.vx *= 0.7; a.sy = 0.7; a.sx = 1.3;
          burst('dust', a.x, groundY() - 4, 6, { up: true, g: 400, min: 40, max: 140 });
          if (impact > 1100) { a.dizzyAfter = true; }
          sfx('bonk');
        } else {
          a.vy = 0; a.vx = 0; a.air = false; a.sy = 0.78; a.sx = 1.22;
          if (impact > 280) burst('dust', a.x, groundY() - 4, 4, { up: true, g: 400, min: 30, max: 90 });
          if (a.thrown) {
            a.thrown = false;
            if (a.dizzyAfter) { a.dizzyAfter = false; a.setMood('dizzy', 2200); startDizzyStars(a, 2.2); if (a === main) say(pick(['Wheee! …the room is spinning.', 'Again! No wait. Give me a second.', 'That was AWESOME. 😵']), { user: true, ms: 2400 }); addFriend(2, true); }
            else a.setMood('happy', 900);
          }
          jumpChain = 0;
        }
      }
      return;
    }

    if (!act) return;
    act.t += dt;
    switch (act.type) {
      case 'walk': {
        var dx = act.tx - a.x;
        if (Math.abs(dx) < 3) { a.vx = 0; var done = act.onDone; a.act = null; if (done) done(); break; }
        a.dir = dx > 0 ? 1 : -1;
        a.vx = a.dir * Math.min(act.speed, Math.abs(dx) * 4 + 20);
        a.x += a.vx * dt; a.walkT += dt * (act.speed / 70);
        if (act.t > 12) { a.vx = 0; a.act = null; }
        break;
      }
      case 'idle':
        a.vx = 0;
        if (act.lookAround && fine === false) { a.look.x = Math.floor(act.t * 1.2) % 2; }
        if (act.t > act.dur) a.act = null;
        break;
      case 'sit': case 'watch':
        a.vx = 0;
        if (act.t > act.dur) a.act = null;
        break;
      case 'sleep':
        a.vx = 0;
        if (act.t > 1.1) { act.t = 0; particle('z', a.x + 18, a.screenRect().headY - 10, { vx: 20, vy: -35, life: 1.8, sway: 20, scale: small() ? 1 : 2 }); }
        if (now() - lastActivity < 800) { a.act = null; a.setMood('wow', 700); a.hop(260); if (!S.quiet && !playing) say(pick(['Hm? Oh, hi! 👋', 'I\'m up! I\'m up!', 'Zzz… huh? You\'re back!']), { ms: 1800 }); }
        break;
      case 'emerge':
        if (act.t > act.dur) { a.act = null; a.sinkTo = 0; a.hop(300); a.setMood('happy', 1000); }
        break;
      case 'zoom': {
        if (act.t < act.rev) { a.shake = 0.05; if (Math.random() < 0.3) particle('dust', a.x - act.dir * 24, groundY() - 8, { vx: -act.dir * rnd(40, 120), vy: -rnd(20, 60), life: 0.5 }); break; }
        if (!act.t0) act.t0 = now();
        a.dir = act.dir; a.vx = act.dir * act.speed; a.x += a.vx * dt; a.walkT += dt * 4;
        if (Math.random() < 0.7) particle(null, a.x - act.dir * rnd(30, 60), groundY() - rnd(10, 60), { line: rnd(20, 50), vx: -act.dir * 100, life: 0.25 });
        if (!act.wrapped && (a.x > W0 + 40 || a.x < -40)) { act.wrapped = true; a.x = act.dir > 0 ? -40 : W0 + 40; }
        if (act.wrapped && ((act.dir > 0 && a.x >= act.startX) || (act.dir < 0 && a.x <= act.startX))) {
          a.x = act.startX; a.vx = 0; a.act = null; a.sx = 1.25; a.sy = 0.8;
          var lap = (now() - act.t0) / 1000, best = !S.lap || lap < S.lap;
          if (best) { S.lap = lap; persist(); }
          burst('dust', a.x, groundY() - 4, 8, { up: true, g: 400, min: 60, max: 160 });
          a.setMood(best ? 'star' : 'proud', 1800);
          say('🏁 Lap time: <b>' + lap.toFixed(2) + 's</b>' + (best ? ' · New record!' : ' · Best ' + S.lap.toFixed(2) + 's'), { user: true, foot: true, actions: [{ label: 'Another lap', fn: function () { genreClick(main); } }] });
        }
        if (act.t > 8) { a.act = null; a.vx = 0; a.x = clamp(a.x, hw, W0 - hw); }
        break;
      }
      case 'strike': {
        var k = act.t / act.dur;
        a.x = act.from + a.dir * 30 * Math.sin(Math.min(1, k) * Math.PI);
        a.tilt = a.dir * -12 * Math.sin(Math.min(1, k) * Math.PI);
        if (k >= 1) { a.x = act.from; a.tilt = 0; a.act = null; }
        break;
      }
      case 'dig':
        a.shake = 0.05;
        if (Math.random() < 0.5) particle('dirt', a.x + rnd(-20, 20), groundY() - 6, { vx: rnd(-160, 160), vy: -rnd(160, 380), g: 1100, life: 0.8, scale: small() ? 3 : 4 });
        if (Math.floor(act.t * 6) !== Math.floor((act.t - dt) * 6)) sfx('dig');
        if (act.t > act.dur) { a.act = null; digFind(a); }
        break;
      case 'shiver':
        a.shake = 0.05;
        if (act.t > act.dur) { a.act = null; a.setMood('scared', 900); }
        break;
      case 'dance':
        a.vx = 0;
        if (Math.floor(act.t * 4) !== Math.floor((act.t - dt) * 4)) {
          a.dir = -a.dir; a.sy = 1.12; a.sx = 0.92;
          particle('note', a.x + rnd(-26, 26), a.screenRect().headY - 10, { vy: -70, vx: rnd(-30, 30), life: 1.2, sway: 30, scale: 2 });
          sfx('note');
        }
        if (act.t > act.dur) a.act = null;
        break;
      default:
        if (act.dur && act.t > act.dur) a.act = null;
    }
  }

  var avoidCheckAt = 0;
  function update(dt) {
    var tm = now();
    if (hiddenNow()) { ROOT.style.visibility = 'hidden'; if (BUBBLE) hideBubble(); return; }
    ROOT.style.visibility = '';
    if (tm - blockersAt > 400) refreshBlockers();

    // keep out of the way of the game frame and ads
    if (tm - avoidCheckAt > 250 && main && !drag) {
      avoidCheckAt = tm;
      var hw = main.scale * 8, free = nearestFree(main.x, hw);
      var busy = main.act && (main.act.type === 'zoom' || main.act.type === 'emerge');
      if (free == null) { if (!busy) { main.sinkTo = main.h() - 10 * main.scale; if (BUBBLE && !bubbleUser) hideBubble(); } }
      else {
        if (!(main.act && main.act.type === 'emerge')) main.sinkTo = 0;
        if (Math.abs(free - main.x) > 2 && !main.air && !busy) {
          if (!main.act || main.act.type !== 'walk' || Math.abs(main.act.tx - free) > 4) walkTo(main, free, 160);
        }
      }
      main.btn.style.pointerEvents = main.sink > main.h() * 0.5 ? 'none' : '';
      if (twin && free == null) twin.sinkTo = twin.h(); else if (twin) twin.sinkTo = 0;
    }

    // eyes follow the pointer
    if (main && pointer.t && fine) {
      var r = main.screenRect(), ex = pointer.x - r.cx, ey = pointer.y - (r.headY + 15 * main.scale);
      var fx = main.dir > 0 ? -ex : ex;
      main.look.x = fx < -40 ? 0 : fx > 40 ? 1 : (main.look.x);
      if (Math.abs(fx) <= 40) main.look.x = fx < 0 ? 0 : 1;
      main.look.y = ey > 30 ? 1 : 0;
      if (main.dir > 0) main.look.x = 1 - main.look.x;
    }

    // scroll whoosh
    if (main && scrollSpeed > 2500 && !main.air && !main.act) { main.setMood('wow', 500); main.tilt = clamp(-scrollSpeed / 400, -10, 10); }
    else if (main) main.tilt = 0;
    scrollSpeed *= Math.max(0, 1 - dt * 6);

    // arcade power-up: rainbow + scurry
    if (main && main.power) {
      if (tm < main.power) {
        var hue = (tm / 4) % 360;
        main.pal.g = hsl(hue, 90, 62); main.pal.G = hsl(hue, 95, 82); main.pal.d = hsl(hue, 70, 42);
        main.palKey = 'rb' + Math.floor(hue / 30); main.key = '';
        if (!main.act && !main.air) walkTo(main, randomFree(main.scale * 8, main.x, 160) || main.x, 260);
      } else {
        main.power = 0; main.pal = basePal(); main.palKey = ''; main.key = '';
      }
    }

    actors.forEach(function (a) { brain(a, dt); updateActor(a, dt, tm); });

    if (twin && tm > twin.leaveAt && !(twin.act && twin.act.leaving)) {
      var off = twin.x < vw() / 2 ? -80 : vw() + 80;
      walkTo(twin, off, 160); twin.act.leaving = true;
      twin.act.onDone = function () { var t = twin; twin = null; if (t) { t.wrap.remove(); actors.splice(actors.indexOf(t), 1); } };
    }

    updateParticles(dt);
    updateProps(dt);
  }

  function draw() {
    var tm = now();
    actors.forEach(function (a) { a.draw(tm); });
    positionBubble();
  }

  function loop(t) {
    raf = 0;
    if (!running) return;
    var dt = lastT ? Math.min(0.05, (t - lastT) / 1000) : 0.016;
    lastT = t;
    update(dt);
    draw();
    raf = requestAnimationFrame(loop);
  }
  function start() { if (running) return; running = true; lastT = 0; raf = requestAnimationFrame(loop); }
  function stop() { running = false; if (raf) cancelAnimationFrame(raf); raf = 0; }

  // ------------------------------------------------------------ input ----

  function bindInput() {
    var b = main.btn;
    b.addEventListener('pointerdown', function (e) {
      if (e.button !== undefined && e.button !== 0) return;
      lastActivity = now();
      var r = b.getBoundingClientRect();
      drag = { a: main, id: e.pointerId, sx: e.clientX, sy: e.clientY, x: main.x, y: e.clientY, offY: r.bottom - e.clientY, moved: false, samples: [[e.clientX, e.clientY, now()]], vx: 0 };
      try { b.setPointerCapture(e.pointerId); } catch (err) { /* old browser */ }
    });
    b.addEventListener('pointermove', function (e) {
      if (!drag || drag.id !== e.pointerId) return;
      var dx = e.clientX - drag.sx, dy = e.clientY - drag.sy;
      if (!drag.moved && Math.sqrt(dx * dx + dy * dy) > 7 && !reduced()) {
        drag.moved = true; main.act = { type: 'drag', t: 0 }; main.air = false; main.vx = main.vy = 0; main.spin = 0; hideBubble();
        sfx('boop');
      }
      if (drag.moved) {
        var prevX = drag.x;
        drag.x = e.clientX; drag.y = e.clientY;
        drag.vx = drag.vx * 0.6 + (drag.x - prevX) * 0.4 * 10;
        drag.samples.push([e.clientX, e.clientY, now()]);
        if (drag.samples.length > 6) drag.samples.shift();
      }
    });
    function release(e) {
      if (!drag || drag.id !== e.pointerId) return;
      var d = drag; drag = null;
      try { b.releasePointerCapture(e.pointerId); } catch (err) { /* ignore */ }
      if (!d.moved) return;
      suppressClick = true; setTimeout(function () { suppressClick = false; }, 50);
      var s0 = d.samples[0], s1 = d.samples[d.samples.length - 1], dtm = Math.max(16, s1[2] - s0[2]) / 1000;
      main.act = null; main.air = true; main.thrown = true;
      main.vx = clamp((s1[0] - s0[0]) / dtm, -2200, 2200);
      main.vy = clamp(-(s1[1] - s0[1]) / dtm, -1500, 2200);
      main.tilt = 0;
      interacted = true;
      addFriend(1, true);
      track('buddy_interact', { buddy_action: 'throw', buddy_mode: MODE, page_type: PAGE });
    }
    b.addEventListener('pointerup', release);
    b.addEventListener('pointercancel', release);
    b.addEventListener('click', function (e) { if (suppressClick) { suppressClick = false; return; } onActivate(e.detail === 0); });
    b.addEventListener('contextmenu', function (e) { if (drag) e.preventDefault(); });

    // petting: stroke the cursor back and forth over Sprout
    var petDir = 0, petN = 0, petLastX = 0, petAt = 0;
    b.addEventListener('pointermove', function (e) {
      if (drag || e.pointerType !== 'mouse') return;
      var d = e.clientX - petLastX; petLastX = e.clientX;
      if (Math.abs(d) < 3) return;
      var s = d > 0 ? 1 : -1;
      if (s !== petDir) { petDir = s; petN++; }
      var tm = now();
      if (petN >= 6 && tm - petAt > 1500) {
        petN = 0; petAt = tm;
        main.setMood('love', 1400);
        var r = main.screenRect();
        particle('heart', r.cx - 6, r.headY - 4, { vy: -60, life: 1.2, sway: 30 });
        addFriend(3, true);
        if (Math.random() < 0.35) say(pick(['Hehe, that tickles. 💚', 'Pets accepted.', 'More leaf rubs please.']), { user: true, ms: 1600 });
      }
    });
    b.addEventListener('pointerleave', function () { petN = 0; });
    b.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && main.act && main.act.type !== 'sleep' && !main.air) main.setMood('happy', 800); });

    BUBBLE.addEventListener('click', onBubbleClick);
    BUBBLE.addEventListener('pointerenter', function () { bubbleHold = true; });
    BUBBLE.addEventListener('pointerleave', function () { bubbleHold = false; });
    BUBBLE.addEventListener('focusin', function () { bubbleHold = true; });
    BUBBLE.addEventListener('focusout', function () { bubbleHold = false; });

    var act = function () { lastActivity = now(); };
    window.addEventListener('pointermove', function (e) { pointer.x = e.clientX; pointer.y = e.clientY; pointer.t = now(); lastActivity = pointer.t; }, { passive: true });
    window.addEventListener('keydown', act, { passive: true });
    window.addEventListener('touchstart', act, { passive: true });
    window.addEventListener('scroll', function () {
      var y = window.scrollY || 0; scrollSpeed = Math.max(scrollSpeed, Math.abs(y - lastScrollY) * 60); lastScrollY = y; lastActivity = now();
      blockersAt = 0;
      if (!scrolledBottom && y + vh() >= document.documentElement.scrollHeight - 40 && y > 1200) { scrolledBottom = true; bottomLine(); }
    }, { passive: true });
    window.addEventListener('resize', function () {
      actors.forEach(function (a) { a.resize(); a.x = clamp(a.x, a.scale * 8, vw() - a.scale * 8); });
      blockersAt = 0;
    });

    // playing: focus moved into an iframe (the game)
    window.addEventListener('blur', function () {
      setTimeout(function () {
        var ae = document.activeElement;
        if (ae && ae.tagName === 'IFRAME' && (ae.closest('.embed-frame-wrap') || ae.closest('.stage'))) {
          playing = true; playStart = now(); hideBubble();
          if (main && !main.air) { main.act = null; startAct(main, 'watch', { dur: 4 }); }
        }
      }, 0);
    });
    window.addEventListener('focus', function () {
      if (!playing) return;
      playing = false;
      playedSec += (now() - playStart) / 1000;
      lastActivity = now();
      if (playedSec > 40 && !afterPlayShown) { afterPlayShown = true; addFriend(4, true); setTimeout(afterPlayLine, 900); }
    });

    document.addEventListener('visibilitychange', function () {
      if (document.hidden) { stop(); hiddenAt = Date.now(); }
      else {
        start();
        if (hiddenAt && Date.now() - hiddenAt > 60000 && main && !hiddenNow()) { main.hop(380); main.setMood('happy', 1500); say(pick(['You\'re back! I kept your spot warm. 🌱', 'Oh hey! I missed you.', 'Welcome back! Ready for another game?']), { actions: [surpriseAct()] }); }
        hiddenAt = 0;
      }
    });
    document.addEventListener('fullscreenchange', function () { blockersAt = 0; });

    // site events
    document.addEventListener('pixelsprout:favorite', function (e) {
      if (!main || !e.detail || !e.detail.on) return;
      var r = main.screenRect();
      main.setMood('love', 1600); main.hop(320);
      burst('heart', r.cx, r.headY, 8, { up: true, g: -40, min: 80, max: 200, life: 1.4 });
      say('Saved to your Favorites! ♥ Find it any time in the menu.', { user: true, ms: 2800 });
      addFriend(2, true);
    });
    document.addEventListener('pixelsprout:xp', function (e) {
      if (!main) return;
      var d = e.detail || {}, r = main.screenRect();
      main.hop(460); main.setMood('star', 1800);
      if (d.xp) floatText('+' + d.xp + ' XP', r.cx - 24, r.headY - 20, '#B6F23F', 15);
      burst('spark', r.cx, r.headY, 10, { g: 0, min: 60, max: 220, life: 0.8 });
      if (d.levelUp) { confetti(r.cx, r.headY, 40); sfx('up'); }
    });
    document.addEventListener('pixelsprout:engagement', function (e) {
      var d = e.detail || {};
      if (!main || hiddenNow()) return;
      if (d.e === 'game_over') { main.setMood('proud', 1400); main.hop(260); if (!playing) say(pick(['Nice run! One more?', 'So close! You\'ve got this.', 'Good try! Again?']), { ms: 2200 }); }
      else if (d.e === 'run_complete') { main.hop(500); main.spin = 360; main.setMood('star', 1800); confetti(main.x, main.screenRect().headY, 30); }
      else if (d.e === 'continue_accept') { main.setMood('star', 1200); main.hop(300); }
    });
  }
  var hiddenAt = 0, scrolledBottom = false;

  // --------------------------------------------------------- page lines ----

  function canAmbient() { return !S.quiet && !playing && !interacted && sess.lines < 10 && !hiddenNow() && main && main.sink < 10; }

  function contextLine() {
    if (!canAmbient()) return;
    var hr = HOUR;
    if (hr >= 0 && hr < 5 && Math.random() < 0.5) { say('It\'s ' + (hr === 0 ? 'midnight' : hr + 'am') + '… one more game, then bed? 🌙', { actions: [surpriseAct('🎲 One more')] }); return; }
    switch (PAGE) {
      case 'home':
        say(pick(['5,000+ free games. Want me to pick one for you?', 'Can\'t decide? I\'m great at picking. Mostly.', 'New games land every week. Want a random one?']), { actions: [surpriseAct(), { label: 'New games', href: '/new-games/', secondary: true, cta: 'new' }] });
        return;
      case 'game':
        if (sess.gameHint < 2) {
          sess.gameHint++; persistSess();
          say('<b>' + esc(GAME_TITLE || 'This one') + '</b>! Click the game to start. I\'ll stay quiet while you play. 🤫', { ms: 5200 });
        }
        return;
      case 'category':
        recommend().then(function (g) {
          if (!g || !canAmbient()) return;
          say((GENRE_NAME ? GENRE_NAME + ' fan, huh? ' : '') + 'My pick: <b>' + esc(g.t) + '</b>.', { actions: [gameAct(g, 'Play it'), surpriseAct('🎲 Random')] });
        });
        return;
      case 'guide': {
        var gs = body.getAttribute('data-game-slug');
        if (gs) say('Studying up on <b>' + esc(GAME_TITLE) + '</b>? Smart. Ready to play?', { actions: [{ label: '▶ Play ' + (GAME_TITLE.length > 22 ? 'now' : GAME_TITLE), href: '/games/' + gs + '.html', cta: 'guide_play' }] });
        else say('Reading guides? You\'re a pro in the making. 📚');
        return;
      }
      case 'rewards': say('Every minute you play grows your Sprout XP. And me! 🌱 I grow each day you visit.'); return;
      case 'originals': say('These games are made right here on Pixelsprout, just like me! 🌱'); return;
      case 'all-games': say('Psst: press <b>/</b> to search all the games.'); return;
      case 'new-games': say('Fresh games! Some were added just this week. 🆕'); return;
      case 'legal': say('Legal pages… I\'ll just take a nap here. 💤'); setTimeout(function () { if (main && !interacted) startAct(main, 'sleep', { dur: 9999 }); }, 3000); return;
      case 'tool': say('Ooh, this one\'s a Pixelsprout original. Good luck!'); return;
      default:
        if (sess.lines < 3) say(MODE_INFO.default.line);
    }
  }
  function afterPlayLine() {
    if (S.quiet || hiddenNow()) return;
    recommend().then(function (g) {
      var mins = Math.max(1, Math.round(playedSec / 60));
      var msg = 'GG! ' + mins + ' min' + (mins > 1 ? 's' : '') + ' of <b>' + esc(GAME_TITLE || 'gaming') + '</b>. ';
      var acts = [];
      if (g) { msg += 'Try this next?'; acts.push(gameAct(g, g.t.length > 20 ? 'Play next' : g.t)); }
      acts.push(surpriseAct('🎲 Random'));
      main.hop(320); main.setMood('happy', 1600);
      say(msg, { user: true, actions: acts, ms: 9000 });
    });
  }
  function bottomLine() {
    if (!canAmbient()) return;
    main.hop(300);
    say('You made it to the bottom! Let me pick something for you.', { actions: [surpriseAct()] });
  }
  function streakLine() {
    var E = window.PixelsproutEngage;
    if (!E || !E.getStreak || sess.streakShown === TODAY) return false;
    var st = E.getStreak();
    if (st && st.active && st.count >= 2) {
      sess.streakShown = TODAY; persistSess();
      say('🔥 <b>' + st.count + '-day streak!</b> Keep it growing.', { ms: 4200 });
      main.setMood('star', 1800); main.hop(380);
      return true;
    }
    return false;
  }

  // -------------------------------------------------------------- boot ----

  function boot() {
    var style = el('style'); style.id = 'psb-css'; style.textContent = CSS; document.head.appendChild(style);
    ROOT = el('div', 'psb'); ROOT.setAttribute('data-nosnippet', '');
    FX = el('div', 'psb-fx'); FX.setAttribute('aria-hidden', 'true');
    BUBBLE = el('div', 'psb-bubble'); BUBBLE.setAttribute('data-nosnippet', '');
    SR = el('div', 'psb-sr'); SR.setAttribute('role', 'status'); SR.setAttribute('aria-live', 'polite');
    document.body.appendChild(FX);
    document.body.appendChild(ROOT);
    document.body.appendChild(BUBBLE);
    document.body.appendChild(SR);

    var stage = stageFor(S.fp);
    if (stage !== S.stage) { S.stage = stage; persist(); }
    var acc = MODE_ACC[MODE] || '';
    if (!acc && DECEMBER) acc = 'santa';
    if (!acc && OCTOBER) acc = 'cape';
    var pal = basePal();
    if (MODE === 'style') applyLook(pal, S.look);
    if (MODE === 'spooky') { pal.dirt = '#6B5A7A'; pal.dirtD = '#4F4260'; pal.dirtL = '#857399'; }
    main = new Actor({ main: true, x: clamp(vw() - 80, 40, vw() - 40), dir: -1, pal: pal, acc: acc, stage: stage, flower: pick(['#F58FC0', '#FFD84A', '#B79CFF', '#FF9F43']) });
    main.palKey = MODE === 'style' ? 'look' + S.look : '';
    if (MODE === 'clicker' && S.coins >= 50) goldLeaves(main);
    actors.push(main);
    bindInput();
    if (mqReduce.addEventListener) mqReduce.addEventListener('change', function () { if (main) main.act = null; });

    if (hidden) { ROOT.style.display = 'none'; showTab(); start(); return; }

    refreshBlockers();
    var fx = nearestFree(main.x, main.scale * 8);
    if (fx != null) main.x = fx;
    if (fx == null) { main.sink = main.sinkTo = main.h() - 10 * main.scale; startAct(main, 'idle', { dur: 1 }); }
    else if (reduced()) { main.sink = 0; startAct(main, 'idle', { dur: 999 }); }
    else emerge(main);
    start();

    if (firstVisitEver) {
      // Wait until Sprout is visible (not sunk under a game frame) and the player is not in the game.
      var introTries = 0;
      var intro = function () {
        if (!main || S.seen) return;
        if (hiddenNow() || playing || main.sinkTo > 0 || main.sink > 10) { if (++introTries < 90) setTimeout(intro, 2000); return; }
        S.seen = 1; persist();
        main.setMood('happy', 2000); main.hop(420);
        say('Hi! I\'m <b>Sprout</b> 🌱 I live here. Click me, drag me, throw me. Every time you visit, I grow a little.', { user: true, ms: 8000 });
        track('buddy_interact', { buddy_action: 'intro', buddy_mode: MODE, page_type: PAGE });
      };
      setTimeout(intro, 1400);
      return;
    }
    setTimeout(function () {
      if (!main || hiddenNow()) return;
      if (newDay && S.days > 1 && sess.pages === 1 && !S.quiet && !playing) {
        if (streakLine()) return;
        main.hop(380); main.setMood('happy', 1600);
        say(pick(['Welcome back! 🌱 I grew a little since last time.', 'Hey, you\'re back! Day ' + S.days + ' together.', 'Good to see you again!']), { ms: 4200 });
        return;
      }
      if (streakLine()) return;
      if (sess.lines < 10 && (sess.pages <= 2 || Math.random() < 0.35)) contextLine();
    }, PAGE === 'game' ? 2200 : rnd(5000, 9000));
  }

  function whenIdle(fn) {
    if (window.requestIdleCallback) requestIdleCallback(fn, { timeout: 2000 }); else setTimeout(fn, 300);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { whenIdle(boot); });
  else whenIdle(boot);
})();
