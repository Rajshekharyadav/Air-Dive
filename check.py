from pathlib import Path
import subprocess,sys,tkinter
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'voice_lib'))
import webrtcvad, wake, comtypes.client
comtypes.client.GetModule('UIAutomationCore.dll')
assert not webrtcvad.Vad(2).is_speech(bytes(640),16000)
r=wake.Recognizer(wake.words)
r.close()
assert wake.prefix.match('hey air dive open calculator')
assert not wake.prefix.match('open calculator')
for name in ('Air Dive.pyw','live.py','routes.py','calculator.py','native_actions.py','screen.py','voice_lib/wake.py'):
    compile((base/name).read_bytes(),name,'exec')
for name in ('Air Dive.png','skin/glass.png','skin/go.png','skin/on.png','skin/off.png','skin/hover.png','skin/wait.png'):
    assert (base/name).is_file(),name
subprocess.run([str(base/'portable/PFiles64/Freefall/brain/python/python.exe'),'-I','-B',str(base/'live.py'),'--version'],check=True)
print('Air Dive local checks passed.')
