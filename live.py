"""Windows confirmation UI for Freefall's existing safety gate."""
import ctypes, sys, asyncio
from freefall import cli, safety
from freefall.safety.gate import describe_command
u=ctypes.windll.user32
async def confirm(cmd,verdict):
    # Decline uncertain submissions. Never auto-approve a keyboard action.
    reason=verdict.reason.casefold()
    if (cmd.verb == 'press' and cmd.args.get('keys') == ['return']
            and 'focused element is unknown' in reason):
        print('AIR_DIVE_BLOCKED_RETURN', flush=True)
        return False
    if cmd.verb == 'type' and 'multiline text presses return' in reason:
        print('AIR_DIVE_BLOCKED_RETURN', flush=True)
        return False
    previous=u.GetForegroundWindow()
    question=f'{describe_command(cmd)}\n\n{verdict.reason}\n\nAllow this action?'
    response=await asyncio.to_thread(u.MessageBoxTimeoutW,None,question,'Air Dive',0x40134,0,55000)
    if response!=6: return False
    await asyncio.sleep(.2)
    return bool(previous and u.GetForegroundWindow()==previous)
safety.terminal_confirm=confirm
if __name__=='__main__':
    # Report only the category, never provider bodies or API keys.
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import screen
    from freefall.providers import gemini
    stream=gemini.sse_json
    exhausted=None
    async def monitor(*args,**kwargs):
        global exhausted
        if exhausted is not None:
            raise exhausted
        try:
            async for event in stream(*args,**kwargs):
                if isinstance(event,dict) and 'error' in event:
                    err=event['error']
                    print('AIR_DIVE_PROVIDER='+screen.classify(err.get('code'),err),flush=True)
                yield event
        except gemini.ProviderError as exc:
            if getattr(exc,'status',None)!=400 or 'thinking' not in str(exc).lower():
                kind=screen.classify(exc.status,exc)
                print('AIR_DIVE_PROVIDER='+kind,flush=True)
                if kind in ('billing','daily'):
                    exhausted=exc
            raise
    gemini.sse_json=monitor
    sys.exit(cli.main())
