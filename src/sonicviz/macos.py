"""Per-process macOS window policy. Copyright (c) 2026 Tom Perrocheau. MIT.

Uses public AppKit activationPolicy APIs through the Objective-C runtime.
No global Dock preference is modified, and no additional Python dependency
is needed. Call only on the main thread after SDL has initialized NSApp.
"""
import os
import sys


def prepare_graphics():
    if sys.platform == 'darwin':
        # Must precede SDL initialization: do not promote the Python process
        # to an ordinary Dock application while SDL creates NSApplication.
        os.environ['SDL_MAC_BACKGROUND_APP'] = '1'


class AccessoryWindow:
    def __init__(self):
        import ctypes as c
        import ctypes.util
        import threading
        if sys.platform != 'darwin':
            raise RuntimeError('AccessoryWindow is macOS-only')
        if threading.current_thread() is not threading.main_thread():
            raise RuntimeError('AppKit must run on the main thread')
        self.c = c
        self.appkit = c.CDLL('/System/Library/Frameworks/AppKit.framework/AppKit')
        self.objc = c.CDLL(ctypes.util.find_library('objc'))
        self.objc.objc_getClass.argtypes = [c.c_char_p]
        self.objc.objc_getClass.restype = c.c_void_p
        self.objc.sel_registerName.argtypes = [c.c_char_p]
        self.objc.sel_registerName.restype = c.c_void_p
        self.ptr = c.CFUNCTYPE(c.c_void_p,c.c_void_p,c.c_void_p)(('objc_msgSend',self.objc))
        self.integer = c.CFUNCTYPE(c.c_long,c.c_void_p,c.c_void_p)(('objc_msgSend',self.objc))
        self.boolean = c.CFUNCTYPE(c.c_bool,c.c_void_p,c.c_void_p)(('objc_msgSend',self.objc))
        self.set_policy = c.CFUNCTYPE(c.c_bool,c.c_void_p,c.c_void_p,c.c_long)(('objc_msgSend',self.objc))
        self.send_bool = c.CFUNCTYPE(None,c.c_void_p,c.c_void_p,c.c_bool)(('objc_msgSend',self.objc))
        self.send_object = c.CFUNCTYPE(None,c.c_void_p,c.c_void_p,c.c_void_p)(('objc_msgSend',self.objc))
        self.app = self.ptr(self.objc.objc_getClass(b'NSApplication'),self.selector('sharedApplication'))
        if not self.app or not self.set_policy(self.app,self.selector('setActivationPolicy:'),1):
            raise RuntimeError('Could not set the macOS accessory activation policy')

    def selector(self,name):
        return self.objc.sel_registerName(name.encode('ascii'))

    def activate(self):
        # Accessory apps may be activated and own a key window without a Dock icon.
        self.set_policy(self.app,self.selector('setActivationPolicy:'),1)
        self.send_bool(self.app,self.selector('activateIgnoringOtherApps:'),True)
        windows = self.ptr(self.app,self.selector('windows'))
        window = self.ptr(windows,self.selector('firstObject')) if windows else None
        if window:
            self.send_object(window,self.selector('makeKeyAndOrderFront:'),None)

    def status(self):
        window = self.ptr(self.app,self.selector('keyWindow'))
        return {
            'activation_policy': self.integer(self.app,self.selector('activationPolicy')),
            'active': bool(self.boolean(self.app,self.selector('isActive'))),
            'key_window': bool(window and self.boolean(window,self.selector('isKeyWindow'))),
        }
