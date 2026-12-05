import json
import harness

HELPERS = r"""
window.__H = {
  // 飼い主を外に出し、怪しまれ度と時間をもどす（テストの途中で見つからないように）
  calm() { setMode('away', 99); owner.x = -60; owner.lureT = 0; sus = 0; susQ = 0; chaseT = 0; chaseN = 0; timeLeft = Math.max(timeLeft, 60); if (run) run.charm = 0; charm = null; },
  // 今の run のまま L 面を遊ぶ状態にする
  toPlay(L) { if (L) setupStage(L); ov.hidden = true; state = 'play'; introT = 0; __H.calm(); },
  // あそぶ を押したのと同じ（新しい run）。L があればその面へ
  start(L) { startGame(); __H.toPlay(L > 1 ? L : 0); },
  // クリアに必要なものを全部、床に落として割る（本物の breakItem を通す）
  smash() { for (const it of mains().slice()) { const i = items.indexOf(it); if (i >= 0) items.splice(i, 1); breakItem(it, PL.floor); } __H.calm(); },
  smashOne() { const it = mains()[0]; if (!it) return false; items.splice(items.indexOf(it), 1); breakItem(it, PL.floor); __H.calm(); return true; },
  // 見つかる：updSus が怪しまれ度 100%（追いかけっこを使い切ったあと）で呼ぶのと同じ caught() を呼ぶ。お守りはなし（復活しない）
  getCaught() { run.charm = 0; charm = null; sus = 100; caught(); },
  got(id) { let ls = []; try { ls = JSON.parse(localStorage.getItem('nekoCards') || '[]'); } catch (e) {} return cardsGot.has(id) && ls.includes(id); },
};
true
"""


def setup(g):
    g.T(HELPERS)


def got(g, cid):
    return g.T(f'__H.got({json.dumps(cid)})')


def until(g, cond, maxsec, chunk=0.25):
    t = 0
    while t < maxsec:
        if g.T(cond):
            return True
        g.step(chunk)
        t += chunk
    return bool(g.T(cond))


def clear_stage(g, r, what):
    g.T('__H.calm(); __H.smash()')
    ok = until(g, "state !== 'play'", 2, chunk=1 / 60)
    st = g.T('state')
    r.check(ok and st == 'clear', f'{what}: 面クリアにならない（state={st}, 残り={g.T("mains().length")}）')
    return st == 'clear'


def next_play(g, r, what, maxsec=12):
    ok = until(g, "state === 'play' || state === 'ending'", maxsec)
    r.check(ok, f'{what}: 次の面に進まない（state={g.T("state")}）')
    if g.T("state === 'play'"):
        g.T('__H.calm()')
    return ok


def to_endmenu(g, r, what):
    ok = until(g, "state === 'endmenu'", 160, chunk=2)
    r.check(ok, f'{what}: 締めの画面にならない（state={g.T("state")}）')
    return ok


def to_over(g, r, what):
    ok = until(g, "state === 'over'", 8)
    r.check(ok, f'{what}: 結果画面にならない（state={g.T("state")}）')
    if ok:
        g.page.wait_for_selector('#bShare', timeout=5000)
    return ok


