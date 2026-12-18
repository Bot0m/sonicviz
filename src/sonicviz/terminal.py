"""Unicode terminal renderer. Copyright (c) 2026 Tom Perrocheau, MIT.

Four orientations of the classic spectrum are supported in the terminal.
Slots 4-9 and comma intentionally do nothing.
No SDL, pygame, OpenGL context or graphical window is created here.
"""
import math
import json
from functools import lru_cache
import os
import select
import signal
import sys
import time
from .audio import Audio, BANDS
from .state import State, PALETTES, BACKGROUNDS, config_path

BLOCKS = ' ▁▂▃▄▅▆▇█'
ENTER = '\033[?1049h\033[?25l\033[2J'
LEAVE = '\033[0m\033[?25h\033[?1049l'
ARROWS = {'A':'up','B':'down','C':'right','D':'left'}

def terminal_config_path():
    return config_path().with_name('terminal-preferences.json')

def color_rgb(code):
    return tuple(int(code[i:i+2],16) for i in (1,3,5))

@lru_cache(maxsize=8192)
def ansi_color(color):
    # ANSI 256 colors works in Apple Terminal as well as common Linux terminals.
    candidates=[]
    levels=(0,95,135,175,215,255)
    indices=[min(range(6),key=lambda i:abs(levels[i]-v)) for v in color]
    cube=tuple(levels[i] for i in indices)
    candidates.append((sum((a-b)**2 for a,b in zip(color,cube)),16+36*indices[0]+6*indices[1]+indices[2]))
    gray=min(range(24),key=lambda i:sum((v-(8+10*i))**2 for v in color))
    candidates.append((sum((v-(8+10*gray))**2 for v in color),232+gray))
    return min(candidates)[1]

@lru_cache(maxsize=4096)
def palette_color(palette,t):
    t=max(0.,min(.999999,t))*(len(palette)-1)
    i=int(t);f=t-i
    a=color_rgb(palette[i]);b=color_rgb(palette[i+1])
    return tuple(round(x+(y-x)*f) for x,y in zip(a,b))

class Frame:
    def __init__(self,width,height,background):
        self.width=width;self.height=height
        self.background=ansi_color(background)
        self.cells=[[(' ',15,False)]*width for _ in range(height)]

    def put(self,x,y,char,color,inverted=False):
        if 0<=x<self.width and 0<=y<self.height:
            self.cells[y][x]=(char,ansi_color(color),inverted)

    def text(self,x,y,text,color=(230,235,240)):
        for offset,char in enumerate(text):self.put(x+offset,y,char,color)

    def plain(self):
        return '\n'.join(''.join(c for c,_,_ in row) for row in self.cells)

    def ansi(self):
        chunks=['\033[H',f'\033[48;5;{self.background}m']
        last=None;reverse=False
        for y,row in enumerate(self.cells):
            if y:chunks.append('\r\n')
            for char,color,inverted in row:
                if inverted!=reverse:
                    chunks.append('\033[7m' if inverted else '\033[27m');reverse=inverted
                if color!=last:
                    chunks.append(f'\033[38;5;{color}m');last=color
                chunks.append(char)
        chunks.append('\033[0m')
        return ''.join(chunks)

class TerminalState(State):
    """Four orientations of the classic spectrum; shared terminal settings."""
    def __init__(self,path=None):
        super().__init__(path or terminal_config_path())
        try:
            raw=json.loads(self.path.read_text())['visuals']['classic'].get('bar_width',2)
            if type(raw) is int:self.settings['bar_width']=max(1,min(32,raw))
        except (OSError,ValueError,KeyError,TypeError,AttributeError):
            pass
        self.settings['zoom']=1.0  # Old terminal zoom is superseded by bar width.

    @property
    def shader(self):
        return 'classic'

    @property
    def title(self):
        return ('Bottom', 'Top', 'Center up', 'Center symmetric')[self.slot]

    @property
    def settings(self):
        settings=super().settings
        settings.setdefault('bar_width',2)
        return settings

    def handle(self,key):
        if key in '0123' and len(key)==1:
            self.slot=int(key)
            return True
        if key in '456789,' and len(key)==1:
            return False
        if key in ('left','right'):
            delta=-1 if key=='left' else 1
            self.settings['bar_width']=max(1,min(32,self.settings['bar_width']+delta))
            self.save()
            return True
        return super().handle(key)

