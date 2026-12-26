import sqlite3
import threading
import unittest
from unittest.mock import patch

import formal as f
import research_team as team


class ResearchTeam(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        f.setup(self.db)
        self.db.execute('CREATE TABLE settings(name TEXT,enabled INTEGER)')
        self.lock=threading.RLock()
        self.addCleanup(f.runtime.update, f.runtime.copy())
        self.models={team.BASE:(team.BASE,65536)}
        self.calls=[]
        for name,fn in [('inventory',lambda:self.models.copy()),('request',self.request)]:
            mock=patch.object(team,name,fn)
            mock.start()
            self.addCleanup(mock.stop)

    def request(self,path,data):
        self.calls.append(path)
        if path=='/unload':
            self.models.pop(data['instance_id'])
        else:
            self.assertEqual(path,'/load')
            self.assertFalse(self.models)
            model=data['model']
            self.models[model]=(model,data['context_length'])
            return dict(instance_id=model)

    def test_role_order_and_feedback(self):
        prompts=[]
        answers=iter(['layers','upper33','grow','enumerate','omega','rewrite'])
        def ask(prompt,model):
            self.assertIn(model,self.models)
            prompts.append((model,prompt))
            return dict(op=next(answers))
        f.register(self.db,'bound <= 4 0','shape','Test','fixture',1,'Experimentally supported')
        with patch.object(f,'suggest',ask),patch.object(f,'check',side_effect=[(False,'error: missing identity'),(True,'ok')]):
            team.run(self.db,self.lock,21)
        self.assertEqual(list(dict.fromkeys(k for k,p in prompts)),list(team.ROLES.values()))
        self.assertIn('Counterexample',prompts[1][1])
        self.assertNotIn('Closest case',prompts[3][1])
        self.assertNotIn('Counterexample',prompts[3][1])
        self.assertIn('missing identity',prompts[-1][1])
        self.assertEqual(self.models,{team.BASE:(team.BASE,65536)})
        result=f.archive(self.db)
        self.assertEqual([r['status'] for r in result['claims']],['Disproven','Formally proven'])
        self.assertEqual(len(result['experiments']),6)

    def test_error_restores_base(self):
        with self.assertRaises(ValueError):
            with team.session(f.runtime,lambda:True) as switch:
                switch('Independent reviewer')
                raise ValueError('invalid reply')
        self.assertEqual(self.models,{team.BASE:(team.BASE,65536)})

    def test_leave_other_models_alone(self):
        self.models['other']=('other',1234)
        with self.assertRaises(RuntimeError):
            team.run(self.db,self.lock,1)
        self.assertEqual(self.calls,[])

    def test_pause_during_load(self):
        with self.assertRaises(team.Paused):
            with team.session(f.runtime,lambda:team.BASE in self.models) as switch:
                switch('Primary researcher')
        self.assertEqual(self.models,{team.BASE:(team.BASE,65536)})

    def test_explorer_only(self):
        f.register(self.db,'bound <= 4 0','shape','Test','fixture',1,'Experimentally supported')
        with patch.object(f,'suggest',return_value={'op':'layers'}):
            team.run(self.db,self.lock,21,False)
        self.assertFalse(self.calls)
        self.assertEqual(f.state(self.db)['claims'][0]['status'],'Disproven')
