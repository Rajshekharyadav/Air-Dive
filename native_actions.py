"""Deterministic Windows actions. No arbitrary evaluation or shell input."""
import os
import re
import subprocess
import time
import winreg
from decimal import Decimal, InvalidOperation
from pathlib import Path
from contextlib import contextmanager
import calculator as win

ONES='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
NUMBERS={word:str(i) for i,word in enumerate(ONES)}
NUMBERS.update({word:str(i) for i,word in enumerate('शून्य एक दो तीन चार पाँच छह सात आठ नौ दस'.split())})
NUMBERS.update({'पांच':'5','छः':'6','टू':'2','फोर':'4'})
TENS={w:10*i for i,w in enumerate('x x twenty thirty forty fifty sixty seventy eighty ninety'.split()) if i>=2}
OPS={'+':'plus','-':'minus','*':'multiply','/':'divide'}
VOCAB=ONES+list(TENS)+('new tab a another browser in on calculate what is add plus minus times multiplied by divided multiply divide and equals equal with '
                      'using to from the no not never do don t stop cancel open launch start please windows calculator').split()

def number(s):
    s=s.strip()
    if re.fullmatch(r'\d{1,8}(?:\.\d{1,5})?',s):
        return format(Decimal(s),'f')
    if s in NUMBERS: return NUMBERS[s]
    words=s.split()
    if words and words[0] in TENS:
        if len(words)==1: return str(TENS[words[0]])
        if len(words)==2 and words[1] in ONES[1:10]:
            return str(TENS[words[0]]+int(NUMBERS[words[1]]))

def arithmetic(text):
    s=' '.join(text.casefold().replace(',',' ').split()).strip(' .!?।')
    s=re.sub(r' (?:for me|please)$','',s)
    s=re.sub(r'^(?:कैलकुलेटर|calculator) (?:में|पर|में जाकर|pe|mein|me) ', '', s)
    s=re.sub(r' (?:कैलकुलेट|calculate) (?:करो|कर दो|kar do|karo)$','',s)
    s=re.sub(r'^(?:please |can you |could you |भाई |प्लीज )+','',s)
    s=re.sub(r'^(?:open (?:the )?calculator (?:and |then )?|(?:calculator|कैलकुलेटर) (?:में |पर |mein |me |pe |par )?)','',s)
    s=re.sub(r'^(?:calculate karo|calculate|compute|what is|what’s|कैलकुलेट|कितना है) +','',s)
    s=re.sub(r"^what's +",'',s)
    s=re.sub(r' (?:on|using|with|in) (?:the |a |my )?(?:windows )?calculator(?: app)?$','',s)
    s=re.sub(r' (?:(?:calculator|कैलकुलेटर) (?:में |पर |mein |me |pe |par )?)?(?:calculate karo|करो|कर दो|कैलकुलेट करो|जोड़ो|कितना होता है)$','',s)
    s=re.sub(r'^add (.+?) and (.+)$',r'\1 + \2',s)
    s=re.sub(r'^multiply (.+?) by (.+)$',r'\1 * \2',s)
    s=re.sub(r'^divide (.+?) by (.+)$',r'\1 / \2',s)
    for pattern, op in [(r'plus|प्लस|जोड़','+'),(r'minus|माइनस','-'),(r'multiplied by|times|into|गुणा|x','*'),(r'divided by|divide by|भाग','/')]:
        s=re.sub(r'(?<!\S)(?:'+pattern+r')(?!\S)',op,s)
    s=re.sub(r'(?<=\d)x(?=\d)','*',s)
    s=s.replace('×','*').replace('÷','/').replace('−','-')
    parts=re.split(r'([+*/-])',s)
    if len(parts)!=3: return None
    left,op,right=parts
    left,right=number(left),number(right)
    if left is not None and right is not None: return f'math:{left}:{op}:{right}'

def intent(text):
    s=' '.join(text.casefold().split()).strip(' .!?,।')
    s=re.sub(r'^(?:please |can you |could you |प्लीज |भाई )+','',s)
    s=re.sub(r' (?:please|for me)$','',s)
    s=s.replace('गूगल क्रोम','chrome').replace('क्रोम','chrome').replace('एज','edge').replace('ब्रेव','brave')
    s=s.replace('नया टैब','new tab').replace('न्यू टैब','new tab').replace('naya tab','new tab')
    s=re.sub(r'^(?:open|create|launch|ओपन) (?:up )?','',s)
    s=re.sub(r' (?:खोलो|खोल दो|ओपन करो|ओपन कर दो|kholo|khol do|open karo|open kar do)$','',s)
    b=r'(?:(?:google|microsoft) )?(chrome|edge|brave|firefox)'
    match=re.fullmatch(r'(?:'+b+r'(?: में| me| mein)? )?(?:a |एक |ek )?(?:new|another) (?:browser )?tab(?: (?:in|on|using) '+b+r')?',s)
    if match and not (match[1] and match[2]): return 'tab:'+(match[1] or match[2] or '')
    return arithmetic(text)

BROWSERS={
 'edge':('msedge.exe','Microsoft/Edge/Application/msedge.exe','edge://newtab/'),
 'chrome':('chrome.exe','Google/Chrome/Application/chrome.exe','chrome://newtab/'),
 'brave':('brave.exe','BraveSoftware/Brave-Browser/Application/brave.exe','brave://newtab/'),
 'firefox':('firefox.exe','Mozilla Firefox/firefox.exe','about:newtab'),
}
def browser_for_tab():
    active=win.image(win.user.GetForegroundWindow())
    for name,(exe,_,_) in BROWSERS.items():
        if exe==active: return name
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\Shell\Associations\UrlAssociations\https\UserChoice') as k:
            default=winreg.QueryValueEx(k,'ProgId')[0].lower()
            for name in BROWSERS:
                if name in default: return name
    except OSError: pass
    return 'edge'

