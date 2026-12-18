import os,tempfile,math
os.environ['PYGAME_HIDE_SUPPORT_PROMPT']='1'
import pygame
from pathlib import Path
from sonicviz.app import Renderer
from sonicviz.state import State
pygame.display.init();pygame.font.init()
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION,3)
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION,3)
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK,pygame.GL_CONTEXT_PROFILE_CORE)
pygame.display.gl_set_attribute(pygame.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG,1)
pygame.display.set_mode((1000,650),pygame.OPENGL|pygame.DOUBLEBUF)
r=Renderer()
try:
 with tempfile.TemporaryDirectory() as d:
  s=State(Path(d)/'prefs.json')
  vals=[.15+.6*abs(math.sin(i*.18)) for i in range(64)]
  size=(1000,650);output=Path('work/feedback-fixes');output.mkdir(parents=True,exist_ok=True)
  r.render(s,vals,1.,'',size)
  pixels=r.ctx.screen.read(components=3,alignment=1)
  assert all(pixels[i]==pixels[i+1]==pixels[i+2] for i in range(0,len(pixels),3))
  assert pixels[-3000:]==b'\0'*3000  # Empty top row; no header text.
  r.screenshot(output/'0-white-clean.png',size)
  s.handle('h');r.render(s,vals,1.,'',size)
  assert r.ctx.screen.read(components=3,alignment=1)!=pixels
  r.screenshot(output/'help.png',size)
  s.handle('h')
  # Thickness changes geometry while the camera remains fixed on every effect.
  for slot in '01345':
   s.handle(slot);s.handle('r')
   r.render(s,vals,1.,'',size)
   before=r.ctx.screen.read(viewport=(0,0,*size),components=3,alignment=1)
   for _ in range(8):s.handle('right')
   r.render(s,vals,1.,'',size)
   after=r.ctx.screen.read(viewport=(0,0,*size),components=3,alignment=1)
   assert before!=after,('thickness has no visible effect',slot)
   assert r.programs[s.shader][0]['sonic_zoom'].value==1.0
  s.handle('3');s.handle('r');masks=[]
  for orientation in range(4):
   r.render(s,[.4]*64,0.,'',size)
   data=r.ctx.screen.read(viewport=(0,0,*size),components=3,alignment=1)
   masks.append([any(data[y*size[0]*3:(y+1)*size[0]*3]) for y in range(size[1])])
   r.screenshot(output/f'3-orientation-{orientation}.png',size)
   s.handle(',')
  assert masks[1]==list(reversed(masks[0]))
  assert not any(masks[2][:size[1]//2]) and any(masks[2][size[1]//2:])
  assert masks[3]==list(reversed(masks[3]))
  print('Verified: white, h-only help, visible thickness with fixed camera on available slots, and all four graphic bar orientations.')
finally:r.close();pygame.quit()