PLAY = [
    ('first', 1, '__H.smashOne()'),
    ('t_streak', None, 'run.maxStreak = 5'),
    ('t_space', None, 'cat.danceT = 0; spaceCat()'),
    ('foe_vacbot', 13, 'foe && foeDown(W / 2, 200)'),
    ('foe_crow', 18, 'foe && foeDown(W / 2, 200)'),
    ('foe_toybot', 23, 'foe && foeDown(W / 2, 200)'),
    ('foe_drone', 25, 'foe && foeDown(W / 2, 200)'),
    ('t_foe4', None, ''),
    ('dognight', 20, 'run.ev.bone = (run.ev.bone || 0) + 1'),
    ('bossnight', 24, 'run.ev.combo = (run.ev.combo || 0) + 1'),
    ('chain3', 1, 'run.maxChain = 3'),
    ('phone', None, 'run.broke.phone = 1'),
    ('water', None, 'run.water++'),
    ('tissue', None, 'run.broke.tissue = 1'),
    ('cloth', None, 'run.cloth++'),
    ('lamp', None, 'run.lamp++'),
    ('bath', 7, 'run.bathFall++'),
    ('sink', None, "taskHit('sink')"),
    ('cuke', None, 'run.cuke++'),
    ('ride', 1, 'run.rideT = 3'),
    ('snack', 2, "taskHit('snack')"),
    ('data', 3, "damage(5000, 'data', 100, 300)"),
    ('alarm', None, 'run.broke.alarm = 1'),
    ('bounce', 8, "taskHit('bounce'); taskHit('bounce'); taskHit('bounce')"),
    ('chick', 5, 'run.chick++'),
    ('fish', 6, 'run.fish++'),
    ('boss', None, 'run.boss++'),
    ('mouse', None, 'run.mice++'),
    ('scare', None, 'run.scare++'),
    ('hide', None, "taskHit('hide')"),
    ('lure', None, "taskHit('lure')"),
    ('kaku', None, 'run.kakushin++'),
    ('scratch', None, "run.mis++"),
    ('rub', None, 'run.rubT = 2'),
    ('escape', None, 'run.escapes++'),
    ('top', None, 'run.top = true'),
    ('tv', None, 'run.tv++'),
    ('churu', None, 'run.churu++'),
    ('dog', None, 'run.barks++'),
    ('big_living', 1, 'bigTrigger()'),
    ('big_kitchen', 2, 'bigTrigger()'),
    ('big_study', 3, 'bigTrigger()'),
    ('big_garden', 5, 'bigTrigger()'),
    ('big_kids', 6, 'bigTrigger()'),
    ('big_bath', 7, 'bigTrigger()'),
    ('big_bed', 8, 'bigTrigger()'),
    ('t_print', None, 'run.prints = 40'),
    ('t_book', None, 'run.bookBroke = 3'),
    ('t_food', None, 'run.fed = 3'),
    ('t_stars', None, 'run.stars = 9'),
    ('t_bowl', None, 'run.ballHits = 3'),
    ('t_big5', None, 'run.bigN = 5'),
]


def part_play(b, r, covered):
    g = harness.Game(b); setup(g)
    g.T('__H.start(1)')
    for cid, L, js in PLAY:
        covered.add(cid)
        if L:
            g.T(f'__H.toPlay({L})')
        if g.T("state") != 'play':
            g.T('__H.toPlay(level)')
        if js:
            r.check(not got(g, cid), f'A {cid}: 条件をつくる前から取れている')
        if cid == 'foe_drone':
            r.check(not got(g, 't_foe4'), 'A t_foe4: 相手 3 種類で取れている')
        if js:
            g.T(f'(() => {{ {js}; }})()')
        g.T('__H.calm()')
        g.step(0.7)
        r.check(got(g, cid), f'A {cid}: 遊んでいる間に取れない（state={g.T("state")}）')
    r.check(g.T("catsOpen.has('maine')") and 'maine' in json.loads(g.storage().get('nekoCats', '[]')), 'A ネコ maine: 家具崩しで出ない')
    for a in ['bell', 'ribbon', 'scarf', 'glasses']:
        r.check(g.T(f"accOk(ACCS.find(a => a.id === '{a}'))"), f'A きせかえ {a}: カードを取っても使えない')
    r.check(not g.errors, 'A errors: ' + str(g.errors[:3]))
    g.close()


def ending_seen(g, et):
    ls = json.loads(g.storage().get('nekoEndings', '[]'))
    return g.T(f"endingsSeen.has('{et}')") and et in ls


