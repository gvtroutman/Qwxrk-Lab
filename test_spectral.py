"""Run with the sky interpreter, with no network or live queue."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

try:
    import spectral as s
except ModuleNotFoundError as exc:
    if exc.name not in ('astropy','pyarrow','numpy'):
        raise
    raise unittest.SkipTest('Requires the sky environment') from exc


class SpectralTests(unittest.TestCase):
    def test_controls(self):
        c = s.controls()
        self.assertEqual(c,s.controls())
        self.assertTrue(c['neptuneTritonOrderSwap'])
        self.assertGreater(c['companionRecovered'],180)
        self.assertGreater(c['absorptionRecovered'],180)
        self.assertGreater(c['companionMissedByFourBandCut'],0)
        self.assertEqual(c['continuumFalseFlags'],0)
        self.assertEqual(c['ring']['radiusPixels'],12)
        self.assertLess(c['noRing']['score'],5)
        self.assertGreater(c['transit']['score'],5)

    def test_no_swap_or_marginal_swap(self):
        a = s.np.array([10.,20.])
        self.assertLess(s.reversal(a,a+3,1,1),0)
        self.assertLess(s.reversal(a,a+[1,-1],1,1),5)

    def test_inputs(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            inputs = root/'spectral-input'
            inputs.mkdir()
            def save(name, **kwargs):
                (inputs/(name+'.json')).write_text(json.dumps(kwargs))
            a = [1.]*20+[.99]*10
            b = [1.]*20+[.95]*10
            for name,flux in [('flat',[a,a]),('different',[a,b])]:
                save(name,kind='transit',flux=flux,error=[[.001]*30]*2,inside=[False]*20+[True]*10)
            save('bad',kind='transit',flux=[],error=[],inside=[])
            save('size',kind='size',angularRadius=1,expectedPerArea=1,flux=20,sigma=1)
            y,x = s.np.indices((41,41))-20
            r = s.np.hypot(x,y)
            psf = s.np.exp(-r**2/4)
            save('ring',kind='image',image=(psf+(abs(r-10)<1)).tolist(),psf=psf.tolist())
            report = s.run(root)
            json.dumps(report,allow_nan=False)
            self.assertEqual(len(report['info']['warnings']),2)
            self.assertEqual(report['info']['pairedCurves'],2)
            self.assertEqual([i['file'] for i in report['results']['Transits']],['different.json'])
            self.assertEqual(report['results']['Rings and dust'][0]['radiusPixels'],10)
            self.assertEqual(len(report['results']['Size outliers']),1)

    @unittest.skipUnless(len(list(s.roman.ROOT.glob('r01059_*_cat.parquet')))>=4,'No Roman cache')
    def test_cached_survey(self):
        with patch('requests.get',side_effect=AssertionError('offline only')):
            report = s.run(s.roman.ROOT)
        self.assertGreater(report['info']['fourBandStars'],100)
        rows = report['results']['Reversals']
        self.assertTrue(rows)
        for row in rows:
            self.assertLess(min(row['ratios']),1)
            self.assertGreater(max(row['ratios']),1)
            self.assertGreaterEqual(row['significance'],5)
            self.assertLess(row['maxOffsetArcsec'],.12)
        self.assertTrue(any(r.get('weakBlue') for r in report['results']['Companions']))
