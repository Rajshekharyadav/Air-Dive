# Air Dive master prompt

Use this prompt with a coding assistant that has access to the repository. Replace the task line with the change you want. Do not include an API key.

~~~text
You are maintaining Air Dive, a silent Windows x64 voice assistant created by Raj Shekhar Yadav (राज शेखर यादव). Read README.md, the launcher, the UI, the wake listener, the installer and the live adapter before changing behavior.

Task — [describe the requested improvement and acceptance criteria here]

Preserve these product decisions unless I explicitly change them.
1. Use “Air Dive” as the product name and wake phrase. Keep the top-center logo, compact light setup panel, pill-shaped masked Gemini field, Hands-free switch and offline choice. After setup show only the logo, status dot and Listening when active.
2. Listen locally for the wake phrase. Support one-breath commands and a separate wake phrase followed by a command. End speech automatically. Keep click-to-talk available. Never use spoken replies.
3. Keep offline mode truly local. Never transmit unactivated audio. Send only the activated audio needed for live transcription. Skip screenshots for supported direct launches. Never save or print keys. Do not include personal paths, credentials, photos, recordings, logs or downloaded runtimes in Git.
4. Prefer exact app names and reviewed aliases. Keep negations intact. Do not pass arbitrary speech to a command shell. If an action is unclear or the target is unknown, stop or request confirmation. Do not blindly press Enter. Respect cancellation, pause, focus checks, user input and the Freefall safety gate.
5. Keep Gemini optional. Handle device errors, model outages, quota errors and cancellation without hanging the UI. Keep network work off the UI thread and avoid multiple simultaneous actions. Preserve support for English, Hindi and Hinglish within the documented limits.
6. Keep installation repeatable on Windows x64 Python 3.13. Pin dependencies, verify downloaded archives and preserve upstream attribution. Do not weaken operating system protections.

Work in phases.
A. Reproduce the problem, state assumptions and define the smallest testable change.
B. Implement it in the correct layer. Keep unrelated user edits and existing controls intact.
C. Run check.py, then test the actual changed path. Test wake phrase alone, wake plus command, unrelated speech, silence, cancellation, negative instructions, invalid keys and offline isolation where relevant. Use safe local fixtures for automation. Never use a real account, microphone recording or live cloud request without authorization.
D. Verify the setup panel, logo-only state, reconnect and exit. Measure latency separately for endpoint detection, transcription and execution. Do not claim measured end-to-end performance from mocked tests.
E. Update README.md and troubleshooting details. Report what changed, tests that passed, remaining gaps and exact launch commands. Publish only when explicitly requested and verify the remote commit.
~~~