def part_full(b, r, covered):
    g = harness.Game(b); setup(g)
    g.T('__H.start(1)')
    for cid in ['t_ghost', 't_fast', 't_perfect', 't_guest', 't_day', 'festival', 'lastnight', 't_nohit', 't_endings', 't_family']:
        covered.add(cid)
    after = {1: ['t_ghost'], 2: ['t_fast'], 3: ['t_perfect'], 4: ['t_guest', 't_day']}
    for L in range(1, 13):
        if g.T('level') != L:
            r.check(False, f'B: {L} 面のはずが level={g.T("level")}'); break
        for cid in after.get(L, []):
            r.check(not got(g, cid), f'B {cid}: {L} 面をクリアする前から取れている')
        if not clear_stage(g, r, f'B {L} 面'):
            break
        if L == 1:
            r.check(g.T("catsOpen.has('kuro')") and 'kuro' in json.loads(g.storage().get('nekoCats', '[]')), 'B ネコ kuro: 怪しまれ度 20% 未満でクリアしても出ない')
        if L == 12:
            break
        next_play(g, r, f'B {L} 面のあと')
        g.step(0.7)
        for cid in after.get(L, []):
            r.check(got(g, cid), f'B {cid}: {L} 面をクリアして次の面を遊んでも取れない')
    r.check(until(g, "state === 'ending'", 6), f'B: 12 面のあとエンディングにならない（state={g.T("state")}）')
    r.check(g.T('run.endType') == 'perfect', f'B: 通しで怪しまれ度 0 → 完全犯罪のはずが {g.T("run.endType")}')
    if to_endmenu(g, r, 'B 1 回目のエンディング'):
        r.check(ending_seen(g, 'perfect'), 'B エンディング perfect: nekoEndings に入らない')
        r.check(g.T("accOk(ACCS.find(a => a.id === 'medal'))"), 'B きせかえ medal: エンディングを見ても使えない')
        r.check(g.T("catsOpen.has('siam')") and 'siam' in json.loads(g.storage().get('nekoCats', '[]')), 'B ネコ siam: エンディングで出ない')
        g.page.click('#enCont')
        g.T('__H.calm()')
    for L in range(13, 29):
        if g.T('level') != L or g.T('state') != 'play':
            r.check(False, f'B: {L} 面のはずが level={g.T("level")} state={g.T("state")}'); break
        if L == 16:
            r.check(not got(g, 'festival'), 'B festival: お祭りの夜より前に取れている')
        if L == 28:
            r.check(not got(g, 'lastnight'), 'B lastnight: 最後の夜より前に取れている')
        if not clear_stage(g, r, f'B {L} 面'):
            break
        if L == 28:
            break
        next_play(g, r, f'B {L} 面のあと')
        if L == 16:
            g.step(0.7)
            r.check(got(g, 'festival'), 'B festival: お祭りの夜を越えて 5 日目を遊んでも取れない')
    r.check(until(g, "state === 'ending'", 6), f'B: 28 面のあと、ほんとうのおしまいにならない（state={g.T("state")}）')
    r.check(g.T('run.endType') == 'true', f'B: 28 面のあとは true のはずが {g.T("run.endType")}')
    if to_endmenu(g, r, 'B ほんとうのおしまい'):
        r.check(ending_seen(g, 'true'), 'B エンディング true: nekoEndings に入らない')
        r.check(got(g, 'lastnight'), 'B lastnight: 最後の夜を越えて締めの画面まで進んでも取れない')
        r.check(got(g, 't_nohit'), 'B t_nohit: 相手に当たらず 7 日目の夜を越えても取れない')
        r.check(g.T("accOk(ACCS.find(a => a.id === 'star'))"), 'B きせかえ star: 7 日目の夜を越えても使えない')
        r.check(g.T('run.yen') >= 1000000, f'B: 7 日間の被害額が ¥{g.T("run.yen"):,}（¥100 万に届かない）')
        r.check(g.T("catsOpen.has('mike')") and 'mike' in json.loads(g.storage().get('nekoCats', '[]')), 'B ネコ mike: 1 回で ¥100 万をこえても出ない')
        g.page.click('#enRes')
        to_over(g, r, 'B ほんとうのおしまいの結果')

    def end_run(et, prep, what):
        g.T('__H.start(1)')
        g.T(f'(() => {{ {prep}; }})()')
        g.T('__H.toPlay(12)')
        if clear_stage(g, r, f'B {what} 12 面'):
            r.check(until(g, "state === 'ending'", 6), f'B {what}: エンディングにならない')
            r.check(g.T('run.endType') == et, f'B {what}: {et} のはずが {g.T("run.endType")}')
            if to_endmenu(g, r, f'B {what}'):
                r.check(ending_seen(g, et), f'B エンディング {et}: nekoEndings に入らない')
                if et != 'wrecker':
                    g.page.click('#enRes'); to_over(g, r, f'B {what} の結果')

    end_run('good', '', 'いい子')
    end_run('normal', 'startChase(); chaseT = 0; __H.calm()', 'いつもの夜')
    r.check(not got(g, 't_endings') and not got(g, 't_family'), 'B: 全エンディング・ネコ一家が早すぎる')
    end_run('wrecker', "bigTrigger(); __H.toPlay(2); bigTrigger(); __H.toPlay(3); bigTrigger()", '解体の日々')
    r.check(got(g, 't_endings'), f'B t_endings: 5 種類見ても取れない（{g.T("[...endingsSeen].join()")}）')
    r.check(got(g, 't_family'), f'B t_family: 6 匹そろっても取れない（{g.T("[...catsOpen].join()")}）')
    r.check(g.T("accOk(ACCS.find(a => a.id === 'hat'))"), 'B きせかえ hat: お祭りの夜のカードで使えない')
    r.check(not g.errors, 'B errors: ' + str(g.errors[:3]))
    g.close()


