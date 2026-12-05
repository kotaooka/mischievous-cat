import json
import harness

DATES = [0, 1, 45]
LS = list(range(1, 29))

SIG = r"""
window.__sig = function(c0) {
  // 面の「指紋」。c0：setupStage の前の持ち越し時間（制限時間から引く）
  const R = v => Math.round(v);
  return {
    items: items.map(o => [o.t, R(o.x), o.home, !!o.extra, !!o.water]),
    tasks: tasks.map(t => t.id),
    timeBase: timeMax - (c0 || 0), layoutIx, weather, room,
    pl: Object.fromEntries(Object.keys(PL).sort().map(k => [k, [R(PL[k].x0), R(PL[k].x1), R(PL[k].y)]])),
    gims: { mouse: !!mouse, rival: !!rival, cuke: !!cuke, lamp: !!lamp, ball: !!ball, vac: !!vac, trap: traps.length > 0, cam: cams.length, dog: !!dog, creak: creaks.length > 0, charm: !!charm },
    gpos: { traps: traps.map(t => [R(t.x), t.type]), cuke: cuke && R(cuke.x), creaks: creaks.map(q => R(q.x)), lamp: lamp && [R(lamp.ax), R(lamp.L)], ball: ball && R(ball.x), vac: vac && R(vac.x) },
    day: jstDay()
  };
};
window.__shift = function(k) { if (!window.__D0) window.__D0 = Date.now; const D = window.__D0; Date.now = () => D() + k * 864e5; return jstDay(); };
window.__play = function(sec, rng) {
  // それらしく遊ぶ：左右に歩く・跳ぶ・たたく・ものを1つ落とす。見つかったり時間切れになっても気にしない
  let s = rng; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const t0 = performance.now();
  try {
    for (let t = 0; t < sec && state === 'play'; t += 1 / 30) {
      if (R() < 0.08) { keys.L = R() < 0.5; keys.R = !keys.L; }
      if (R() < 0.03) jumpPress();
      if (R() < 0.02) { punchDown(); punchUp(); }
      if (R() < 0.01) { const m = items.filter(o => !o.extra && o.state === 'rest' && o.plat); if (m.length) { const it = m[0]; it.y0 = it.plat.y; it.plat = null; it.state = 'fall'; it.vy = 0; it.vx = 0; it.vr = 1; } }
      update(1 / 30);
    }
  } finally { keys.L = keys.R = false; }
  return state;
};
"""


def diff_keys(a, b, keys):
    return [k for k in keys if a[k] != b[k]]


def describe(a, b, k):
    if k == 'items':
        ia, ib = a['items'], b['items']
        return f'items {len(ia)}→{len(ib)} 例 {next(([x, y] for x, y in zip(ia, ib) if x != y), (ia[len(ib):] or ib[len(ia):])[:1])}'
    if k == 'pl':
        return 'pl ' + ', '.join(f'{p}:{a["pl"][p]}→{b["pl"][p]}' for p in a['pl'] if a['pl'][p] != b['pl'].get(p))
    return f'{k} {a[k]}→{b[k]}'


STRICT = ['items', 'tasks', 'timeBase', 'layoutIx', 'pl', 'weather', 'room']


