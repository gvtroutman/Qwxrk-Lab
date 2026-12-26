from pathlib import Path
import json,sqlite3
db=sqlite3.connect('census.sqlite')
db.row_factory=sqlite3.Row
data={t:[dict(r) for r in db.execute('select * from '+t)] for t in ('layouts','geometry','symmetry')}
data['tests']={t['case']:t for t in json.load(open('fixtures.json'))}
Path('explorer.html').write_text(Path('template.html').read_text(encoding='utf8').replace('/*DATA*/',json.dumps(data)),encoding='utf8')
