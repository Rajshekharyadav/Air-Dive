"""Streaming local wake detection. Only activated commands can use Gemini."""
import ctypes as c, json, os, re
from pathlib import Path
here=Path(__file__).resolve().parent
dll_dir=os.add_dll_directory(str(here/'vosk'))
lib=c.CDLL(str(here/'vosk/libvosk.dll'))
P,S,I,F=c.c_void_p,c.c_char_p,c.c_int,c.c_float
def bind(name,ret,*args):
    fn=getattr(lib,'vosk_'+name)
    fn.restype=ret
    fn.argtypes=args
    return fn
bind('set_log_level',None,I)(-1)
model=bind('model_new',P,S)(str(here/'vosk-model-small-en-us-0.15').encode())
if not model: raise RuntimeError('Wake model unavailable')
create=bind('recognizer_new',P,P,F)
grammar=bind('recognizer_new_grm',P,P,F,S)
accept=bind('recognizer_accept_waveform',I,P,S,I)
partial=bind('recognizer_partial_result',S,P)
final=bind('recognizer_final_result',S,P)
reset=bind('recognizer_reset',None,P)
free=bind('recognizer_free',None,P)
class Recognizer:
    def __init__(self,words=None):
        self.p=grammar(model,16000,json.dumps(words).encode()) if words else create(model,16000)
        if not self.p: raise RuntimeError('Speech recognizer unavailable')
    def feed(self,b):
        accept(self.p,b,len(b))
    def read(self,end=False):
        if end: return json.loads(final(self.p)).get('text','')
        return json.loads(partial(self.p)).get('partial','')
    def clear(self): reset(self.p)
    def close(self):
        if self.p: free(self.p);self.p=None
words=['air dive','hey air dive','open','launch','start','chrome','calculator','please','the','up','windows','notepad','google','edge','brave','word','excel','youtube','gmail','and','stop','cancel','[unk]']
from native_actions import VOCAB, intent as quick_intent
words=list(dict.fromkeys(words+VOCAB+['firefox','telegram','paint','visual studio code','settings','file explorer','spotify','what','app','zoom','open a new tab','open new tab','new tab in chrome']))
class Listener:
    """Process 20 ms PCM frames, discard ambient speech locally."""
    def __init__(self,emit,installed=None):
        self.installed=installed
        self.emit=emit
        self.keys=Recognizer(words)
        self.general=Recognizer()
        self.armed=0
        self.reset()
    def reset(self):
        self.keys.clear()
        self.general.clear()
        self.audio=[]
        self.started=False
        self.announced=False
        self.tail=0
        self.verified_tail=0
    def arm(self):
        self.reset()
        self.armed=350
        self.emit('listening',None)
    def feed(self,b,voiced,done,busy=False):
        if not self.started and self.armed:
            self.armed-=1
            if not self.armed: self.emit('idle',None)
        self.audio.append(b)
        if not self.started:
            if not voiced:
                self.audio=self.audio[-12:]
                return
            self.started=True
        if len(self.audio)-self.tail>=5 or done:
            block=b''.join(self.audio[self.tail:])
            self.tail=len(self.audio)
            self.keys.feed(block)
            if not self.announced and prefix.match(self.keys.read()):
                self.announced=True
                if not busy: self.emit('listening',None)
            # Feed the second decoder during the utterance, including silence.
            # No audio goes to the network in this step.
            if self.armed or self.announced:
                self.general.feed(b''.join(self.audio[self.verified_tail:]))
                self.verified_tail=len(self.audio)
        if len(self.audio)>1200:
            self.armed=0
            self.reset()
            self.emit('idle',None)
            return
        if not done: return
        match=self.keys.read(True)
        heard=prefix.match(match)
        allowed=self.armed or heard
        self.armed=0
        audio=b''.join(self.audio)
        actual=''
        if allowed:
            if self.verified_tail < len(self.audio):
                self.general.feed(b''.join(self.audio[self.verified_tail:]))
            actual=self.general.read(True)
        self.reset()
        if not allowed:
            self.emit('idle',None)
            return
        intent=prefix.sub('',match).strip()
        if intent in ('stop','cancel'):
            self.emit('stop',None)
            return
        if not intent and heard:
            self.arm()
            return
        local=''
        intent=normalize_launch(intent.replace('what app','whatsapp'))
        if actual:
            actual=prefix.sub('',actual).strip()
            if heard: actual=re.sub(r'^(?:hey )?(?:here|or) dive ', '', actual)
            actual=normalize_launch(actual.replace('you tube','youtube').replace('what app','whatsapp'))
            if actual==intent or (intent=='open chrome' and actual=='open crow'):
                if local_pattern.fullmatch(intent) or quick_intent(intent): local=intent
            if not local and quick_intent(intent) and quick_intent(actual)==quick_intent(intent):
                local=intent
            if not local and self.installed and self.installed(actual):
                if intent.startswith(('open ','launch ','start ','please open ')) and not re.search(r'\b(not|never|stop|cancel)\b',intent):
                    local=actual
            if re.match(r"^(?:please )?(?:do not|don't|never) (?:open|launch|calculate|start) ",actual):
                self.emit('idle',None)
                return
        self.emit('command',(audio,local,bool(heard)))
    def close(self):
        self.keys.close()
        self.general.close()
prefix=re.compile(r'^(?:hey )?air dive(?: |$)')

app_word=r'(?:calculator|notepad|chrome|google chrome|edge|brave|word|excel|youtube|gmail|firefox|telegram|paint|visual studio code|settings|file explorer|spotify|whatsapp|zoom)'
verb=r'(?:open|launch|start) '
local_pattern=re.compile(verb+app_word+r'(?: and (?:'+verb+r')?'+app_word+r'){0,5}')

def normalize_launch(text):
    # Stay anchored so negations and unrelated speech cannot become launches.
    if re.fullmatch(r'(?:please )?(?:(?:open|launch|start) (?:up )?(?:the )?(?:windows )?)?calculator(?: please)?',text):
        return 'open calculator'
    return text
