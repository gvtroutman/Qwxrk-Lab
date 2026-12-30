"""Full genetic search and its coordinator-side archive."""
import json, time, threading
import modules as m
import screening as sc
from modules import geo

def evaluate(job, progress=lambda step: None):
    history, _, _ = m.catalog()
    result = geo.evaluate(sc.start(job), history, progress)
    if result is None:
        return sc.BATCH, []
    geo.audit(result, history)
    e = result['entry']
    report = result['frames']['comparison']
    near = min(report['same'] + report['cross'], key=lambda row: row['distance'])
    summary = sc.screen(e, sc.imbalance(geo, e['params']))
    fields = ('seed','start','index','sig','local','handles','hits','rank','measured','gap')
    row = {k:e[k] for k in fields}
    row.update(summary, version=3, score=e['final'], passed=True, category=sc.category(e['seed']),
               nearest=near['name'], distance=near['distance'])
    return sc.BATCH, [row]

def shape_result(db,j, items):
    if not isinstance(items, list) or len(items)>1:
        raise ValueError('Expected at most one audited finalist')
    if not items:
        return
    x = items[0]
    if (x['start'] != sc.start(j) or x['seed'] - x['start'] not in range(3)
        or not sc.valid_model(x['seed'],x['index']) or not 95 <= x['hits'] <= 100
        or len(x['sig'])!=31 or len(x['local'])!=15 or not x['passed']):
        raise ValueError('Invalid search result')
    x['category'] = sc.category(x['seed'])
    x['job'] = j
    x['pick'] = bool(x['pick'] and x['hits']>=97 and not x['close']
                     and (x['rarity']>=80 or len(x['signs'])>=2))
    # Check across workers as each job commits, including concurrent returns.
    recent = db.execute('SELECT data FROM shape_findings ORDER BY job DESC LIMIT 512')
    if any(sc.repeat(x,json.loads(row[0])) for row in recent):
        x.update(pick=False, reason='Recent repeat', repeat=True)
        return
    db.execute('INSERT INTO shape_findings VALUES(?,?,?)',
               (j,int(x['pick']),json.dumps(x,allow_nan=False)))

def progress(job, step):
    if job['name'] != 'shape':
        return 'Color / '+str(job['id'])
    label = sc.category(sc.start(job['id']//2))
    return label + (' · checking rebuilds' if step>=84 else f' · {step*80:,} / 6,720')

def renew(db,workers,d):
    updated = db.execute('UPDATE jobs SET until=? WHERE name=? AND id=? AND lease=? AND n IS NULL',
                         (time.time()+120,d['name'],d['id'],d['lease']))
    if updated.rowcount:
        workers[d['worker']] = (time.time(),progress(d,d['step']))
    return bool(updated.rowcount)


def run(job, label, post):
    done = threading.Event()
    info = dict(job, worker=label, step=0)
    def heartbeat():
        while not done.wait(4):
            try:
                if not post('/renew-shape', info):
                    return
            except OSError:
                continue
    thread = threading.Thread(target=heartbeat, daemon=True)
    thread.start()
    try:
        return evaluate(job['id']//2, lambda step: info.update(step=step))
    finally:
        done.set()
        thread.join()

def dashboard(db, workers, errors):
    def latest(where):
        rows = db.execute('SELECT data FROM shape_findings '+where+' ORDER BY job DESC LIMIT 48')
        return [json.loads(r[0]) for r in rows]
    out = dict(workers=[(w,s) for w,(t,s) in workers.items() if time.time()-t<12],errors=errors)
    for name in ('shape','color'):
        n,count = db.execute('SELECT coalesce(sum(n),0),count(n) FROM jobs WHERE name=?',(name,)).fetchone()
        enabled = db.execute('SELECT enabled FROM settings WHERE name=?',(name,)).fetchone()[0]
        out[name] = dict(on=enabled,n=n,jobs=count,done=count==m.MODULES[name][1])
    out['color']['top'] = json.loads(db.execute("SELECT data FROM leaders WHERE name='color'").fetchone()[0])
    out['shape'].update(legacy=[], top=latest('WHERE picked=1'), recent=latest(''), categories=sc.CATEGORIES,
        full=db.execute("SELECT count(*) FROM jobs WHERE name='shape' AND n=?",(sc.BATCH,)).fetchone()[0])
    return out
