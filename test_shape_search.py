import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import field
import modules as m


class ShapeSearch(unittest.TestCase):
    def test_archive_and_current_tickets(self):
        seed = 20700000005046
        self.assertEqual(m.geo.parameters(seed, 33)[-1], [17, 14])
        self.assertEqual(m.geo.genus(*m.geo.surface(m.geo.parameters(seed, 33), 68)), 2)
        self.assertEqual(len(m.catalog()[1]), 204)
        self.assertEqual(len(m.expanded_catalog()[1]), 469)
        current = m.shapes(0)[1]
        self.assertEqual(current, m.shapes(0)[1])
        self.assertEqual({x['family'] for x in current}, set(m.geo.FAMILIES))
        self.assertTrue(all(x['seed'] == m.geo.V2_SEED for x in current))

    def test_old_gallery_leader_fails_new_screen(self):
        mesh = m.geo.surface(m.geo.parameters(20700000005046, 33), 68)
        sig, local = m.geo.descriptor(*mesh), m.geo.context(*mesh)
        for catalog, expected in [(m.catalog, True), (m.expanded_catalog, False)]:
            report = m.geo.compare(sig, local, 2, catalog()[1])
            self.assertEqual(m.geo.distances(report)[0], expected)

    def test_rotated_mesh_failure_rejects(self):
        with patch.object(m.geo, 'surface', return_value=None):
            self.assertFalse(m.stable_shape(m.geo.V2_SEED, 0, [], 3, None, None))

    def test_upgrade_once(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            field.init(path)
            db = field.db
            with db:
                db.execute("DELETE FROM shape_versions")
                db.execute("DELETE FROM leaders WHERE name='shape-v1'")
                db.execute("UPDATE leaders SET data='[{}]' WHERE name='shape'")
                db.execute("INSERT INTO samples(name,id,rows) VALUES('shape',0,'[]')")
            db.close()
            field.init(path)
            self.assertEqual(field.leaders('shape-v1'), [{}])
            self.assertEqual(field.leaders('shape'), [])
            self.assertEqual(field.status()['shape']['observed'], 0)
            with field.db:
                field.db.execute("UPDATE leaders SET data='[42]' WHERE name='shape'")
            field.db.close()
            field.init(path)
            self.assertEqual(field.leaders('shape'), [42])
            field.db.close()