def part_over(b, r, covered):
    g = harness.Game(b); setup(g)
    g.page.wait_for_selector('.first-cat', timeout=5000)
    r.check(not g.T("accOk(ACCS.find(a => a.id === 'shades'))"), 'C shades: 最初から使える')
    for _ in range(10):
        g.page.keyboard.press('x'); g.wait(0.05)
    r.check(g.T("accOk(ACCS.find(a => a.id === 'shades'))"), 'C きせかえ shades: タイトルで にゃー 10 回で使えない')

    plays = 0

    def finish(what, prep=''):
        nonlocal plays
        if prep:
            g.T(f'(() => {{ {prep}; }})()')
        g.T('__H.getCaught()')
        ok = to_over(g, r, what)
        plays += 1
        return ok

    covered.add('t_idle')
    g.T('__H.start(1)'); g.step(0.3); g.T('__H.calm()')
    finish('C idle')
    r.check(g.T('run.idle') is True, 'C idle: 止まっていたのに run.idle にならない')
    r.check(got(g, 't_idle'), 'C t_idle: 何もしていないときに見つかっても取れない')
    r.check(g.T("unlocked.has('t1')") and 't1' in json.loads(g.storage().get('nekoTitles', '[]')), 'C 称号 t1: 1 回遊んでも入らない')
    g.page.click('#bShare'); g.wait(0.2)
    r.check(g.T("accOk(ACCS.find(a => a.id === 'camera'))"), 'C きせかえ camera: シェアを押しても使えない')

    covered.add('t_zero')
    g.T('__H.start(1)'); g.T('timeLeft = 0.05')
    ok = until(g, "state !== 'play'", 1, chunk=1 / 60)
    r.check(ok and g.T('state') == 'caught' and g.T('run.timeup') is True, f'C zero: 時間切れにならない（state={g.T("state")}）')
    to_over(g, r, 'C zero'); plays += 1
    r.check(got(g, 't_zero'), 'C t_zero: ¥0 のまま時間切れでも取れない')

    tiers = g.T("TITLES.filter(t => t.tier).map(t => [t.id, t.tier])")
    for i, (tid, tier) in enumerate(tiers):
        g.T('__H.start(1)')
        finish(f'C 称号 {tid}', f'run.yen = {tier}')
        st = json.loads(g.storage().get('nekoTitles', '[]'))
        r.check(g.T(f"unlocked.has('{tid}')") and tid in st, f'C 称号 {tid}: ¥{tier:,} で終えても入らない')
        if i + 1 < len(tiers):
            nx = tiers[i + 1][0]
            r.check(nx not in st, f'C 称号 {nx}: ¥{tier:,} なのに入っている')

    covered.add('t_million')
    r.check(got(g, 't_million'), f'C t_million: 通算 ¥{g.T("LIFE.yen"):,} でも取れない')

    covered.update(['t_cups', 't_night', 't_boxer'])
    g.T('__H.start(1)')
    g.T("for (let k = 0; k < 10; k++) taskHit('hide')")
    r.check(g.T('run.ev.hide') == 10, 'C boxer: taskHit で ev.hide が数えられない')
    finish('C 通算', 'run.broke.cup = 30; run.todYen[3] = 100000')
    for cid in ['t_cups', 't_night', 't_boxer']:
        r.check(got(g, cid), f'C {cid}: 通算の条件をこえても取れない')

    covered.add('t_rooms')
    g.T('__H.start(1)')
    g.T('for (let L = 1; L <= 28; L++) setupStage(L); __H.toPlay(0)')
    n = g.T('run.rooms.length'); total = g.T('Object.keys(ROOM_NAME).length')
    r.check(n == total, f'C rooms: 28 面まわって部屋が {n}/{total}')
    finish('C rooms')
    r.check(got(g, 't_rooms'), 'C t_rooms: 全部の部屋をまわっても取れない')

    covered.add('t_wrecker7')
    g.T('__H.start(1)')
    for L in [1, 2, 3, 5, 6, 7, 8]:
        g.T(f'__H.toPlay({L}); bigTrigger()')
    r.check(g.T('run.bigs.length') == g.T('Object.keys(BIG).length'), f'C wrecker7: 崩した部屋 {g.T("run.bigs.join()")}')
    finish('C wrecker7')
    r.check(got(g, 't_wrecker7'), 'C t_wrecker7: 7 部屋を崩しても取れない')
    r.check(g.T("accOk(ACCS.find(a => a.id === 'crown'))"), 'C きせかえ crown: 全室解体で使えない')

    covered.add('t_days3')
    base = g.T('Date.now()') + 30 * 86400e3
    g.T('window.__realNow = Date.now')
    for k in range(3):
        r.check(not got(g, 't_days3'), f'C days3: {k} 日目で取れている')
        g.T(f'Date.now = () => {base + k * 86400e3}')
        g.T('__H.start(1)'); finish(f'C days3 {k + 1} 日目')
    g.T('Date.now = window.__realNow')
    r.check(got(g, 't_days3'), f'C t_days3: 3 日続けて遊んでも取れない（dayStreak={g.T("LIFE.dayStreak")}）')

    covered.add('t_regular')
    while plays < 10:
        r.check(not got(g, 't_regular'), f'C regular: {plays} 回で取れている')
        g.T('__H.start(1)'); finish(f'C regular {plays + 1}')
    r.check(got(g, 't_regular'), f'C t_regular: {g.T("LIFE.plays")} 回遊んでも取れない')
    r.check(not g.errors, 'C errors: ' + str(g.errors[:3]))
    g.close()


def run(b):
    r = harness.Report('collect')
    covered = set()
    part_play(b, r, covered)
    part_full(b, r, covered)
    part_over(b, r, covered)
    g = harness.Game(b)
    ids = g.T('CARDS.map(c => c.id)')
    r.check(len(ids) == 72, f'CARDS は 72 枚のはずが {len(ids)}')
    miss = [c for c in ids if c not in covered]
    r.check(not miss, f'確かめていないカード: {miss}')
    g.close()
    return r.done()
