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
words=['air dive','hey air dive','open','launch','start','chrome','calculator','notepad','google','edge','brave','word','excel','youtube','gmail','and','stop','cancel','[unk]']
class Listener:
    """Process 20 ms PCM frames, discard ambient speech locally."""
    def __init__(self,emit):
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
            if not self.announced and not busy:
                if prefix.match(self.keys.read()):
                    self.announced=True
                    self.emit('listening',None)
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
        if local_pattern.fullmatch(intent):
            self.general.feed(audio)
            actual=prefix.sub('',self.general.read(True)).strip()
            if heard: actual=re.sub(r'^(?:hey )?(?:here|or) dive ', '', actual)
            actual=actual.replace('you tube','youtube')
            if actual==intent or (intent=='open chrome' and actual=='open crow'):
                local=intent
        self.emit('command',(audio,local,bool(heard)))
    def close(self):
        self.keys.close()
        self.general.close()
prefix=re.compile(r'^(?:hey )?air dive(?: |$)')

app_word=r'(?:calculator|notepad|chrome|google chrome|edge|brave|word|excel|youtube|gmail)'
verb=r'(?:open|launch|start) '
local_pattern=re.compile(verb+app_word+r'(?: and (?:'+verb+r')?'+app_word+r'){0,5}')
