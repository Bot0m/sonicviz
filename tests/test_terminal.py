import math
import json
import os
from pathlib import Path
import tempfile
import unittest
from sonicviz.state import State
from sonicviz.terminal import TerminalState, Keys, render, terminal_config_path, ansi_color

class TerminalTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.state=TerminalState(Path(self.temp.name)/'terminal.json')
        self.values=[.1+.6*abs(math.sin(i*.18)) for i in range(64)]

    def test_orientations_and_inactive_keys_without_permanent_information(self):
        masks=[]
        for key in '0123':
            self.state.handle(key)
            frame=render(self.state,[.5]*64,0,79,24,'STATUS NOT VISIBLE')
            masks.append([any(c!=' ' for c,_,_ in row) for row in frame.cells])
            self.assertNotIn('SONICVIZ',frame.plain())
            self.assertNotIn('STATUS',frame.plain())
        self.assertEqual(masks[1],list(reversed(masks[0])))
        self.assertTrue(any(masks[2][:12]));self.assertFalse(any(masks[2][12:]))
        self.assertEqual(masks[3],list(reversed(masks[3])))
        odd=render(self.state,[.5]*64,0,79,25)
        mask=[any(c!=' ' for c,_,_ in row) for row in odd.cells]
        self.assertEqual(mask,list(reversed(mask)))
        silent=render(self.state,[0.]*64,0,79,25)
        self.assertFalse(any(c!=' ' for row in silent.cells for c,_,_ in row))
        original=render(self.state,self.values,0,79,24).plain()
        for key in '456789,':
            self.assertFalse(self.state.handle(key));self.assertEqual(self.state.slot,3)
            self.assertEqual(render(self.state,self.values,0,79,24).plain(),original)
        self.state.handle('h')
        self.assertIn('SONICVIZ / TERMINAL',render(self.state,self.values,0,79,24).plain())

    def test_arrows_change_visible_bar_width_and_persist(self):
        before=render(self.state,self.values,0,79,24).plain()
        self.state.handle('right')
        self.assertEqual(self.state.settings['bar_width'],3)
        self.assertNotEqual(render(self.state,self.values,0,79,24).plain(),before)
        loaded=TerminalState(self.state.path)
        self.assertEqual(loaded.settings['bar_width'],3)
        loaded.handle('left')
        self.assertEqual(loaded.settings['bar_width'],2)
        self.assertEqual(render(loaded,self.values,0,79,24).plain(),before)
        loaded.handle('left');loaded.handle('left')
        self.assertEqual(loaded.settings['bar_width'],1)
        loaded.handle('right');loaded.handle('right');loaded.handle('r')
        self.assertEqual(loaded.settings['bar_width'],2)
        self.assertEqual(loaded.settings['palette'],8)
        self.assertEqual(loaded.settings['zoom'],1.0)

    def test_split_arrow_sequences_escape_and_white(self):
        keys=Keys()
        self.assertEqual(keys.feed('\x1b[',now=1),[])
        self.assertEqual(keys.feed('Af9,',now=1.02),['up','f','9',','])
        self.assertEqual(keys.feed('\x1b',now=2),[])
        self.assertEqual(keys.feed('',now=2.1),['escape'])
        frame=render(self.state,self.values,0,79,24)
        self.assertEqual({color for row in frame.cells for char,color,_ in row if char!=' '},{ansi_color((255,255,255))})
        self.assertEqual(terminal_config_path().name,'terminal-preferences.json')

    def test_tiny_sizes_and_silence(self):
        for key in '012389':
            self.state.handle(key)
            for size in [(1,1),(3,2),(15,5)]:
                frame=render(self.state,[0.]*64,0,*size)
                self.assertEqual(len(frame.cells),size[1])
                self.assertTrue(all(len(row)==size[0] for row in frame.cells))

@unittest.skipIf(os.name=='nt','POSIX pseudo-terminal integration')
class TerminalIntegrationTests(unittest.TestCase):
    def test_default_cli_restores_terminal_and_does_not_import_graphics(self):
        import fcntl,pty,select,struct,subprocess,sys,termios,time
        with tempfile.TemporaryDirectory() as d:
            master,slave=pty.openpty()
            self.addCleanup(os.close,master);self.addCleanup(os.close,slave)
            fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack('HHHH',24,80,0,0))
            before=termios.tcgetattr(slave)
            script=('import sys;from sonicviz.app import main;'
                    f'code=main(["--demo","--config",{str(Path(d)/"prefs.json")!r}]);'
                    'assert "pygame" not in sys.modules;assert "moderngl" not in sys.modules;'
                    'print("NO_GRAPHICS_IMPORTED");sys.exit(code)')
            child=subprocess.Popen([sys.executable,'-c',script],stdin=slave,stdout=slave,stderr=slave)
            data=bytearray()
            def collect(until):
                while time.monotonic()<until:
                    if select.select([master],[],[],.03)[0]:
                        try:data.extend(os.read(master,65536))
                        except OSError:break
                    if child.poll() is not None:break
            try:
                collect(time.monotonic()+.3)
                self.assertIn(b'\x1b[?1049h',data)
                self.assertNotIn(b'SONICVIZ / TERMINAL',data)
                os.write(master,b'h');collect(time.monotonic()+.2)
                self.assertIn(b'SONICVIZ / TERMINAL',data)
                os.write(master,b'h12389,,,fb\x1b[A\x1b[C');collect(time.monotonic()+.3)
                fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack('HHHH',18,60,0,0))
                collect(time.monotonic()+.1)
                os.write(master,b'q');collect(time.monotonic()+1)
                child.wait(timeout=2)
                # Drain the final cleanup and sentinel after the process exits.
                while select.select([master],[],[],.01)[0]:data.extend(os.read(master,65536))
                self.assertEqual(child.returncode,0,bytes(data[-800:]))
                self.assertIn(b'\x1b[?1049l',data)
                self.assertIn(b'NO_GRAPHICS_IMPORTED',data)
                saved=json.loads((Path(d)/'prefs.json').read_text())
                self.assertEqual(saved['visuals']['classic']['bar_width'],3)
                self.assertEqual(list(saved['visuals']),['classic'])
                after=termios.tcgetattr(slave)
                # Darwin may set the kernel-maintained PENDIN bit after queued input.
                pending=getattr(termios,'PENDIN',0)
                after[3]&=~pending;before[3]&=~pending
                self.assertEqual(after,before)
            finally:
                if child.poll() is None:child.kill();child.wait()

if __name__=='__main__':unittest.main()
