"""SonicViz keyboard visualizer. Copyright (c) 2026 Tom Perrocheau. MIT."""
import argparse
import array
import json
import math
import os
import sys
import time
from importlib.resources import files
from pathlib import Path

os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
from . import __version__
from .audio import Audio, BANDS
from .state import State, PALETTES, BACKGROUNDS, ORION, VISUALS, config_path

def rgb(code):
    return tuple(int(code[i:i+2], 16)/255 for i in (1, 3, 5))

class Renderer:
    def __init__(self):
        import moderngl
        import pygame
        self.gl = moderngl
        self.ctx = moderngl.create_context(require=330)
        vertices = array.array('f', [-1,-1, 1,-1, -1,1, 1,1])
        self.buffer = self.ctx.buffer(vertices.tobytes())
        self.programs = {}
        vertex = files('sonicviz').joinpath('shaders/vertex.glsl').read_text()
        for shader in dict.fromkeys([v[1] for v in VISUALS.values()] + ORION):
            fragment = files('sonicviz').joinpath(f'shaders/{shader}.frag').read_text()
            if shader == 'bar_spectrum':
                fragment = fragment.replace('fragCoord', 'sonicCoord')
                fragment = fragment.replace('in vec2 sonicCoord;', 'in vec2 fragCoord;\nvec2 sonicCoord;\nuniform int sonic_orientation;')
                fragment = fragment.replace('void main()', 'void cava_main()')
                fragment += '''
void main() {
    sonicCoord = fragCoord;
    if (sonic_orientation == 1) sonicCoord.y = 1.0 - fragCoord.y;
    if (sonic_orientation == 2) {
        if (fragCoord.y < 0.5) { fragColor = vec4(bg_color,1); return; }
        sonicCoord.y = (fragCoord.y - 0.5) * 2.0;
    }
    if (sonic_orientation == 3) sonicCoord.y = abs(fragCoord.y - 0.5) * 2.0;
    cava_main();
}
'''
            program = self.ctx.program(vertex_shader=vertex, fragment_shader=fragment)
            vao = self.ctx.vertex_array(program, [(self.buffer, '2f', 'position')])
            self.programs[shader] = (program, vao)
        self.text_program = self.ctx.program(vertex_shader='''#version 330
in vec2 position; out vec2 uv;
void main(){gl_Position=vec4(position,0,1);uv=(position+1.0)*0.5;}
''', fragment_shader='''#version 330
in vec2 uv;out vec4 color;uniform sampler2D image;
void main(){color=texture(image,uv);}
''')
        self.text_vao = self.ctx.vertex_array(self.text_program, [(self.buffer, '2f', 'position')])
        self.font = pygame.font.Font(None, 23)
        self.heading = pygame.font.Font(None, 30)
        self.texture = None
        self.overlay_key = None
        self.previous = [0.0]*512

    def uniform(self, program, name, value):
        if name in program:
            program[name].value = value

    def render(self, state, values, elapsed, status, size):
        import pygame
        ctx = self.ctx
        ctx.viewport = (0, 0, *size)
        ctx.clear(*rgb(BACKGROUNDS[state.settings['background']][1]))
        program, vao = self.programs[state.shader]
        factor = state.settings['element_width'] / 8.0
        if state.shader != 'eye_of_phi':
            count = max(4,min(512,round(len(values)/factor)))
            original = values
            values = []
            for i in range(count):
                x = i * (len(original)-1) / max(1,count-1)
                j = int(x); f = x-j
                values.append(original[j]*(1-f)+original[min(j+1,len(original)-1)]*f)
        padded = values + [0.0]*(512-len(values))
        for name, value in [('bars', padded), ('previous_bars', self.previous),
                            ('gradient_colors', [rgb(c) for c in PALETTES[state.settings['palette']][1]] + [(0.,0.,0.)]* (8-len(PALETTES[state.settings['palette']][1])) )]:
            if name in program:
                # GLSL optimizes unused tails; use the actual active array size.
                count = program[name].array_length
                program[name].value = value[:count]
        self.previous = padded
        colors = PALETTES[state.settings['palette']][1]
        settings = {'bars_count': len(values), 'bar_width': max(1,round((2 if state.slot == 4 else 12)*factor)),
            'bar_spacing': 0 if state.slot == 4 else 2,
            'bg_color': rgb(BACKGROUNDS[state.settings['background']][1]),
            'fg_color': rgb(colors[0]), 'gradient_count': len(colors),
            'shader_time': elapsed, 'u_resolution': (*map(float,size), 0.),
            'sonic_zoom': 1.0, 'sonic_thickness': factor,
            'sonic_orientation': state.settings.get('orientation',0),
            'sonic_recolor': 0 if state.settings.get('native_colors', False) else 1}
        for name, value in settings.items(): self.uniform(program, name, value)
        ctx.disable(self.gl.BLEND)
        vao.render(self.gl.TRIANGLE_STRIP)
        if not state.help:
            return  # Unobstructed visuals: information appears only with h.
        overlay_key = (state.slot, state.variant, tuple(state.settings.values()), state.help,
                       state.message, status, size)
        if self.overlay_key != overlay_key:
            self.overlay_key = overlay_key
            surface = pygame.Surface(size, pygame.SRCALPHA)
            pygame.draw.rect(surface, (6,10,18,225), (0,0,size[0],76))
            title = f'{state.slot}  {state.title}     /     SONICVIZ'
            surface.blit(self.heading.render(title,True,(240,244,250)),(22,12))
            palette = 'Original CAVA' if state.settings.get('native_colors', False) else PALETTES[state.settings['palette']][0]
            background = BACKGROUNDS[state.settings['background']][0]
            line = f'{palette}   |   {background}   |   Sensitivity {state.settings["gain"]:.1f}x   |   Thickness {state.settings["element_width"]}'
            surface.blit(self.font.render(line,True,(170,188,207)),(22,46))
            footer = state.message or status or '0–5 visuals   /   , variants   /   f palette   /   b background   /   h help'
            pygame.draw.rect(surface,(6,10,18,225),(0,size[1]-40,size[0],40))
            surface.blit(self.font.render(footer[:125],True,(204,217,232)),(22,size[1]-28))
            if state.help:
                lines = ['KEYBOARD', '0  Classic (startup)    1  Northern Lights',
                    '2  Reserved (licensing)    3  Spectrum Bars', '6 / 7 / 8 / 9  Reserved for your creations',
                    '4  Winamp Spectrum    5  Orion Circle', ',  Next variant (3: orientation / 5: Orion)',
                    'f  Next harmonious palette    b  Next background',
                    'Up / Down  Sensitivity    Left / Right  Element thickness',
                    'r  Reset current visual    h  Toggle help',
                    'q / Escape  Quit', 'Preferences save automatically. Startup always uses 0.',
                    'Audio analysis: CAVA / Karl Stavestrand (MIT)',
                    'CAVA and Orion authors credited in THIRD_PARTY_NOTICES.md.']
                panel = pygame.Rect(30,96,min(740,size[0]-60),len(lines)*29+28)
                pygame.draw.rect(surface,(9,15,27,242),panel,border_radius=14)
                for i,text in enumerate(lines):
                    surface.blit(self.font.render(text,True,(224,233,246)),(48,112+i*29))
            if self.texture: self.texture.release()
            self.texture = ctx.texture(size,4,pygame.image.tobytes(surface,'RGBA',True))
            self.texture.filter = (self.gl.LINEAR,self.gl.LINEAR)
        self.texture.use(0)
        self.text_program['image'].value = 0
        ctx.enable(self.gl.BLEND)
        ctx.blend_func = self.gl.SRC_ALPHA,self.gl.ONE_MINUS_SRC_ALPHA
        self.text_vao.render(self.gl.TRIANGLE_STRIP)
        ctx.disable(self.gl.BLEND)

    def screenshot(self, path, size):
        import pygame
        data = self.ctx.screen.read(viewport=(0,0,*size),components=3,alignment=1)
        image = pygame.image.frombytes(data,size,'RGB')
        pygame.image.save(pygame.transform.flip(image,False,True),str(path))

    def close(self):
        if self.texture: self.texture.release()
        self.text_vao.release(); self.text_program.release()
        for program,vao in self.programs.values(): vao.release(); program.release()
        self.buffer.release(); self.ctx.release()

