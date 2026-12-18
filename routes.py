"""Resolve explicit website requests to fixed HTTPS destinations only."""
import re
import subprocess
import os
from pathlib import Path

SITES = {
    "youtube": "www.youtube.com", "google": "www.google.com",
    "gmail": "mail.google.com", "github": "github.com",
    "google drive": "drive.google.com", "google docs": "docs.google.com",
    "google maps": "maps.google.com", "whatsapp web": "web.whatsapp.com",
    "youtube music": "music.youtube.com", "youtube studio": "studio.youtube.com",
    "instagram": "www.instagram.com", "facebook": "www.facebook.com",
    "chatgpt web": "chatgpt.com", "gemini": "gemini.google.com",
    "linkedin": "www.linkedin.com", "reddit": "www.reddit.com",
}
ALIASES = {
    "you tube":"youtube", "यू ट्यूब":"youtube", "यूट्यूब":"youtube", "यूटुब":"youtube",
    "यू ट्यूब डॉट कॉम":"youtube", "यूट्यूब डॉट कॉम":"youtube",
    "गूगल":"google", "जीमेल":"gmail", "जी मेल":"gmail", "git hub":"github",
    "जीथब":"github", "गूगल ड्राइव":"google drive", "गूगल मैप्स":"google maps",
    "google mail":"gmail", "gmail.com":"gmail", "youtube.com":"youtube",
}
for key, host in SITES.items():
    ALIASES[host] = ALIASES[host.removeprefix("www.")] = key
BROWSERS = {"chrome":"chrome","google chrome":"chrome","क्रोम":"chrome",
            "गूगल क्रोम":"chrome","edge":"edge","microsoft edge":"edge",
            "एज":"edge","brave":"brave","ब्रेव":"brave"}
BROWSER = "(?:"+"|".join(sorted(BROWSERS,key=len,reverse=True))+")"

def site(name):
    name = re.sub(r"^(?:https?://)?(?:www\.)?", "", name.strip().rstrip("/"))
    name = re.sub(r" (?:dot|डॉट) (?:com|कॉम)$", ".com", name)
    name = re.sub(r" (?:website|वेबसाइट)$", "", name)
    key = ALIASES.get(name,name)
    return key if key in SITES else None

def web_target(name):
    name = re.sub(r" (?:in a |in |on a )?new tab$", "", name)
    browser = ""
    before = re.fullmatch(fr"({BROWSER}) (?:में|पर|pe|par|me|mein) (.+)",name)
    after = re.fullmatch(fr"(.+?) (?:on|in|using) ({BROWSER})(?: browser)?",name)
    if before:
        browser,name = BROWSERS[before[1]],before[2]
    elif after:
        browser,name = BROWSERS[after[2]],after[1]
    key = site(name)
    return f"web:{browser}:{key}" if key else None

def open_site(route):
    _,browser,key = route.split(":")
    url = "https://"+SITES[key]+"/"
    if not browser:
        os.startfile(url)
        return True
    relative = {"chrome":"Google/Chrome/Application/chrome.exe",
                "edge":"Microsoft/Edge/Application/msedge.exe",
                "brave":"BraveSoftware/Brave-Browser/Application/brave.exe"}[browser]
    for root in ("ProgramW6432","ProgramFiles","ProgramFiles(x86)","LOCALAPPDATA"):
        if os.environ.get(root):
            exe = Path(os.environ[root])/relative
            if exe.is_file():
                subprocess.Popen([str(exe),url],shell=False)
                return True
    return False

def plan(text, target):
    """Resolve the whole list before launching any part of it."""
    from native_actions import intent
    direct=intent(text)
    if direct: return [direct]
    if calculator_request(text): return ["calc"]
    text = " ".join(text.casefold().split()).strip(" .!।,")
    text = re.sub(r"^(?:go to|visit|navigate to|browse to|take me to) ", "open ", text)
    chrome = re.fullmatch(r"(?:please |can you )?open (?:google )?chrome and (?:go to|open|visit) (.+)",text)
    if chrome and site(chrome[1]):
        return [web_target(chrome[1]+" in chrome")]
    parts = re.split(r"\s*,\s*(?:(?:and|और|aur) )?|\s+(?:and then|and|और फिर|और|aur|then|फिर)\s+",text)
    if len(parts)==1:
        route = target(text)
        return [route] if route else []
    if len(parts)>6 or not all(parts): return []
    if not (target(parts[0]) or target(parts[-1])): return []
    routes = [target(p) or target("open "+p) for p in parts]
    return routes if all(routes) else []


# Match complete, affirmative commands. A mention of an app alone inside a
# sentence must never turn a refusal, a search or a question into a launch.
_CALC = re.compile(
    r'(?:(?:the|a|my|मेरा|मेरी) )?(?:(?:microsoft|windows|विंडोज) )?'
    r'(?:calc(?:ulator)?(?:\.exe)?|कैलकुलेटर|कैल्कुलेटर|केलकुलेटर|कैलक्यूलेटर|'
    r'कैल्क्युलेटर|कैलकुलेटर|कैलकुलेटर्|कैलकुलेटेर|कॅल्क्युलेटर)'
    r'(?: (?:app|application|ऐप|एप्लीकेशन))?'
)
_LEAD = re.compile(
    r'^(?:(?:can you|could you|would you|please|kindly|just|bro|भाई|प्लीज|प्लीज़|'
    r'जरा|ज़रा|अब|मेरे लिए|मुझे|मेरे को|एक बार|ek baar|mere liye) +)+'
)
_TAIL = re.compile(
    r'(?: +(?:please|for me|now|right now|on my laptop|on my pc|on windows|'
    r'bro|भाई|प्लीज|प्लीज़|अभी|ना|मेरे लिए))+$'
)
_OPEN = re.compile(
    r'(?:open(?: up)?|run|launch|start|bring up|show me|switch to|ओपन|खोलो|लॉन्च|'
    r'खोल दो|खोल दीजिए|खोल दीजिये|खोल दे|खोल देना|खोलना|खोल (?:कर|के) (?:दो|दिखाओ)|'
    r'(?:ओपन|open|चालू|ऑन|स्टार्ट|लॉन्च) (?:कर दो|कर दे|करदो|करदे|करना|करो|कर देना|कर दीजिए|कर दें|कीजिए)|'
    r'(?:open|on|start|launch) (?:kar do|kar de|kar dena|kardo|karo|karna)|'
    r'kholo|khol(?: ke)? (?:do|de|dena|dijiye)|kholna)'
)

def calculator_request(text):
    t = ' '.join(re.sub(r'[,،!?।…“”"]+', ' ', text.casefold()).split()).strip(' .')
    t = re.sub(r'^(?:hey )?(?:air dive|एयर डाइव) ', '', t)
    t = _TAIL.sub('', _LEAD.sub('', t))
    name = _CALC.search(t)
    if not name:
        return False
    before = t[:name.start()].strip()
    after = re.sub(r'^(?:ko|को) ', '', t[name.end():].strip())
    return (not before and not after) or bool(
        (not before and _OPEN.fullmatch(after)) or
        (not after and _OPEN.fullmatch(before))
    )
