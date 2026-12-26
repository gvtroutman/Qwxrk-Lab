"""Evidence storage and separation checks for the research desk."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock
import sqlite3

import knowledge_base as kb
import research_grid as grid


class KnowledgeTests(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder=Path(tmp.name)

    def entry(self):
        return kb.record('Review snapshot','snapshot','thermal','Transfer','Reversed',
                         'Rule','Failure','Model only','test.json')

    def entries(self):
        return grid.admin(self.folder,dict(op='knowledge'))['entries']

    def test_idempotent_and_durable(self):
        with closing(kb.db_for(self.folder)) as db:
            self.assertEqual(kb.save(db,'id',b'zip',[self.entry()]),1)
            self.assertEqual(kb.save(db,'id',b'other',[self.entry()]),0)
        self.assertEqual(len(self.entries()),1)
        self.assertEqual(grid.admin(self.folder,dict(op='archive',source='id')),b'zip')
        self.assertEqual(self.entries()[0]['status'],'Reversed')

    def test_atomic_failure(self):
        def broken():
            yield self.entry()
            raise ValueError('invalid')
        with closing(kb.db_for(self.folder)) as db:
            with self.assertRaises(ValueError):
                kb.save(db,'id',b'zip',broken())
            self.assertEqual(db.execute('SELECT count(*) FROM sources').fetchone()[0],0)
        self.assertEqual(self.entries(),[])

    def test_changed_evidence(self):
        with closing(kb.db_for(self.folder)) as db:
            kb.save(db,'id',b'zip',[self.entry()])
            db.execute("UPDATE entries SET body='{}'")
            db.execute("UPDATE sources SET archive=X'01'")
            db.commit()
        with self.assertRaises(ValueError):
            self.entries()
        with self.assertRaises(ValueError):
            grid.admin(self.folder,dict(op='archive',source='id'))

    def test_review_hash_mismatch(self):
        with closing(sqlite3.connect(self.folder/'reviews.sqlite')) as db,db:
            db.execute('CREATE TABLE rounds(id TEXT,meta TEXT,evidence BLOB)')
            db.execute('INSERT INTO rounds VALUES(?,?,?)',('one','{"package":"bad"}',b'bad'))
        with self.assertRaises(ValueError):
            kb.sync(self.folder)
        self.assertEqual(self.entries(),[])

    def test_no_partial_or_unverified_findings(self):
        replay=Mock(side_effect=ValueError('mismatch'))
        for state in ('Collecting','Disputed'):
            self.assertEqual(kb.remember(self.folder,dict(result=dict(state=state)),replay,None),0)
        replay.assert_not_called()
        with self.assertRaises(ValueError):
            kb.remember(self.folder,dict(result=dict(state='Complete'),revision={'x':1}),replay,None)
        self.assertEqual(self.entries(),[])

    def test_demo_and_live_scope(self):
        data=dict(id='x',plan=dict(source='lattice',target='thermal',snapshot='s',finding='f'),
                  result=dict(challenge=dict(wins=4,losses=3,ties=1)),audit=dict(analysis=dict(verdict='Inconclusive')),
                  revision=dict(proposal=dict(trials=[],losses=[])))
        for demo,scope in [(True,'Demonstration'),(False,'Station campaign')]:
            data['plan']['demonstration']=demo
            self.assertEqual(next(kb.station_rows(data))['scope'],scope)