def render(state,values,elapsed,width,height,status=''):
    width=max(1,width);height=max(1,height)
    bg=color_rgb(BACKGROUNDS[state.settings['background']][1])
    frame=Frame(width,height,bg)
    palette=tuple(PALETTES[state.settings['palette']][1])
    gain=state.settings['gain']
    values=[min(1.,max(0.,v*gain)) for v in values]
    if not values:values=[0.]*BANDS
    bar_width=min(width,state.settings.get('bar_width',2))
    step=bar_width+1
    count=max(1,(width+1)//step)
    for n in range(count):
        amp=values[min(len(values)-1,int(n*len(values)/count))]
        middle=height//2
        for row in range(height):
            inverted=False
            if state.slot==0:
                distance=height-1-row;extent=height
            elif state.slot==1:
                distance=row;extent=height;inverted=True
            elif state.slot==2:
                if row>=middle:continue
                distance=middle-1-row;extent=middle
            else:
                center=(height-1)/2
                distance=abs(row-center)-(1 if height%2 else .5)
                extent=height//2;inverted=row>center
            level=int(max(0.,min(8.,amp*extent*8-distance*8)))
            if state.slot==3 and height%2 and row==middle:
                level=8 if amp>0 else 0
            partial_inverse=inverted and 0<level<8
            char=BLOCKS[8-level if partial_inverse else level]
            col=palette_color(palette,distance/max(1,extent))
            for dx in range(bar_width):frame.put(n*step+dx,row,char,col,partial_inverse)
    if state.help:
        # All labels, settings and transient information are restricted to h.
        lines=['SONICVIZ / TERMINAL', f'{state.slot}  Classic / {state.title}',
            '0 Bottom   1 Top   2 Center up   3 Center symmetric',
            'f Palette   b Background   Up/Down Sensitivity',
            'Left Narrower bars   Right Wider bars',
            'r Reset classic   h Help   q/Esc Quit',
            f'Palette: {PALETTES[state.settings["palette"]][0]}   Background: {BACKGROUNDS[state.settings["background"]][0]}',
            f'Sensitivity: {gain:.1f}x   Bar width: {state.settings.get("bar_width",2)}',
            '4-9 and comma are inactive in the terminal.',
            'All graphical visuals: sonicviz --graphics',
            'Preferences saved separately from graphics.',state.message or status or state.warning]
        for row,text in enumerate(lines[:height]):
            for x in range(width):frame.put(x,row,' ',(235,240,245))
            frame.text(1,row,text[:max(0,width-2)])
    return frame

class Keys:
    def __init__(self):self.pending='';self.since=0.
    def feed(self,text,now=None):
        now=time.monotonic() if now is None else now
        if text:
            if not self.pending:self.since=now
            self.pending+=text
        result=[]
        while self.pending:
            if self.pending[0]!='\x1b':
                result.append(self.pending[0].lower());self.pending=self.pending[1:];continue
            if len(self.pending)>=3 and self.pending[1] in '[O' and self.pending[2] in ARROWS:
                result.append(ARROWS[self.pending[2]]);self.pending=self.pending[3:];continue
            if self.pending in ('\x1b','\x1b[','\x1bO') and now-self.since<.08:break
            result.append('escape');self.pending=self.pending[1:]
        return result

class Screen:
    def __enter__(self):
        self.fd=sys.stdin.fileno();self.old=None
        if os.name=='nt':
            import ctypes
            self.kernel=ctypes.windll.kernel32
            self.kernel.GetStdHandle.argtypes=[ctypes.c_long]
            self.kernel.GetStdHandle.restype=ctypes.c_void_p
            self.kernel.GetConsoleMode.argtypes=[ctypes.c_void_p,ctypes.POINTER(ctypes.c_ulong)]
            self.kernel.SetConsoleMode.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
            self.handle=self.kernel.GetStdHandle(-11)
            mode=ctypes.c_ulong()
            if not self.kernel.GetConsoleMode(self.handle,ctypes.byref(mode)):
                raise RuntimeError('A Windows terminal with ANSI support is required.')
            self.old=mode.value
            if not self.kernel.SetConsoleMode(self.handle,mode.value|0x0004):
                raise RuntimeError('Could not enable Windows ANSI output.')
        else:
            import termios,tty
            self.old=termios.tcgetattr(self.fd)
            tty.setcbreak(self.fd)
        try:sys.stdout.write(ENTER);sys.stdout.flush()
        except BaseException:
            self.__exit__(None,None,None);raise
        return self

    def read(self):
        if os.name=='nt':
            import msvcrt
            if not msvcrt.kbhit():return ''
            char=msvcrt.getwch()
            if char in ('\x00','\xe0'):
                return {'H':'\x1b[A','P':'\x1b[B','M':'\x1b[C','K':'\x1b[D'}.get(msvcrt.getwch(),'')
            return char
        if select.select([self.fd],[],[],0)[0]:return os.read(self.fd,1024).decode('utf-8',errors='ignore')
        return ''

    def __exit__(self,*_):
        try:sys.stdout.write(LEAVE);sys.stdout.flush()
        finally:
            if self.old is not None:
                if os.name=='nt':self.kernel.SetConsoleMode(self.handle,self.old)
                else:
                    import termios
                    termios.tcsetattr(self.fd,termios.TCSADRAIN,self.old)

def run(args):
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print('SonicViz: run in an interactive terminal, or use --graphics for a window.',file=sys.stderr)
        return 2
    state=TerminalState(args.config or terminal_config_path())
    audio=None;error='';result=0
    old_handler=signal.getsignal(signal.SIGTERM)
    def stopped(*_):raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,stopped)
    try:
        if not args.demo:audio=Audio(args.cava)
        keys=Keys();started=time.monotonic()
        with Screen() as screen:
            running=True
            while running:
                tick=time.monotonic();elapsed=tick-started
                for key in keys.feed(screen.read()):
                    if key in ('q','escape','\x03'):running=False
                    else:
                        try:state.handle(key)
                        except OSError as exc:state.message=f'Could not save: {exc}'
                if not running:break
                status=''
                if audio:
                    if audio.process.poll() is not None:
                        error=audio.error or 'CAVA stopped. Check audio permission for your terminal.'
                        result=1;break
                    values=audio.snapshot()
                    if audio.frames==0:status='Waiting for audio; check system audio recording permission.'
                else:
                    values=[.06+.55*abs(math.sin(i*.17+elapsed*1.8)) for i in range(BANDS)]
                    status='DEMO: synthetic animation, no audio capture.'
                size=os.get_terminal_size(sys.stdout.fileno())
                width=max(1,min(240,size.columns-1));height=max(1,min(80,size.lines))
                frame=render(state,values,elapsed,width,height,status)
                sys.stdout.write(frame.ansi());sys.stdout.flush()
                time.sleep(max(0.,1/30-(time.monotonic()-tick)))
    except KeyboardInterrupt:
        pass
    except (OSError,RuntimeError) as exc:
        error=str(exc);result=1
    finally:
        if audio:audio.close()
        signal.signal(signal.SIGTERM,old_handler)
    if error:print(f'SonicViz: {error}',file=sys.stderr)
    return result
