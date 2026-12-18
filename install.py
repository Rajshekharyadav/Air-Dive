"""Air Dive installer for Windows x64. No machine-wide changes."""
from pathlib import Path
import hashlib, os, platform, subprocess, sys, tempfile, urllib.request, zipfile
ROOT = Path(__file__).resolve().parent
VOICE = ROOT/'voice_lib'
ENGINE = ROOT/'portable/PFiles64/Freefall/brain/python/python.exe'
MODEL = 'vosk-model-small-en-us-0.15'

def fetch(url, dest, expected):
    print('Downloading',dest.name,flush=True)
    urllib.request.urlretrieve(url,dest)
    if hashlib.sha256(dest.read_bytes()).hexdigest()!=expected:
        raise RuntimeError('SHA-256 mismatch for '+dest.name)

def main():
    if sys.platform!='win32' or sys.version_info[:2]!=(3,13) or platform.machine().lower()!='amd64' or sys.maxsize<2**32:
        raise SystemExit('Use Windows x64 and 64-bit Python 3.13.')
    import tkinter
    os.chdir(ROOT)
    with tempfile.TemporaryDirectory() as directory:
        tmp=Path(directory)
        if not (VOICE/'comtypes/__init__.py').is_file() or not (VOICE/'vosk/libvosk.dll').exists() or not list(VOICE.glob('_webrtcvad*.pyd')):
            subprocess.run([sys.executable,'-m','pip','install','--no-deps','--only-binary=:all:',
                            '--target',str(VOICE),'--upgrade','webrtcvad-wheels==2.0.14.post1','vosk==0.3.45','comtypes==1.4.13'],check=True)
        if not (VOICE/MODEL/'am/final.mdl').exists():
            archive=tmp/'voice.zip'
            fetch('https://alphacephei.com/vosk/models/'+MODEL+'.zip',archive,
                  '30f26242c4eb449f948e42cb302dd7a686cb29a3423a8367f99ff41780942498')
            with zipfile.ZipFile(archive) as z: z.extractall(VOICE)
        if not ENGINE.is_file():
            msi=tmp/'Freefall.msi'
            fetch('https://github.com/walidboulanouar/freefall/releases/download/v0.3.0/Freefall-windows-x64.msi',msi,
                  '3d8e58fe9de50db96f83176f8855cac56ed002b3a0c885660820832f03c96da9')
            subprocess.run(['msiexec.exe','/a',str(msi),'/qn','TARGETDIR='+str(ROOT/'portable'),'/L*v',str(ROOT/'install.log')],check=True)
    subprocess.run([sys.executable,'check.py'],check=True)
    print('Ready. Open Air Dive.cmd.')

if __name__=='__main__': main()
