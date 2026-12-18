import os
from pathlib import Path
import tempfile
import time
import unittest
from sonicviz.audio import Audio, BANDS

@unittest.skipIf(os.name=='nt','POSIX executable fixture; Windows capture still requires device validation')
class AudioTests(unittest.TestCase):
    def test_frames_ignore_title_and_bad_lines_and_process_is_stopped(self):
        with tempfile.TemporaryDirectory() as d:
            fake=Path(d)/'cava'
            fake.write_text('#!/usr/bin/env python3\nimport sys,time\n'
                'print("\\x1b]0;cava\\x07bad line")\n'
                'print(";".join(["500"]*64)+";",flush=True)\n'
                'print(";".join(["1000"]*64)+";",flush=True)\n'
                'print("permission diagnostic",file=sys.stderr,flush=True)\n'
                'time.sleep(30)\n')
            fake.chmod(0o755)
            audio=Audio(str(fake))
            try:
                until=time.monotonic()+3
                while audio.frames<2 and time.monotonic()<until:time.sleep(.01)
                self.assertEqual(audio.frames,2)
                self.assertEqual(audio.snapshot(),[1.0]*BANDS)
                until=time.monotonic()+1
                while not audio.error and time.monotonic()<until:time.sleep(.01)
                self.assertIn('permission diagnostic',audio.error)
            finally:audio.close()
            self.assertIsNotNone(audio.process.poll())

if __name__=='__main__':unittest.main()
