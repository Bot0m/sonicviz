"""Separate CAVA raw-output process. Copyright (c) 2026 Tom Perrocheau. MIT."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

BANDS = 64

def cava_binary(explicit=None):
    candidate = explicit or os.environ.get('SONICVIZ_CAVA') or shutil.which('cava')
    if candidate is None and sys.platform == 'darwin':
        for path in ('/opt/homebrew/bin/cava', '/usr/local/bin/cava'):
            if Path(path).is_file(): candidate = path; break
    if not candidate:
        raise RuntimeError('CAVA not found. macOS: brew install cava. Or pass --cava /path/to/cava.')
    return candidate

class Audio:
    def __init__(self, binary=None):
        self.values = [0.0] * BANDS
        self.frames = 0
        self.error = ''
        self.lock = threading.Lock()
        self.temp = tempfile.TemporaryDirectory(prefix='sonicviz-audio-')
        self.process = None
        self.threads = []
        try:
            config = Path(self.temp.name) / 'config'
            # CAVA chooses its default capture method on Windows and Linux.
            capture = '[input]\nmethod = coreaudio\nsource = tap\n' if sys.platform == 'darwin' else ''
            target = '/dev/stdout'  # CAVA special target on all supported platforms
            config.write_text(f'[general]\nframerate = 60\nbars = {BANDS}\nautosens = 1\nsleep_timer = 0\n'
                              + capture + f'\n[output]\nmethod = raw\nchannels = mono\nraw_target = {target}\ndata_format = ascii\nascii_max_range = 1000\nbar_delimiter = 59\nframe_delimiter = 10\n')
            self.process = subprocess.Popen([cava_binary(binary), '-p', str(config)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
            for target in (self._read, self._stderr):
                thread = threading.Thread(target=target, daemon=True)
                thread.start(); self.threads.append(thread)
        except Exception:
            self.close()
            raise

    def _read(self):
        for line in self.process.stdout:
            # CAVA emits an OSC terminal title even in raw mode. ASCII frame
            # delimiters allow resynchronization without shifting frequency bands.
            line = re.sub(rb'\x1b\][^\x07]*\x07', b'', line)
            try:
                frame = [int(v) for v in line.strip().rstrip(b';').split(b';')]
            except ValueError:
                continue
            if len(frame) != BANDS or any(v < 0 or v > 1000 for v in frame):
                continue
            with self.lock:
                self.values = [v / 1000.0 for v in frame]
                self.frames += 1

    def _stderr(self):
        while True:
            chunk = self.process.stderr.read1(256)
            if not chunk: break
            self.error = (self.error + chunk.decode(errors='replace'))[-3000:]

    def snapshot(self):
        with self.lock: return list(self.values)

    def close(self):
        if self.process:
            if self.process.poll() is None:
                self.process.terminate()
                try: self.process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    self.process.kill(); self.process.wait(timeout=2)
            for thread in self.threads: thread.join(timeout=1)
            for stream in (self.process.stdout, self.process.stderr):
                if stream: stream.close()
        self.temp.cleanup()
