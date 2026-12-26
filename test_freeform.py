import unittest
from unittest.mock import patch
import numpy as np
import freeform as f


class GeneratedTests(unittest.TestCase):
    def test_simultaneous_updates(self):
        plan=dict(kind='numeric',title='Transfer',assumptions='Two stocks',label='units',
                  parameters={'amount':[3,3]}, initial={'a':0,'b':0},
                  update={'a':'a+amount','b':'b+a'},steps=4,output='b')
        self.assertEqual(f.execute(plan,1)['mean'],18)
        with self.assertRaises(ValueError):
            f.execute(dict(plan,steps=501),1)

    def test_event_count(self):
        plan=dict(kind='numeric',title='Tickets',assumptions='Independent',label='Sales',
                  parameters={'chance':[.03,.03]},initial={'sold':0},steps=500,
                  update={'sold':'sold+hit(u,chance)'},output='sold')
        self.assertAlmostEqual(f.execute(plan,1)['mean'],15,delta=.6)
        invalid=dict(plan,steps=1,parameters={'chance':[.03,.03],'visitors':[500,500]})
        with patch.object(f,'propose',side_effect=[(invalid,'test'),(plan,'test')]):
            self.assertEqual(f.build('tickets')['plan']['steps'],500)

    def test_expression_limits(self):
        for source in ('x.__class__','open(x)','x[0]','x**x','2**10000','[x]*100','unknown','abs(x,1)'):
            with self.assertRaises(ValueError):
                f.expression(source,{'x'})
        self.assertEqual(f.expression('sqrt(4)+max(2,3)',set())({}),5)

    def test_shape(self):
        plan=dict(kind='surface',title='Ring',assumptions='Torus',
                  parameters={'a':[.19,.26]},field='(sqrt(x*x+y*y)-0.65)**2+z*z-a*a')
        result=f.execute(plan,124)
        self.assertEqual(result['trials'],32)
        self.assertEqual(result['shapes'][0]['handles'],1)
        self.assertGreater(result['references'],0)

    def test_unsupported(self):
        with patch.object(f,'propose',return_value=({'kind':'unsupported','reason':'Needs data'},'test')):
            self.assertEqual(f.build('missing'),{'reason':'Needs data'})
