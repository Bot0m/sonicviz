"""Preferences and keyboard model. Copyright (c) 2026 Tom Perrocheau. MIT."""
import json
import math
import os
import sys
import time
from pathlib import Path

PALETTES = [
    ('Aurora', ['#34D399', '#22D3EE', '#818CF8', '#F0ABFC']),
    ('Orion', ['#2940A8', '#7954D6', '#CA75DF', '#FFE2FF']),
    ('Ember', ['#F59E0B', '#FB923C', '#F43F5E', '#FFE4B5']),
    ('Ocean', ['#164E63', '#0284C7', '#22D3EE', '#CFFAFE']),
    ('Winamp', ['#319C08', '#29CE10', '#BDDE29', '#DEA518', '#D66600', '#CE2910']),
    ('Phi', ['#F59E0B', '#FBBF24', '#60A5FA', '#BFDBFE']),
    ('Rose', ['#7C3AED', '#DB2777', '#FB7185', '#FFE4E6']),
    ('Ice', ['#64748B', '#94A3B8', '#CBD5E1', '#FFFFFF']),
    ('White', ['#FFFFFF', '#FFFFFF']),
]
BACKGROUNDS = [('Black', '#000000'), ('Midnight', '#080D1C'), ('Plum', '#180C24'),
               ('Forest', '#031C17'), ('Slate', '#17232D'), ('Paper', '#E9E4DC')]
ORION = ['orion_circle', 'orion_circle_rotate', 'orion_saturn_subring', 'orion_saturn_core']
VISUALS = {0: ('Classic', 'classic'), 1: ('Northern Lights', 'northern_lights'),
           3: ('Spectrum Bars', 'bar_spectrum'),
           4: ('Winamp Spectrum', 'winamp_line_style_spectrum'), 5: ('Orion', ORION[0])}

def config_path():
    if sys.platform == 'win32':
        root = Path(os.environ.get('APPDATA', Path.home() / 'AppData/Roaming'))
    else:
        root = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config'))
    return root / 'sonicviz/preferences.json'

def defaults(key):
    palette = 8 if key == 'classic' else 1 if key in ORION else 4 if key in ('bar_spectrum', 'winamp_line_style_spectrum') else 5 if key == 'eye_of_phi' else 0
    settings = dict(palette=palette, background=0, gain=1.0, zoom=1.0, element_width=8)
    if key == 'bar_spectrum': settings['orientation'] = 0
    if key == 'eye_of_phi': settings['native_colors'] = True
    return settings

class State:
    def __init__(self, path=None):
        self.path = path or config_path()
        self.slot = 0  # Always start on Classic, regardless of saved preferences.
        self.variant = 0
        self.help = False
        self.message = ''
        self.prefs = {}
        self.warning = ''
        try:
            data = json.loads(self.path.read_text())
            if not isinstance(data, dict) or data.get('version') not in (1, 2) or not isinstance(data.get('visuals'), dict):
                raise ValueError('unsupported preferences format')
            for key, raw in data['visuals'].items():
                if key == 'phi': key = 'eye_of_phi'
                if key not in [v[1] for v in VISUALS.values()] + ORION or not isinstance(raw, dict):
                    if key == 'eye_of_phi' and isinstance(raw,dict): self.prefs[key] = raw
                    continue
                clean = defaults(key)
                for name, value in raw.items():
                    if key == 'eye_of_phi' and name == 'native_colors' and type(value) is bool:
                        clean[name] = value
                    if name == 'element_width' and type(value) is int:
                        clean[name] = max(1,min(32,value))
                    if key == 'bar_spectrum' and name == 'orientation' and type(value) is int:
                        clean[name] = value % 4
                    if name in ('palette', 'background') and type(value) is int:
                        clean[name] = value % (len(PALETTES) if name == 'palette' else len(BACKGROUNDS))
                    if name in ('gain', 'zoom') and type(value) in (float, int) and math.isfinite(value):
                        clean[name] = min(4.0 if name == 'gain' else 2.0, max(0.1 if name == 'gain' else 1.0, value))
                if data['version'] == 1 and key == 'classic' and clean['palette'] == 4:
                    clean['palette'] = 8  # Replace the old default; keep palette indices stable.
                self.prefs[key] = clean
        except FileNotFoundError:
            pass
        except (ValueError, OSError) as exc:
            self.warning = f'Preferences ignored: {exc}'
            # Preserve the original before any subsequent save.
            if self.path.exists():
                try:
                    self.path.rename(self.path.with_name(f'preferences.invalid-{time.time_ns()}.json'))
                except OSError:
                    self.warning += ' (backup unavailable; saving disabled)'
                    self.path = None

    @property
    def shader(self):
        return ORION[self.variant] if self.slot == 5 else VISUALS[self.slot][1]

    @property
    def settings(self):
        return self.prefs.setdefault(self.shader, defaults(self.shader))

    @property
    def title(self):
        if self.slot == 3:
            return 'Spectrum Bars / ' + ('Bottom','Top','Center up','Center symmetric')[self.settings['orientation']]
        return self.shader.replace('_', ' ').title() if self.slot == 5 else VISUALS[self.slot][0]

    def save(self):
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_name(f'.preferences-{os.getpid()}.tmp')
        temporary.write_text(json.dumps({'version': 2, 'visuals': self.prefs}, indent=2) + '\n')
        temporary.replace(self.path)

    def handle(self, key):
        self.message = ''
        if key.isdigit() and len(key) == 1:
            slot = int(key)
            if slot in (2, 6, 7, 8, 9):
                self.message = f'{slot} — Reserved for your upcoming creation'
                return False
            self.slot = slot
            if slot == 5:
                self.variant = 0
            return True
        if key == ',' and self.slot == 5:
            self.variant = (self.variant + 1) % len(ORION)
            return True
        if key == ',' and self.slot == 3:
            self.settings['orientation'] = (self.settings['orientation'] + 1) % 4
            self.save()
            return True
        if key == 'h':
            self.help = not self.help
            return True
        s = self.settings
        if key == 'f':
            s['palette'] = (s['palette'] + 1) % len(PALETTES)
            if self.shader == 'eye_of_phi': s['native_colors'] = s['palette'] == 5
        elif key == 'b': s['background'] = (s['background'] + 1) % len(BACKGROUNDS)
        elif key == 'up': s['gain'] = min(4.0, round(s['gain'] + .1, 2))
        elif key == 'down': s['gain'] = max(.1, round(s['gain'] - .1, 2))
        elif key == 'right': s['element_width'] = min(32,s['element_width']+1)
        elif key == 'left': s['element_width'] = max(1,s['element_width']-1)
        elif key == 'r':
            self.prefs[self.shader] = defaults(self.shader)
            self.message = 'Current visual reset'
        else: return False
        self.save()
        return True
