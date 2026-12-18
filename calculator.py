"""Find and restore Windows Calculator without using a keyboard or clipboard."""
import ctypes as c
from ctypes import wintypes as w
import os
import time
from pathlib import Path

user = c.windll.user32
kernel = c.windll.kernel32
kernel.OpenProcess.restype = w.HANDLE
kernel.CloseHandle.argtypes = [w.HANDLE]
kernel.QueryFullProcessImageNameW.argtypes = [w.HANDLE,w.DWORD,w.LPWSTR,c.POINTER(w.DWORD)]
callback = c.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)

def image(hwnd):
    pid=w.DWORD()
    user.GetWindowThreadProcessId(hwnd,c.byref(pid))
    handle=kernel.OpenProcess(0x1000,False,pid.value)
    if not handle: return ''
    try:
        buf=c.create_unicode_buffer(1024)
        length=w.DWORD(len(buf))
        if kernel.QueryFullProcessImageNameW(handle,0,buf,c.byref(length)):
            return os.path.basename(buf.value).lower()
        return ''
    finally:
        kernel.CloseHandle(handle)

def cloaked(hwnd):
    value=w.DWORD()
    # DWM can mark a suspended UWP frame visible even when it is not drawn.
    c.windll.dwmapi.DwmGetWindowAttribute(hwnd,14,c.byref(value),4)
    return bool(value.value)

_verified=None

def frame_id(hwnd):
    pid=w.DWORD()
    user.GetWindowThreadProcessId(hwnd,c.byref(pid))
    return hwnd,pid.value

def window():
    global _verified
    found=[]
    minimized=[]
    names={'calculatorapp.exe','calculator.exe','calc.exe'}
    @callback
    def scan(hwnd,_):
        if not user.IsWindowVisible(hwnd) or user.GetWindow(hwnd,4): return True
        if not user.IsIconic(hwnd) and cloaked(hwnd): return True
        rect=w.RECT()
        if not user.GetWindowRect(hwnd,c.byref(rect)): return True
        if not user.IsIconic(hwnd) and (rect.right-rect.left<100 or rect.bottom-rect.top<80): return True
        owner=image(hwnd)
        if owner=='applicationframehost.exe':
            # Windows can detach the UWP child when the host is minimized.
            if user.IsIconic(hwnd):
                title=c.create_unicode_buffer(128)
                user.GetWindowTextW(hwnd,title,128)
                if _verified==frame_id(hwnd) or title.value.casefold()=='calculator':
                    minimized.append(hwnd)
                return True
            @callback
            def child(h,_):
                if image(h) in names:
                    found.append(hwnd)
                    return False
                return True
            user.EnumChildWindows(hwnd,child,0)
        elif owner in names:
            found.append(hwnd)
        return not found
    active=user.GetForegroundWindow()
    if active and not user.IsIconic(active): scan(active,0)
    if not found and _verified and user.IsWindow(_verified[0]) and _verified==frame_id(_verified[0]):
        scan(_verified[0],0)
        if minimized: return minimized[0]
    if not found: user.EnumWindows(scan,0)
    if found:
        _verified=frame_id(found[0])
        return found[0]
    return minimized[0] if minimized else None

def foreground(hwnd):
    focus=user.GetForegroundWindow()
    return bool(focus and (focus==hwnd or user.IsChild(hwnd,focus))
                and user.IsWindowVisible(hwnd) and not user.IsIconic(hwnd)
                and not cloaked(hwnd))

def show(hwnd):
    if foreground(hwnd): return True
    if user.IsIconic(hwnd):
        user.ShowWindowAsync(hwnd,9)
        for _ in range(20):
            if not user.IsIconic(hwnd): break
            time.sleep(.012)
    user.SetForegroundWindow(hwnd)
    if not foreground(hwnd):
        # Ask the exact target window for accessibility focus. No key injection.
        try:
            from native_actions import automation
            with automation() as (api,_):
                api.ElementFromHandle(hwnd).SetFocus()
        except Exception: pass
    for _ in range(6):
        if foreground(hwnd): return True
        time.sleep(.015)
    return foreground(hwnd)

def open_calculator(cancel):
    if cancel.is_set(): return False
    existing=window()
    if existing:
        restored=user.IsIconic(existing)
        if show(existing):
            if not restored: return True
            if cancel.wait(.18): return False
            if foreground(existing): return True
        # Focus can change during a restore animation. Wait for the visible
        # Calculator instead of starting a second instance.
        if cancel.wait(.16): return False
        current=window()
        if current and show(current): return True
    paths=[str(Path(os.environ['SystemRoot'])/'System32'/'calc.exe'),'calculator:']
    if existing: paths.reverse()
    for path in paths:
        if cancel.is_set(): return False
        try: os.startfile(path)
        except OSError: continue
        deadline=time.monotonic()+2.5
        while not cancel.wait(.055):
            hwnd=window()
            if hwnd and show(hwnd):
                # A transient launch window can be replaced by a UWP host.
                if cancel.wait(.08): return False
                current=window()
                if current and foreground(current): return True
            if time.monotonic()>=deadline: break
    return False