def run(b):
    r = harness.Report('daily')
    accepted = {}
    info = []
    seasoned = {'nekoLearned': json.dumps(['see_' + k for k in ['cuke', 'lamp', 'creak', 'trap', 'cam', 'tv', 'cloth', 'mouse', 'chick', 'tank', 'guest', 'door', 'shelf', 'mis', 'vac', 'ball', 'bone',
                                                               'foe_vacbot', 'foe_crow', 'foe_toybot', 'foe_drone', 'dog', 'rival']] + ['mis', 'lever', 'ball', 'high']),
                'nekoClr': json.dumps(LS), 'nekoEnded': '1', 'nekoTrueEnd': '1'}
    by_date = {}
    midday = [0]
    dayof = lambda L: (L - 1) // 4 + 1

    def compare(x, y, what, L, strict=STRICT, gpos=True, gims=True):
        bad = diff_keys(x, y, strict)
        gd = [k for k in x['gims'] if x['gims'][k] != y['gims'][k]]
        if gims:
            r.check(not gd, f'{what} L={L}: 仕掛けの有無が違う {gd}')
        else:
            for k in gd:
                accepted[k] = accepted.get(k, 0) + 1
        pd = [k for k in x['gpos'] if gpos and x['gpos'][k] and y['gpos'][k] and x['gpos'][k] != y['gpos'][k] and (k != 'traps' or (x['gims']['trap'] and y['gims']['trap']))]
        note = f'（このとき仕掛けの有無も違う：{gd}）' if gd else ''
        r.check(not bad, f'{what} L={L}: ' + '; '.join(describe(x, y, k) for k in bad) + note)
        r.check(not pd, f'{what} L={L}: 仕掛けの位置が違う ' + '; '.join(f'{k} {x["gpos"][k]}→{y["gpos"][k]}' for k in pd))
        return bad

    for k in DATES:
        g = harness.Game(b)
        g.T(SIG)
        day = g.T(f'__shift({k})')
        A = {}
        for L in LS:
            A[L] = g.T(f"(()=>{{ newRun(); state='play'; ov.hidden=true; carryT=0; setupStage({L}); return __sig(0); }})()")
        r.check(not g.errors, f'(a) {day}: エラー {g.errors[:2]}')
        g.close()

        for label, storage in [('まっさらな端末', None), ('遊び慣れた端末', seasoned)]:
            g = harness.Game(b, storage=storage)
            g.T(SIG)
            g.T(f'__shift({k})')
            B, saves = {}, {}
            g.T("(()=>{ newRun(); state='play'; ov.hidden=true; })()")
            B[1] = g.T('__sig(0)')
            for L in LS[1:]:
                g.T(f'__play({1.5 + (L % 3)}, {L * 7919 + k + 1})')
                c0 = (L * 3) % 9
                B[L] = g.T(f"(()=>{{ if (run.caughtOver) {{ run.caughtOver = false; }} state='play'; ov.hidden=true; carryT={c0}; setupStage({L}); return __sig({c0}); }})()")
                saves[L] = g.T("localStorage.getItem('nekoSave')")
            r.check(not g.errors, f'(b) {label} {day}: エラー {g.errors[:2]}')
            for L in LS:
                mid = dayof(L) >= 2 and (L - 1) % 4 != 0
                if mid:
                    if A[L]['weather'] != B[L]['weather']:
                        midday[0] += 1
                    compare(A[L], B[L], f'(a)まっさら↔(b){label} {day}', L, ['items', 'timeBase', 'layoutIx', 'pl', 'room'], gpos=False, gims=False)
                else:
                    compare(A[L], B[L], f'(a)まっさら↔(b){label} {day}', L)
            C = {}
            for L in LS[1:]:
                sv = saves[L]
                if not r.check(bool(sv) and json.loads(sv).get('level') == L, f'(c) {label} {day} L={L}: setupStage がこの面のセーブを残す'):
                    continue
                g.page.evaluate('s => localStorage.setItem("nekoSave", s)', sv)
                g.open(); g.T(SIG); g.T(f'__shift({k})')
                C[L] = g.T(f"(()=>{{ const c0 = (loadSave() || {{}}).carryT || 0; resumeSave(); return __sig(c0); }})()")
                r.check(g.T('[state, level]') == ['play', L], f'(c) {label} {day} L={L}: 再開してその面を遊べる')
                compare(B[L], C[L], f'(b){label}↔(c)セーブから再開 {day}', L)
            r.check(not g.errors, f'(c) {label} {day}: エラー {g.errors[:2]}')
            by_date.setdefault(k, {})[label] = B
            g.close()
        by_date[k]['a'] = A
        for L in LS:
            compare(by_date[k]['まっさらな端末'][L], by_date[k]['遊び慣れた端末'][L], f'(b)まっさら↔(b)遊び慣れた {day}', L)

    for k in DATES[:2]:
        g = harness.Game(b)
        g.T(SIG); g.T(f'__shift({k})')
        g.T("(()=>{ newRun(); state='play'; ov.hidden=true; })()")
        same = {L: g.T(f"(()=>{{ state='play'; carryT=0; setupStage({L}); return __sig(0); }})()") for L in (2, 5, 9)}
        g.T("(()=>{ newRun(); state='play'; ov.hidden=true; })()"); g.T(f'__shift({k + 1})')
        for L in (2, 5, 9):
            x = g.T(f"(()=>{{ state='play'; carryT=0; setupStage({L}); return __sig(0); }})()")
            r.check(x['items'] == same[L]['items'] and x['tasks'] == same[L]['tasks'] and x['layoutIx'] == same[L]['layoutIx'] and x['gims'] == same[L]['gims'],
                    f'0時をまたいだ回の L={L}：始めた日の配置のまま')
        r.check(g.T('run.day') != g.T('jstDay()'), '0時をまたいだ回：run.day は始めた日')
        g.close()

    ks = list(by_date)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            A1, A2 = by_date[ks[i]]['a'], by_date[ks[j]]['a']
            same = [L for L in LS if A1[L]['items'] == A2[L]['items']]
            r.check(len(same) <= 2, f'日付 {A1[1]["day"]} と {A2[1]["day"]} で、ものの配置が同じ面が多すぎる：{same}')
            lay = sum(A1[L]['layoutIx'] != A2[L]['layoutIx'] for L in LS)
            r.check(lay >= 5, f'日付 {A1[1]["day"]} と {A2[1]["day"]} で、レイアウト番号が違う面が少ない（{lay}/28）')
            r.check(A1[1]['day'] != A2[1]['day'], 'Date.now のずらしが jstDay に効いている')

    g = harness.Game(b, storage={'nekoCats': json.dumps(['mike'])})
    g.T(SIG)
    lucky = g.T('CATS.findIndex(c => c.lucky)')
    if lucky >= 0:
        diffs = []
        for L in LS:
            x = g.T(f"(()=>{{ selCat = {1 if lucky == 0 else 0}; newRun(); state='play'; carryT=0; setupStage({L}); return __sig(0); }})()")
            y = g.T(f"(()=>{{ selCat = {lucky}; newRun(); state='play'; carryT=0; setupStage({L}); return __sig(0); }})()")
            if x['items'] != y['items'] or x['tasks'] != y['tasks']:
                diffs.append(L)
        info.append(f'招き猫（{g.T(f"CATS[{lucky}].id")}）を選ぶと、同じ日でもものの組（と、それに合わせたお題）が変わる面：{len(diffs)}/28（仕様：被害額の目安 1.3 倍。今日のランキングは「同じ面」にならない）')
    g.close()

    print('  INFO (a) 日の途中の面をいきなり作ったときの仕掛けの有無の違い（テストの作り方による。失敗にしない）：' + (', '.join(f'{k}×{n}' for k, n in sorted(accepted.items())) or 'なし'))
    info.append(f'(a) まっさらな run で日の途中の面をいきなり作ると天気が (b) と違った回数：{midday[0]}（テストの作り方によるもので、ランキングに載る遊び方では起きない。テストメニューの面選びは run.test なので対象外）')
    for line in info:
        print('  INFO ' + line)
    return r.done()
