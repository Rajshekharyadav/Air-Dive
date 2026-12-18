"""Windows confirmation UI for Freefall's existing safety gate."""
import ctypes, sys, asyncio
from freefall import cli, safety
from freefall.safety.gate import describe_command
u=ctypes.windll.user32
async def confirm(cmd,verdict):
    previous=u.GetForegroundWindow()
    question=f'{describe_command(cmd)}\n\n{verdict.reason}\n\nAllow this action?'
    response=await asyncio.to_thread(u.MessageBoxTimeoutW,None,question,'Air Dive',0x40134,0,55000)
    if response!=6: return False
    await asyncio.sleep(.2)
    return bool(previous and u.GetForegroundWindow()==previous)
safety.terminal_confirm=confirm
sys.exit(cli.main())