def find_window(exe):
    found=[]
    @win.callback
    def visit(hwnd,_):
        if not win.user.IsWindowVisible(hwnd) or win.user.GetWindow(hwnd,4):
            return True
        if win.image(hwnd)!=exe or (not win.user.IsIconic(hwnd) and win.cloaked(hwnd)):
            return True
        if exe in ('msedge.exe','chrome.exe','brave.exe'):
            cls=win.c.create_unicode_buffer(128)
            win.user.GetClassNameW(hwnd,cls,128)
            if cls.value!='Chrome_WidgetWin_1': return True
        found.append(hwnd)
        return False
    win.user.EnumWindows(visit,0)
    return found[0] if found else None

def ensure_app(exe,cancel):
    deadline=time.monotonic()+3
    while not cancel.is_set():
        hwnd=find_window(exe)
        if hwnd and win.show(hwnd): return True
        if time.monotonic()>=deadline or cancel.wait(.06): break
    return False

def tab_count(hwnd):
    """Use the tab strip class, not the page's tab-like widgets."""
    with automation() as (api,u):
        root=api.ElementFromHandle(hwnd)
        classes={'msedge.exe':'EdgeTab','chrome.exe':'Tab','brave.exe':'BraveTab'}
        cls=classes.get(win.image(hwnd))
        if cls:
            count=root.FindAll(4,api.CreatePropertyCondition(30012,cls)).Length
            if count: return count
        return root.FindAll(4,api.CreatePropertyCondition(30003,50019)).Length

def tab_button(hwnd,cancel):
    with automation() as (api,u):
        root=api.ElementFromHandle(hwnd)
        for cls in ('EdgeNewTabButton','NewTabButton','BraveNewTabButton'):
            button=root.FindFirst(4,api.CreatePropertyCondition(30012,cls))
            if not button or button.CurrentControlType!=50000: continue
            if not button.CurrentIsEnabled or cancel.is_set() or not win.foreground(hwnd): return False
            button.GetCurrentPattern(10000).QueryInterface(u.IUIAutomationInvokePattern).Invoke()
            return True
    return False

def new_tab(browser, cancel):
    name=browser or browser_for_tab()
    exe,relative,page=BROWSERS[name]
    if cancel.is_set(): return False
    original=find_window(exe)
    count=0
    invoked=False
    if original and win.show(original):
        try:
            count=tab_count(original)
        except Exception: return False
        # Never retry an uncertain button invocation. It could create two tabs.
        invoked=tab_button(original,cancel)
    if not invoked:
        for location in ('ProgramW6432','ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA'):
            if not os.environ.get(location): continue
            path=Path(os.environ[location])/relative
            if not path.is_file(): continue
            if cancel.is_set(): return False
            subprocess.Popen([str(path)]+(['-new-tab'] if name=='firefox' else [])+[page],shell=False)
            break
        else: return False
    deadline=time.monotonic()+3
    while time.monotonic()<deadline and not cancel.wait(.045):
        hwnd=find_window(exe)
        if not hwnd: continue
        try:
            if tab_count(hwnd)>(count if hwnd==original else 0):
                return win.foreground(hwnd) or win.show(hwnd)
        except Exception: pass
    return False

@contextmanager
def automation():
    import comtypes
    import comtypes.client as cc
    comtypes.CoInitialize()
    try:
        u=cc.GetModule('UIAutomationCore.dll')
        yield cc.CreateObject(u.CUIAutomation,interface=u.IUIAutomation),u
    finally:
        comtypes.CoUninitialize()

def calculate(route,cancel):
    _,left,op,right=route.split(':')
    a,b=Decimal(left),Decimal(right)
    if op=='/' and not b: return False
    expected={'+':a.__add__,'-':a.__sub__,'*':a.__mul__,'/':a.__truediv__}[op](b)
    if not win.open_calculator(cancel): return False
    hwnd=win.window()
    if not hwnd or not win.foreground(hwnd): return False
    def digits(s):
        return ['decimalSeparatorButton' if x=='.' else 'num'+x+'Button' for x in s]
    keys=['clearButton',*digits(left),OPS[op]+'Button',*digits(right),'equalButton']
    with automation() as (api,u):
        root=api.ElementFromHandle(hwnd)
        def find(key):
            return root.FindFirst(4,api.CreatePropertyCondition(30011,key))
        deadline=time.monotonic()+2
        while not cancel.is_set():
            display=find('CalculatorResults')
            if display and find('equalButton'): break
            if time.monotonic()>deadline or cancel.wait(.04): return False
        else: return False
        buttons={}
        for key in dict.fromkeys(keys):
            node=find(key)
            if not node or not node.CurrentIsEnabled: return False
            buttons[key]=node.GetCurrentPattern(10000).QueryInterface(u.IUIAutomationInvokePattern)
        for key in keys:
            if cancel.is_set() or not win.foreground(hwnd): return False
            buttons[key].Invoke()
        deadline=time.monotonic()+1.4
        while time.monotonic()<deadline and not cancel.wait(.025):
            if not win.foreground(hwnd): return False
            if matches(display.CurrentName,expected): return True
    return False

def matches(label,expected):
    value=re.sub(r'[^\d,.\-]','',label.replace('−','-'))
    for candidate in (value.replace(',',''),value.replace('.','').replace(',','.')):
        try:
            if abs(Decimal(candidate)-expected)<=max(abs(expected),Decimal(1))*Decimal('1e-14'):
                return True
        except InvalidOperation: pass
    return False
