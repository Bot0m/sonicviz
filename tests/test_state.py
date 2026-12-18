import json
from pathlib import Path
import tempfile
import unittest
from sonicviz.state import State, ORION, defaults

class StateTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'prefs.json'
        self.state=State(self.path)

    def test_persistence_per_visual_and_startup_zero(self):
        self.state.handle('1'); self.state.handle('f'); self.state.handle('up')
        light=dict(self.state.settings)
        self.state.handle('3');self.state.handle('b')
        loaded=State(self.path)
        self.assertEqual(loaded.slot,0)
        loaded.handle('1');self.assertEqual(loaded.settings,light)
        loaded.handle('3');self.assertEqual(loaded.settings['background'],1)

    def test_orion_cycle_reserved_slots_and_reset_scope(self):
        self.state.handle('1');self.state.handle('f');light=dict(self.state.settings)
        self.state.handle('5')
        for shader in ORION:
            self.assertEqual(self.state.shader,shader)
            self.state.handle(',')
        self.assertEqual(self.state.shader,ORION[0])
        for key in '26789':
            self.state.handle(key);self.assertEqual(self.state.slot,5)
        self.state.handle('up');self.state.handle('b');self.state.handle('r')
        self.assertEqual(self.state.settings,defaults(ORION[0]))
        self.state.handle('1');self.assertEqual(self.state.settings,light)

    def test_white_default_migration_and_other_palettes_preserved(self):
        from sonicviz.state import PALETTES
        self.assertEqual(PALETTES[self.state.settings['palette']], ('White', ['#FFFFFF', '#FFFFFF']))
        self.path.write_text(json.dumps({'version':1,'visuals':{
            'classic':{'palette':4}, 'bar_spectrum':{'palette':4}, 'phi':{'palette':5}}}))
        loaded=State(self.path)
        self.assertEqual(loaded.settings['palette'],8)
        loaded.handle('3');self.assertEqual(loaded.settings['palette'],4)
        loaded.handle('0')
        for _ in range(5):loaded.handle('f')
        self.assertEqual(loaded.settings['palette'],4)
        self.assertEqual(State(self.path).settings['palette'],4)  # v2 preserves an explicit choice.
        loaded.handle('r');self.assertEqual(loaded.settings['palette'],8)
        self.assertEqual(len(PALETTES),9)

    def test_graphic_renumbering_orientation_and_thickness(self):
        self.state.handle('4');self.assertEqual(self.state.shader,'winamp_line_style_spectrum')
        self.state.handle('5');self.assertEqual(self.state.shader,ORION[0])
        self.state.handle('3')
        for orientation in (1,2,3,0):
            self.state.handle(',');self.assertEqual(self.state.settings['orientation'],orientation)
        self.state.handle('right')
        self.assertEqual(self.state.settings['element_width'],9)
        self.assertEqual(self.state.settings['zoom'],1.0)
        loaded=State(self.path);loaded.handle('3')
        self.assertEqual(loaded.settings['element_width'],9)
        loaded.handle('left');self.assertEqual(loaded.settings['element_width'],8)

    def test_invalid_file_is_preserved_and_values_are_bounded(self):
        self.path.write_text('{not json')
        state=State(self.path);state.handle('f')
        self.assertTrue(list(self.path.parent.glob('preferences.invalid-*.json')))
        self.path.write_text(json.dumps({'version':1,'visuals':{'classic':{'gain':-300,'zoom':900,'palette':99}}}))
        state=State(self.path)
        self.assertEqual(state.settings['gain'],.1)
        self.assertEqual(state.settings['zoom'],2)

if __name__=='__main__':unittest.main()
