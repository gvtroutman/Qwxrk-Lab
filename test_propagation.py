import json
import math
import sqlite3
import tempfile
import unittest
import numpy as np
from contextlib import closing
from pathlib import Path

import historical
import modern
import propagation


class PropagationTests(unittest.TestCase):
    def test_good_conductor_limit(self):
        # At 1 Hz and 1 S/m the diffusion approximation gives 503.292 m.
        self.assertAlmostEqual(1 / propagation.attenuation(1, 1), 503.292, places=3)
        self.assertEqual(propagation.attenuation(76, 0), 0)

    def test_power_budget(self):
        p = propagation.simulate(.04)
        self.assertAlmostEqual(p['budgetDb'], 13.9794, places=4)
        self.assertAlmostEqual(p['chordKm'], 4872.6675, places=4)
        self.assertEqual(len(p['bulk']), 15)
        self.assertTrue(all(r['marginDb'] < 0 for r in p['bulk']))
        best = min(p['bulk'], key=lambda r: r['lossDb'])
        fraction = math.exp(-2 * p['chordKm'] / best['skinDepthKm'])
        self.assertAlmostEqual(-10 * math.log10(fraction), best['lossDb'])
        self.assertEqual([r['lossDb'] for r in p['waveguide']], [6, 4])
        for row in p['waveguide']:
            self.assertAlmostEqual(25 * row['requiredCapture'] * 10**(-row['lossDb']/10), 1)
        self.assertGreater(propagation.simulate(.04, 1)['bulk'][0]['marginDb'], 0)

    def test_shell_geometry_and_loss(self):
        for km in (1, 5000, math.pi * propagation.RADIUS_KM):
            p = propagation.simulate(.04, km)
            for case in p['layered']:
                layers = case['layers']
                self.assertAlmostEqual(sum(l['lengthKm'] for l in layers), p['chordKm'])
                self.assertTrue(all(l['lengthKm'] >= 0 for l in layers))
                if km == 1:
                    self.assertEqual(len(layers), 1)
                    if case['name'] == 'Resistive':
                        self.assertAlmostEqual(case['rows'][0]['lossDb'], p['bulk'][0]['lossDb'])
                if km > 20000:
                    self.assertAlmostEqual(layers[0]['lengthKm'], 4)
                    self.assertAlmostEqual(layers[1]['lengthKm'], 66)

    def test_mode_threshold_node_and_passivity(self):
        mode = propagation.standing_wave(5000, .04)
        x = mode['requiredRateRatio']
        y = x * mode['overlap']
        self.assertAlmostEqual(4*x*y/(1+x+y)**2, .04)
        self.assertEqual(len(mode['rows']), 45)
        for r in mode['rows']:
            self.assertTrue(0 <= r['efficiency'] <= 1)
            if r['hz'] == mode['hz']:
                self.assertEqual(r['efficiency'] >= .04, r['rateRatio'] >= x)
        node = propagation.standing_wave(math.pi*propagation.RADIUS_KM/2, .04)
        self.assertIsNone(node['requiredRateRatio'])
        self.assertLess(max(r['efficiency'] for r in node['rows']), 1e-25)

    def test_terminal_scaling_and_tuning(self):
        t = propagation.terminals()
        for row in t['grounds']:
            self.assertAlmostEqual(row['resistanceOhm'] * row['radiusM'] *
                                   row['conductivity'], 1/(2*math.pi))
        for row in t['tuning']:
            self.assertAlmostEqual(1/(2*math.pi*math.sqrt(row['inductanceH']*t['capacitanceF'])), row['hz'])

    def test_station_sweep_and_independent_circuit(self):
        p = propagation.simulate(.04)
        s = p['stations']
        self.assertEqual(s['count'], 3*6*3*3)
        self.assertEqual(s['best'], max(s['byHeight'], key=lambda r:r['receivedW']))
        self.assertLess(s['bestIdealCoil']['idealCoilRatio'], p['mode']['requiredRateRatio'])
        for row in [s['reference'], *s['byHeight']]:
            self.assertLess(row['receivedW'], row['idealCoilW'])
            self.assertAlmostEqual((2*math.pi*7.83)**2*row['inductanceH']*row['capacitanceF'], 1)
            # Solve the reciprocal two-loop impedance matrix for 100 W available power.
            b = p['mode']['overlap']
            rm = row['modalOhm']
            mutual = rm*math.sqrt(b)
            for key, copper in [('receivedW', row['copperOhm']), ('idealCoilW', 0)]:
                r = copper + row['ground']['resistanceOhm']
                voltage = math.sqrt(4*r*100)
                current = voltage*mutual/((2*r+rm)*(2*r+b*rm)-mutual**2)
                self.assertAlmostEqual(current**2*r/row[key], 1)

    def test_alternative_routes(self):
        result = propagation.simulate(.04)['alternatives']
        loop, sky, microwave, optical, jitter, large = result['rows']
        self.assertLess(loop['receivedW'], sky['receivedW'])
        self.assertGreater(sky['pathKm'], 5000)
        self.assertIsNone(microwave['maxJitterUrad'])
        self.assertGreater(optical['receivedW'], 1)
        self.assertLess(jitter['receivedW'], 1)
        self.assertGreater(large['receivedW'], 1)
        for row, radius in [(optical, 2), (large, 6)]:
            gain = row['legEfficiency']
            self.assertAlmostEqual((row['relayInputW']-row['overheadBudgetW'])*gain, 1)
            cap = propagation.beam_capture(row['legKm']*1000, 1.55e-6, 1, radius,
                                           row['maxJitterUrad']*1e-6)
            self.assertAlmostEqual(100*(.4*.8*.45*cap)**2, 1)
        far = propagation.alternatives(15000, .04)
        self.assertFalse(far['relayVisible'])
        self.assertFalse(any('legKm' in r for r in far['rows']))

    def test_direct_paths(self):
        result = propagation.simulate(.04)['direct']
        night, day, air, surface, body = result['rows']
        self.assertAlmostEqual(night['receivedW']/day['receivedW'], 10)
        self.assertIsNone(day['requiredAreaM2'])
        self.assertAlmostEqual(night['receivedW']*1e6, 66.62467, places=4)
        self.assertAlmostEqual(air['receivedW'], 25*air['capture'])
        self.assertAlmostEqual(surface['receivedW']/surface['capture'],
                               25*math.exp(-2*math.pi*.05*5000/(3.5*200)))
        for row in (night, air, surface, body):
            self.assertAlmostEqual(row['receivedW']*row['requiredAreaM2']/row['apertureM2'], 1)
        r = propagation.RADIUS_KM
        self.assertAlmostEqual((r+result['minHeightKm'])*math.cos(2500/r), r)
        self.assertEqual(len(propagation.direct_paths(math.pi*r,.04)['rows']), 1)

    def test_receiver_power_and_phase(self):
        d = propagation.direct_paths(5000,.04)
        v = d['receivers']
        for e in v['elements']:
            self.assertAlmostEqual((2*math.pi*20000)**2*e['inductanceH']*e['capacitanceNf']*1e-9,1)
            self.assertAlmostEqual(e['matchedRmsV']**2/e['matchOhm'],2*e['receivedW'])
            self.assertLess(e['receivedW'],v['losslessElementW'])
        unit = max(e['receivedW'] for e in v['elements'])
        for a in v['arrays']:
            self.assertAlmostEqual(a['localW'],a['elements']*unit)
            self.assertLessEqual(a['phasedW'],a['combinedW'])
            self.assertAlmostEqual(.8*a['combinedW']*a['secondsPerJoule'],1)
        self.assertEqual(v['arrays'][0]['phasedW'],unit)
        self.assertTrue(math.isclose(v['idealArcKm']*75000*1000,
                                     d['rows'][0]['requiredAreaM2'],rel_tol=1e-12))
        self.assertGreater(v['extrapolatedCount'],v['ringCapacity'])
        self.assertIsNone(v['requiredCount'])
        self.assertIsNone(propagation.direct_paths(100,.04)['receivers'])

    def test_coupled_pair(self):
        # Half-wave broadside pair: equal currents, mutual R/Rrad = -3/(2 pi²).
        pair = np.array([[0.,0.],[0.,.5]])
        for loss in (.1,1,10):
            gain, stress = propagation.array_response(pair,1,loss)
            self.assertAlmostEqual(gain,2/(1+loss-1.5/math.pi**2))
            self.assertLess(stress,gain)
            single,_ = propagation.array_response(pair[:1],1,loss)
            self.assertAlmostEqual(single,1/(1+loss))

    def test_launch_normalization(self):
        from scipy.special import j0
        # Independent azimuth integral of the cross terms for unequal complex feeds.
        xy = np.array([[0,0],[0,.5],[.25,1.5],[.25,63.5]])
        feeds = np.array([1,1j,-.5,2+.1j])
        angles = np.arange(1024)*2*math.pi/1024
        pattern = np.exp(-2j*math.pi*(xy @ [np.cos(angles),np.sin(angles)]))
        exact = j0(2*math.pi*np.linalg.norm(xy[:,None]-xy[None,:],axis=2))
        self.assertAlmostEqual(propagation.launch_norm(feeds,pattern)**2,
                               np.vdot(feeds,exact@feeds).real,places=10)

    def test_smaller_sites(self):
        c = propagation.direct_paths(5000,.04)['receivers']['compact']
        s = c['smaller']
        self.assertLess(s['maxHighLossW'],s['maxAlignedW'])
        self.assertLess(s['maxAlignedW'],.45)
        for label in ('aligned','offset','margin'):
            self.assertIsNone(s[label])

    def test_independent_voltage_budget(self):
        v = propagation.direct_paths(5000,.04)['receivers']
        e = v['elements'][-1]
        ratio = (e['groundOhm']+e['coilOhm'])/e['radiationOhm']
        row = propagation.focused_link(5000,12,8,61.49,84.28,ratio,
                                       v['losslessElementW'],1,((32,8,3.5),))['best']
        check = v['compact']['audit']
        for name, key in [('alignedW','receivedW'),('offsetW','oneDegreeW')]:
            self.assertAlmostEqual(check[name]/row[key],1,places=6)
        self.assertAlmostEqual(check['alignedW'],.352182,places=6)
        self.assertAlmostEqual(check['comparison'][0]['simpleDb'],27.855,places=3)

    def test_smaller_winding_pairs(self):
        s = propagation.direct_paths(5000,.04)['receivers']['compact']['windingSites']
        self.assertEqual(s['tried'],324)
        for r in s['current']:
            self.assertLess(r['spanKm'],428)
            self.assertLess(r['lengthKm'],66.5)
            self.assertLess(r['widthKm'],91.5)
            self.assertAlmostEqual(r['launchW']*(1+r['relativeCurrent']**2),100)
            self.assertAlmostEqual(r['checkW'],r['alignedW'],places=5)
        self.assertLess(s['current'][0]['alignedW'],1)
        self.assertGreater(s['current'][1]['alignedW'],1)
        row = s['aligned']
        self.assertAlmostEqual(row['receivedW'],row['checkW'],places=5)
        self.assertGreaterEqual(s['quarter']['quarterW'],1)

    def test_inverse_link(self):
        import vlf_inverse
        study = propagation.direct_paths(5000,.04)['receivers']['compact']['inverse']
        self.assertEqual(len(study['rows']),10)
        for r in study['rows']:
            budget = vlf_inverse.requirements(r,study['coil'])
            self.assertAlmostEqual(r['watts']*2*budget['neededConversion'],1)
            self.assertAlmostEqual(r['quarterW']*2*r['offsetConversion'],1)
            self.assertAlmostEqual(r['checkW'],r['watts'],places=5)
            self.assertAlmostEqual(r['neededOpenRmsV']**2*.45/(4*r['modeOhm']),1)
            self.assertGreaterEqual(r['idealCoilW'],r['watts'])
            if r['scale']==.9:
                self.assertLess(r['idealCoilW'],1)
                self.assertGreater(r['quarterW']*2*.65,1)

    def test_short_coil_sites(self):
        import vlf_geometry as g
        from scipy.spatial.distance import pdist
        study = propagation.direct_paths(5000,.04)['receivers']['compact']['shortCoil']
        self.assertEqual(study['coil'],g.winding(18,1.5,.85,23,12000))
        for group,limits in zip(study['groups'],[(409,63,89),(310,47,77)]):
            r=group['choice']
            self.assertTrue(all(x<y for x,y in zip((r['span'],*r['dims'][2:]),limits)))
            self.assertGreaterEqual(pdist(g.layout(*r['dims'],1)).min(),1.2)
            self.assertLessEqual(r['inputW'],100)
            self.assertLessEqual(r['launchW'],group['cap']+1e-9)
            self.assertGreaterEqual(r['watts'],1)
            self.assertLess(r['originalW'],1)
            self.assertLess(r['quarterW'],1)
            self.assertAlmostEqual(r['watts'],r['checkW'],places=5)

    def test_refined_caps(self):
        import vlf_geometry as g
        groups = propagation.direct_paths(5000,.04)['receivers']['compact']['refined']
        for report in groups:
            for row in (report['same'],report['choice'],report['best']):
                self.assertLessEqual(row['launchW'],report['cap']+1e-9)
                self.assertLessEqual(row['inputW'],100.000001)
                self.assertGreaterEqual(row['watts'],1)
                self.assertAlmostEqual(row['watts'],row['checkW'],places=5)
        site = g.receiver(8,10,14,20,1)
        tx = g.layout(2,10,3.45,65,1)
        free = g.solve(site,tx,.69,penalty=.1,refinements=2)
        limited = g.solve(site,tx,.69,penalty=.1,refinements=2,cap=free['launchW']/2)
        self.assertAlmostEqual(limited['inputW'],50)
        self.assertAlmostEqual(limited['watts']/free['watts'],.5)

    def test_staggered_budget(self):
        import vlf_geometry as g
        from scipy.spatial.distance import pdist
        study = propagation.direct_paths(5000,.04)['receivers']['compact']['staggered']
        self.assertEqual(study['tried'],225)
        self.assertLess(study['sameCountMaxW'],1)
        for row in study['picks']:
            self.assertGreaterEqual(pdist(g.layout(*row['rx'],1)).min(),1.2)
            self.assertLess(row['launchW'],100)
            self.assertAlmostEqual(row['outputW'],row['checkW'],places=5)
        f = study['fixed']
        self.assertAlmostEqual(max(r['watts'] for r in f['rows']),f['checkW'],places=5)
        tx = g.layout(2,10,3.5,65,1)
        for offset in (0,1):
            answers = [g.solve(g.receiver(8,10,14,20,offset,check=b),tx,
                               study['lossCoefficient'],check=b) for b in (False,True)]
            self.assertAlmostEqual(answers[0]['watts']/answers[1]['watts'],1,places=5)

    def test_receiver_losses(self):
        import vlf_losses
        study = propagation.direct_paths(5000,.04)['receivers']['compact']['lossStudy']
        self.assertEqual(len(study['rows'])*len(study['spans']),80)
        for r in study['windings']:
            design = vlf_losses.winding(r['khz'],r['acFactor'])
            self.assertAlmostEqual(design['totalOhm'],r['totalOhm'])
            self.assertAlmostEqual(r['coilOhm'],r['dcOhm']*r['acFactor']+.004)
            self.assertAlmostEqual(r['totalOhm'],.2+r['coilOhm'])
            self.assertAlmostEqual(r['alignedW'],r['checkW'],places=5)
            self.assertLess(r['offsetW'],r['alignedW'])
        for r in study['checks']:
            case = next(c for c in study['rows'] if c['khz']==r['khz'] and c['label']==r['label'])
            self.assertAlmostEqual(r['alignedW'],case['aligned'][study['spans'].index(r['spanKm'])],places=5)
        self.assertAlmostEqual(study['radials'][0]['copperOhm'],3*study['radials'][1]['copperOhm'])

    def test_frequency_sweep(self):
        import vlf_sweep
        study = propagation.direct_paths(5000,.04)['receivers']['compact']['frequencyStudy']
        self.assertEqual(sum(r['tried'] for r in study['rows']),392)
        for r in study['rows']:
            self.assertEqual(vlf_sweep.RATES[r['khz']],r['rate'])
            self.assertAlmostEqual(r['best']['receivedW'],r['checkW'],places=5)
            self.assertLess(r['best']['receivedW'],r['fixedLossW'])
            self.assertLess(r['halfLossQuarterW'],1)
        # Recompute a non-default frequency in both solvers on a small grid.
        import vlf_check
        row = vlf_sweep.evaluate(18,1.05,(12,8,60,80),((54,8,3.65),))[0]
        check = vlf_check.audit(54,8000,3650,60000,80000,12,8,True,1,18000,1.05)
        self.assertAlmostEqual(row['receivedW'],check['alignedW'],places=5)

    def test_tighter_sites(self):
        groups = propagation.direct_paths(5000,.04)['receivers']['compact']['tighter']
        self.assertEqual(sum(g['tried'] for g in groups),108)
        self.assertIsNone(groups[0]['offset'])
        self.assertGreaterEqual(groups[1]['offset']['quarterDegreeW'],1)
        for g in groups:
            self.assertLess(g['bestOffsetW'],1)
            for r in filter(None,(g['choice'],g['offset'])):
                self.assertLess(r['spanKm'],430)
                self.assertLess(r['lengthKm'],67)
                self.assertLess(r['widthKm'],92)
                self.assertGreaterEqual(r['checkW'],1)
                self.assertAlmostEqual(r['receivedW'],r['checkW'],places=5)
                self.assertAlmostEqual(r['quarterW'],r['quarterDegreeW'],places=5)
                self.assertLess(r['higherLossW'],1)

    def test_grid_kernel(self):
        points = np.indices((4,6)).reshape(2,-1).T * [1.4,2.2]
        np.testing.assert_allclose(propagation.grid_resistance(points,4,6,15,.2),
                                   propagation.receive_resistance(points,15,.2),atol=1e-12)

    def test_reduced_envelopes(self):
        s = propagation.direct_paths(5000,.04)['receivers']['compact']['dense']
        self.assertEqual(s['tried'],120)
        self.assertLess(s['unchangedMaxW'],1)
        self.assertLess(s['bestOffsetW'],1)
        for r in (s['smallest'],s['fewer'],s['reserve']):
            self.assertLess(r['spanKm'],472.17)
            self.assertLess(r['depthKm'],3.747)
            self.assertLess(r['lengthKm'],71.5)
            self.assertLess(r['widthKm'],98)
            self.assertGreaterEqual(r['lengthKm']/(r['nx']-1),1.2)
            self.assertGreaterEqual(r['receivedW'],1)
            self.assertAlmostEqual(r['receivedW']/r['checkW'],1,places=5)
        self.assertGreater(s['reserve']['quarterDegreeW'],1)
        self.assertLessEqual(s['fewer']['nx']*s['fewer']['ny'],1536)

    def test_field_matched_sweep(self):
        m = propagation.direct_paths(5000,.04)['receivers']['compact']['matched']
        self.assertGreater(m['passed'],0)
        self.assertLess(m['bestOffsetW'],1)
        self.assertLess(m['bestHigherLossW'],1)
        for row in [m['peak'],*m['shortlist']]:
            self.assertGreaterEqual(row['receivedW'],1)
            self.assertLessEqual(row['spanKm'],952)
            self.assertLessEqual(row['widthKm'],98)
            self.assertLessEqual(row['lengthKm'],71.5)
            self.assertAlmostEqual(row['receivedW']/row['checkW'],1,places=5)
            self.assertAlmostEqual(row['oneDegreeW']/row['checkOffsetW'],1,places=5)
            self.assertLess(row['highLossW'],row['higherLossW'])
            self.assertLess(row['higherLossW'],row['receivedW'])

    def test_focused_budget(self):
        f = propagation.direct_paths(5000,.04)['receivers']['compact']['focused']
        self.assertIsNone(f['first'])
        self.assertAlmostEqual(f['best']['receivedW'],.85627,places=5)
        for row in f['rows']:
            self.assertLess(row['receivedW'],25*.9*10**(-.5))
            self.assertLess(row['dayW'],1)
            self.assertAlmostEqual(row['receivedW']*row['minLaunchFraction'],.5)
            self.assertLess(row['stressW'],1)

    def test_compact_search(self):
        c = propagation.direct_paths(5000,.04)['receivers']['compact']
        self.assertGreaterEqual(c['firstMatch']['receivedW'],c['benchmarkW'])
        self.assertLess(c['winners'][-1]['receivedW'],c['coupledLineW'])
        for a,b in zip(c['winners'],c['winners'][1:]):
            self.assertLess(a['sideKm'],b['sideKm'])
            self.assertLess(a['receivedW'],b['receivedW'])
        for row in c['winners']:
            self.assertLessEqual(row['nx']*row['ny'],100)
            self.assertLessEqual(row['stressW'],c['robust']['stressW'])
        json.dumps(c,allow_nan=False)

    def test_satellite_free_routes(self):
        routes = propagation.simulate(.04)['terrestrial']['rows']
        ground, ocean, microwave, optical, vacuum, clear, drift, haze = routes
        self.assertEqual([r['meetsTarget'] for r in routes],
                         [False, False, False, False, True, True, False, False])
        self.assertEqual((vacuum['mirrors'], clear['mirrors']), (99, 11))
        self.assertAlmostEqual(10*math.log10(vacuum['receivedW']/optical['receivedW']),
                               optical['airLossDb'])
        self.assertGreater(clear['clearanceM'], 15000)
        self.assertGreater(clear['captureFraction'], drift['captureFraction'])
        self.assertEqual(clear['captureFraction'], haze['captureFraction'])
        for row in (vacuum, clear):
            remaining = 100-row['supportAllowanceW']*row['mirrors']
            self.assertAlmostEqual(remaining*row['receivedW']/100, 1)
        # Local limits: dipole coupling power falls as d^-6, cylindrical as d^-1.
        near = propagation.terrestrial(100,.04)['rows']
        far = propagation.terrestrial(200,.04)['rows']
        # The flat dipole limit neglects curvature terms of order distance/R.
        self.assertTrue(math.isclose(near[0]['receivedW']/far[0]['receivedW'],64,
                                     rel_tol=100/propagation.RADIUS_KM))
        self.assertAlmostEqual(ground['receivedW']/1e-26, 6.1116, places=4)
        self.assertAlmostEqual(near[1]['receivedW']/far[1]['receivedW'],2)

    def test_existing_leads(self):
        with tempfile.TemporaryDirectory() as folder:
            worker = historical.History(Path(folder))
            with closing(sqlite3.connect(worker.path)) as db, db:
                for i, title in enumerate(['Wardenclyffe Tower', 'World Wireless System']):
                    lead = dict(title=title, modern=modern.design(title))
                    db.execute('INSERT INTO pages(id,lead) VALUES(?,?)', (i, json.dumps(lead)))
            for full in (False, True):
                a, b = worker.state(full)['leads']
                self.assertEqual(a['modern']['propagation'], b['modern']['propagation'])
                self.assertEqual(a['modern']['status'], 'Measurement needed')