def main(argv=None):
    parser = argparse.ArgumentParser(description='SonicViz — live audio visuals powered by CAVA')
    parser.add_argument('--version',action='version',version=f'SonicViz {__version__}')
    parser.add_argument('--graphics',action='store_true',help='Use the OpenGL window instead of the terminal')
    parser.add_argument('--demo',action='store_true',help='Synthetic animation; does not capture audio')
    parser.add_argument('--cava',help='Path to external CAVA executable')
    parser.add_argument('--config',type=Path,help='Alternate preferences JSON file')
    parser.add_argument('--self-test',type=Path,metavar='OUTPUT_DIR',help='Test controls and render all effects with synthetic data')
    parser.add_argument('--audio-check',action='store_true',help='Read real CAVA frames for five seconds, then exit')
    args = parser.parse_args(argv)
    audio = None
    renderer = None
    try:
        if args.audio_check:
            audio = Audio(args.cava)
            until = time.monotonic()+5
            peak = 0.0
            while time.monotonic()<until and audio.process.poll() is None:
                peak = max(peak,max(audio.snapshot())); time.sleep(.05)
            print(json.dumps({'frames':audio.frames,'peak':peak,'stderr':audio.error,'exit':audio.process.poll()}))
            return 0 if audio.frames else 1
        if not args.graphics and not args.self_test:
            from .terminal import run
            return run(args)
        from .macos import prepare_graphics
        prepare_graphics()
        import pygame
        pygame.display.init(); pygame.font.init()
        accessory = None
        if sys.platform == 'darwin':
            from .macos import AccessoryWindow
            accessory = AccessoryWindow()
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION,3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION,3)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK,pygame.GL_CONTEXT_PROFILE_CORE)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG,1)
        pygame.display.set_mode((1100,720),pygame.OPENGL|pygame.DOUBLEBUF|pygame.RESIZABLE,vsync=1)
        pygame.display.set_caption(f'SonicViz {__version__}')
        if accessory:
            accessory.activate()
            pygame.event.pump()
        state = State(args.config or (args.self_test / "preferences.json" if args.self_test else None))
        renderer = Renderer()
        if not (args.demo or args.self_test): audio = Audio(args.cava)
        clock = pygame.time.Clock(); start = time.monotonic(); running = True
        if args.self_test:
            args.self_test.mkdir(parents=True,exist_ok=True)
            reports=[]
            for key in ['0','1','3',',',',',',','4','5',',',',',',']:
                state.handle(key)
                for control in ['f','b','up','down','right','left','h','h']:
                    state.handle(control)
                for frame in range(3):
                    pygame.event.pump()
                    values=[.12+.65*abs(math.sin(i*.18+frame*.1)) for i in range(BANDS)]
                    renderer.render(state,values,frame*.1,'SELF TEST — synthetic audio',(1100,720))
                    if frame==2:renderer.screenshot(args.self_test/f'{state.slot}-{state.shader}-{state.settings.get("orientation",0)}.png',(1100,720))
                    pygame.display.flip()
                reports.append({'slot':state.slot,'shader':state.shader,'render':'ok'})
            before=state.slot
            for key in '6789':
                state.handle(key); assert state.slot==before
            state.handle('r');state.save()
            assert State(state.path).slot==0
            if accessory:
                native_status = accessory.status()
                assert native_status['activation_policy'] == 1, native_status
                assert native_status['active'] and native_status['key_window'], native_status
                (args.self_test/'macos-window.json').write_text(json.dumps(native_status,indent=2)+'\n')
            (args.self_test/'report.json').write_text(json.dumps(reports,indent=2)+'\n')
            print(f'Rendered {len(reports)} effects, controls and saved preferences checked.')
            return 0
        while running:
            for event in pygame.event.get():
                if event.type==pygame.QUIT: running=False
                elif event.type==pygame.KEYDOWN:
                    key=pygame.key.name(event.key)
                    if key in ('q','escape'): running=False
                    else:
                        if event.unicode and event.unicode in '0123456789,': key=event.unicode
                        try: state.handle(key)
                        except OSError as exc:state.message=f'Could not save preferences: {exc}'
            elapsed=time.monotonic()-start
            if audio:
                values=audio.snapshot()
                if audio.process.poll() is not None:
                    status='CAVA stopped — check Terminal for the error'
                    print(audio.error or 'CAVA stopped without an error message.',file=sys.stderr)
                    running=False
                elif not audio.frames and elapsed>3:
                    status='Waiting for audio — check system audio recording permission for Terminal'
                else: status=''
            else:
                values=[(.08+.45*abs(math.sin(i*.13+elapsed*1.6)))*(.6+.4*math.sin(elapsed*.7)**2) for i in range(BANDS)]
                status='DEMO — synthetic animation, no audio capture'
            values=[min(1.0,max(0.0,v*state.settings['gain'])) for v in values]
            size=pygame.display.get_window_size()
            if min(size)>0:
                renderer.render(state,values,elapsed,state.warning or status,size)
                pygame.display.flip()
            clock.tick(60)
        return 1 if audio and audio.process.poll() not in (None,0) else 0
    except Exception as exc:
        print(f'SonicViz: {exc}',file=sys.stderr)
        return 1
    finally:
        if audio:audio.close()
        if renderer:renderer.close()
        if 'pygame' in sys.modules:
            import pygame
            pygame.quit()

def cli():
    raise SystemExit(main())

if __name__=='__main__':cli()
