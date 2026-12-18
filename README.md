<div align="center">
  <img src="Air%20Dive.png" width="108" alt="Air Dive logo">
  <h1>Air Dive</h1>
  <p>A silent voice assistant for Windows. Say <strong>“Air Dive, open Calculator”</strong> to try it.</p>
  <p>Created by <strong>Raj Shekhar Yadav · राज शेखर यादव</strong></p>
</div>

[Install](#install-on-windows) · [First run](#first-run) · [Commands](#commands) · [Controls](#controls) · [Privacy](#privacy-and-permissions) · [Troubleshooting](#troubleshooting) · [Master prompt](#master-prompt)

Air Dive puts a small floating logo at the top of your display. It listens for a local wake phrase, detects the end of your sentence and acts without a spoken reply. Start with offline app launching. Connect Gemini if you want Hindi, Hinglish or tasks that depend on what is on the screen.

**Windows preview.** Live mode can move the pointer, press keys and type in the foreground application. Start with an empty, non-sensitive workspace. Keep the keyboard within reach.

## Install on Windows

### 1. Check the requirements

- A Windows 10 or 11 x64 PC, a working microphone and a writable local folder. This release targets 64-bit CPython 3.13.
- Internet for the initial downloads. Gemini mode also requires internet and your own Gemini API key. Offline launching needs neither after installation.
- Install [Python for Windows](https://www.python.org/downloads/windows/) using a **Python 3.13 64-bit** installer. Include pip, Tcl/Tk and the Windows Python launcher. Open a new PowerShell window.
- [Git for Windows](https://git-scm.com/download/win) is optional if you use the ZIP method.

Run these checks in PowerShell. The last line should print 64 and a Tk version.

~~~powershell
py -3.13 --version
py -3.13 -m pip --version
Get-Command pyw
py -3.13 -c "import struct, tkinter; print(8*struct.calcsize('P'), tkinter.TkVersion)"
~~~

### 2. Download the project

**Git method** — choose a short local path to avoid Windows path-length problems.

~~~powershell
Set-Location $env:USERPROFILE
git clone https://github.com/Rajshekharyadav/Air-Dive.git
Set-Location Air-Dive
~~~

**ZIP method** — [download the main branch](https://github.com/Rajshekharyadav/Air-Dive/archive/refs/heads/main.zip), extract it and open PowerShell in the folder containing install.py. Running from inside the ZIP will fail.

### 3. Install and verify

Review install.py, then run these commands from the project directory.

~~~powershell
py -3.13 install.py
py -3.13 check.py
~~~

The installer creates a private dependency folder under voice_lib. It downloads the Vosk English model and Freefall 0.3.0 Windows MSI, verifies their pinned SHA-256 hashes, and uses Windows Installer administrative extraction to place the portable engine in portable. It uses the bundled Python backend. There is no separate server to start, no Windows service and no required system PATH change. Download time varies. If installation is blocked by a device policy, check with the administrator.

A successful check prints **Air Dive local checks passed.** It verifies the local speech libraries, model, wake phrase, assets, Python syntax and Freefall version. It does not access your microphone or test Gemini.

### 4. Start Air Dive

Double-click **Air Dive.cmd** or run the following in PowerShell.

~~~powershell
& ".\Air Dive.cmd"
~~~

For a desktop shortcut, right-click the launcher and choose **Send to → Desktop (create shortcut)**. Keep the original launcher beside the Python and image files.

## First run

1. Under Windows **Settings → Privacy & security → Microphone**, enable microphone access for desktop apps. On Windows 10 look under **Privacy**. Select the intended input under **System → Sound**.
2. Leave **Hands-free** on for the wake phrase. Turn it off for click-to-talk.
3. Choose **Use offline** for a first test. Wait for the green dot in hands-free mode.
4. Say **“Air Dive, open Calculator.”** Stop talking and wait for Calculator to appear. No second click or audio reply is required.
5. To switch modes, Shift-click the idle logo. This clears the session key. To enable live mode, create a key in [Google AI Studio](https://aistudio.google.com/apikey), paste it into the masked Gemini field, and click the **blue arrow** or press Enter. Use a project with appropriate quota and billing limits. Model access, quotas and costs depend on your account.
6. Wait for setup to disappear. Try **“Air Dive, Chrome खोलो”**. For a separate wake phrase, say **“Air Dive”**, wait for Listening, then start speaking within about seven seconds.

**हिंदी में** — पहली बार **Use offline** चुनें और “Air Dive, open Calculator” बोलें। हिंदी या हिंग्लिश के लिए लोगो पर Shift के साथ क्लिक करें, अपनी Gemini key डालें और नीला तीर दबाएँ। फिर “Air Dive, क्रोम खोलो” बोलें। माइक रोकने या दोबारा चालू करने के लिए Hands-free मोड में Ctrl + Alt + Space दबाएँ।

## Commands

| Mode | Example | Expected behavior |
| --- | --- | --- |
| Offline | Air Dive, open Calculator | Launch Calculator locally |
| Offline | Hey Air Dive, open Chrome | Open installed Chrome |
| Offline | Air Dive, launch Notepad | Open a blank editor |
| Gemini | Air Dive, Brave खोलो | Resolve a matching installed app |
| Gemini | Air Dive, open Calculator and Notepad | Launch both recognized apps |
| Gemini | Air Dive, नीचे स्क्रॉल करो | Plan a screen action in the active window |
| Hands-free | Air Dive stop | Request cancellation of current work |

Offline recognition covers open, launch or start with Calculator, Notepad, Chrome, Google Chrome, Edge, Brave, Word, Excel, YouTube and Gmail. The last two open websites in your default browser and need internet to load. Applications must be installed. Two local recognition passes must agree on a supported request. Other requests may be ignored offline. Pronunciation, noise and background speech matter.

Gemini mode can match additional installed Start menu names and aliases. It also understands Hindi and Hinglish website aliases and browser choices. Screen tasks use Freefall with Gemini and can require confirmation. Results depend on the visible UI, permissions, network and model. This is an action assistant with no spoken answers.

### Local Windows actions

| Try saying | What Air Dive checks |
| --- | --- |
| Air Dive, open a new tab | Select the active supported browser or default browser, then check the tab count |
| Air Dive, open a new tab in Chrome | Request the named browser |
| Air Dive, calculate two plus two on calculator | Invoke the actual Windows Calculator buttons and verify the display |
| Air Dive, calculate six times seven | Verify 42 in Calculator |
| Air Dive, open Notepad | Open or focus the app |
| Air Dive, open new tab and calculate two plus two | Run the local actions in order |

These actions use UI Automation via comtypes 1.4.13. Run install.py again after updating an older copy. Arithmetic supports a single addition, subtraction, multiplication or division of two nonnegative numbers in Standard mode. It clears the current calculation before entering a new one. No arbitrary expressions are evaluated. A failed check does not automatically repeat the calculation. Tab handling targets Edge, Chrome, Brave and Firefox, and depends on the browser accessibility tree. Edge was tested locally. Other versions may expose different controls.

The recognizer can use exact recognized Start menu names in addition to its short built-in list. A matching installed app, clear speech, and an accessible, unlocked desktop are required. App names may not be in the local English model. Use Gemini for Hindi, Hinglish and less common requests.

### Calculator

Say **Air Dive, open Calculator**, **Air Dive, please open the calculator**, or click the logo and say **Open Calculator**. In hands-free mode the wake phrase is required unless the listener is already armed. In Gemini mode you can also try **Air Dive, कैलकुलेटर खोल दो**. Air Dive checks for an existing Calculator window and restores it if minimized. If needed it tries the Windows executable and the registered Calculator URI. A hidden, minimized or background window does not count as success. Click-to-talk attempts short supported commands locally before sending audio to Gemini.

## Multitasking and websites

- Try **Air Dive, open YouTube and Calculator**. Air Dive resolves the entire list first, then launches each destination in order. Up to six recognized destinations fit in a single request.
- In Gemini mode try **Air Dive, open YouTube in Chrome**, **Air Dive, क्रोम में यूट्यूब खोलो**, or **Air Dive, open Gmail, Google Drive and Notepad**.
- Recognized sites open from a fixed list of HTTPS addresses in routes.py. The default browser handles ordinary links. Chrome, Edge and Brave can be requested explicitly if installed at standard locations. No text is pasted into other windows and no Enter key is needed for these launches.
- During hands-free processing, say **Air Dive** again before each follow-up. Up to three requests can wait in memory behind the active task. Further requests are dropped. Desktop tasks run one at a time because they share the pointer and keyboard. Keep the intended window in focus.
- **Air Dive stop**, clicking the logo during work, or pausing clears queued work. A failed live task also clears the queue. A completed launch cannot be undone. Use pause before changing context.
- Unknown sites, arbitrary paths, searches and requests to interact with a page may still use the screen planner and require confirmation. Check the target before approving any input.
- After installation run **py -3.13 test_routes.py** for local route and queue tests. The tests mock launches and do not send data to Gemini.

### Read the screen silently

Connect Gemini and say **Air Dive, read my screen** or **Air Dive, स्क्रीन पर क्या दिख रहा है?**. Put the mouse pointer on the intended monitor before speaking. Air Dive takes a single image of that monitor, sends it to Gemini and displays a short text card. This route cannot click or type. Close the card with ×. A screen question uses a separate request from voice transcription, and both count toward usage. Cover private content first.

For live tasks, the capture engine refreshes images during the task. Both modes use a maximum long edge of 1920 pixels and JPEG quality 90. The display is selected at capture start. A locked, blank or protected surface may be unreadable. Air Dive does not stream the screen while waiting for the wake phrase.

Gemini errors trigger a silent local message. Daily quota, short-term throttling, billing, access and connection issues have different messages. A generic quota error cannot establish a zero balance. Air Dive does not poll balances or message external accounts. The message appears on a failed request. Supported local app launches remain available.

## Controls

| Control | Effect |
| --- | --- |
| Green / purple / orange / red dot | Listening for wake phrase / starting or busy / paused / error |
| Click idle logo | Arm the next utterance or start click-to-talk |
| Click while processing | Request cancellation |
| Ctrl + Alt + Space | Pause or resume hands-free listening and cancel pending work when pausing |
| Esc twice within one second | Interrupt a running Freefall live task |
| Shift-click idle logo | Disconnect and return to setup |
| Right-click logo | Quit |
| Alt + H / Ctrl + Enter in key field | Toggle Hands-free / start offline |

Stop commands cannot undo completed actions. Air Dive declines a standalone Enter when Freefall reports unknown focus, and declines confirmation requests for multiline typing that would press Return. A red dot indicates the task stopped. Focus the target and try a more specific request. Other sensitive actions can still ask for confirmation.

## Privacy and permissions

- Hands-free keeps the microphone active after you start. WebRTC VAD detects speech boundaries. Vosk listens locally for “Air Dive”. A wake phrase is not speaker identification. Another voice or a recording can activate it.
- Offline mode handles supported launches locally. With Gemini enabled, activated recordings that need transcription go to Google. If local recognition misfires, unintended audio can be sent. Pause the microphone for private conversations.
- Screen-dependent requests can send screenshots of the active display and task text to Gemini. Hide private windows before enabling live control. The local app launch shortcut skips the screen planner.
- The app keeps your key in memory for the session and passes it to the Freefall subprocess through its environment. Enter it only in setup. Never paste keys into issues, prompts or commits.
- Freefall uses a temporary runs folder for each task and can maintain its own task database under its configured data directory. Installation diagnostics may remain in install.log. Inspect local logs before sharing them.
- Air Dive starts live control after you select the blue arrow. It keeps the Freefall input monitor and safety checks. It can perform ordinary actions without asking again. Stay present and review consequential steps.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Launcher closes immediately | Run the diagnostic command below to see the exception. Confirm both py and pyw resolve to Python 3.13. |
| Missing module or DLL | Run install.py then check.py from the project folder. Verify x64 Python and that the project path is writable. |
| Download or hash failure | Check connectivity and retry using a fresh folder. Do not skip hash verification. |
| Windows Installer error | Inspect install.log and use a short local folder. Do not disable application control. |
| No Listening indicator | Check microphone permission, sound input level, pause state and Hands-free. Try the wake phrase separately or click the logo. |
| English works but Hindi does not | Use Gemini mode. The wake phrase is English and the offline vocabulary is limited. |
| One app fails to launch | Try its exact Start menu name. Check that it opens manually. Duplicate names and some shortcuts are excluded. |
| API error or red dot | Check connectivity, key permissions, model availability and quota. Shift-click and reconnect. |
| Actions are slow | Try supported local commands, reduce background noise and check network latency. Silence detection and cloud requests both take time. |

~~~powershell
py -3.13 "Air Dive.pyw"
~~~

Close the existing instance before using the diagnostic command. Avoid posting terminal output containing private information.

## Updates and removal

For a Git installation, quit Air Dive, open PowerShell in its directory and run the following. For ZIP installs, extract a fresh copy and repeat installation.

~~~powershell
git pull --ff-only
py -3.13 install.py
py -3.13 check.py
~~~

To remove the app, quit it, remove any shortcuts you created, and delete only its project folder after saving wanted files. Review any Freefall data separately if you also use it elsewhere. Revoke an unused key in Google AI Studio. Shared Python and other applications remain installed.

## Developer map

| Path | Responsibility |
| --- | --- |
| Air Dive.cmd | Windows launcher and existing-window check |
| Air Dive.pyw | Tk UI, Windows audio capture, local routing, Gemini transcription and live task dispatch |
| voice_lib/wake.py | Streaming Vosk recognition, wake window and stop phrase |
| routes.py | Fixed HTTPS destinations, browser selection and launch lists |
| native_actions.py / calculator.py | Browser, window focus, arithmetic and result verification |
| live.py | Windows confirmation dialog for Freefall |
| install.py / check.py | Dependency setup and offline checks |
| skin/ and Air Dive.png | Panel graphics and logo |

The voice pipeline uses mono 16 kHz PCM in 20 ms frames. After speech, the endpoint detector waits for 14 unvoiced frames. This is a threshold, not a latency guarantee. The offline recognizer uses Vosk 0.3.45 and the small US English 0.15 model. WebRTC VAD wheels are pinned to 2.0.14.post1. The installer calls the native Vosk library directly. The supported Gemini model candidates are in validate().

## Master prompt

[Open the full master prompt](MASTER_PROMPT.md). Copy it into a coding assistant with this repository attached to maintain or extend Air Dive. It is a contributor tool and does not automatically change the running assistant.

## Creator and credits

**Raj Shekhar Yadav (राज शेखर यादव)** created Air Dive, a Windows voice assistant designed for hands-free actions, silent feedback and Hindi-English workflows. [GitHub profile](https://github.com/Rajshekharyadav)

Air Dive builds on [Freefall](https://github.com/walidboulanouar/freefall) by the Freefall contributors for desktop control, [Vosk](https://github.com/alphacep/vosk-api) and its [speech models](https://alphacephei.com/vosk/models) for local recognition, [WebRTC VAD wheels](https://pypi.org/project/webrtcvad-wheels/) for speech detection, and the [Gemini API](https://ai.google.dev/gemini-api) for optional cloud processing. These projects and services retain their respective licenses and terms. The installer downloads their dependencies separately.
