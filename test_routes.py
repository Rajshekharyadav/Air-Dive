"""Run with Python 3.13 on Windows after install.py. No network or input injection."""
import runpy
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from routes import plan, web_target

class Routing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        loaded=runpy.run_path(str(Path(__file__).with_name('Air Dive.pyw')))
        cls.app=loaded['process'].__globals__

    @classmethod
    def tearDownClass(cls):
        cls.app['root'].destroy()

    def test_youtube(self):
        for request in ('open youtube.com','Open YouTube.', 'go to https://www.youtube.com/',
                        'YouTube kholo','यूट्यूब खोलो','Open YouTube dot com',
                        'Open YouTube in a new tab','यूट्यूब ओपन कर दो'):
            with self.subTest(request=request):
                self.assertEqual(plan(request,self.app['target']),['web::youtube'])

    def test_browser(self):
        for request in ('open youtube.com in Chrome','Chrome mein YouTube kholo',
                        'Open Chrome and go to YouTube','क्रोम में यूट्यूब खोलो'):
            self.assertEqual(plan(request,self.app['target']),['web:chrome:youtube'])

    def test_mixed(self):
        for request in ('Open YouTube, Gmail, Calculator and Notepad',
                        'YouTube और Gmail और Calculator और Notepad खोलो'):
            self.assertEqual(plan(request,self.app['target']),
                             ['web::youtube','web::gmail','calc','notepad'])

    def test_reject(self):
        for phrase in ('do not open youtube','How do I open YouTube?',
                       'open youtube and delete files','open youtube.com.evil.invalid',
                       'open youtube.com; start calc','open youtube.com@other.com'):
            self.assertFalse(plan(phrase,self.app['target']))
        self.assertIsNone(web_target('file:///C:/'))
        self.assertIsNone(web_target('javascript:alert(1)'))

    def test_no_enter(self):
        a=self.app
        a['cancelled'].clear()
        with patch.dict(a,token='test',drive=Mock(),transcribe=Mock(return_value='Air Dive, open youtube.com')):
            with patch('os.startfile') as start:
                a['process'](b'x','',True)
                start.assert_called_once_with('https://www.youtube.com/')
                a['drive'].assert_not_called()
        a['events'].get_nowait()

    def test_queue(self):
        a=self.app
        a['cancelled'].clear()
        with patch.dict(a,busy=True,running=True):
            with patch('threading.Thread') as thread:
                for n in range(4): a['begin']((bytes([n]),'',True))
                self.assertEqual(len(a['pending']),3)
                a['events'].put(('ready',None))
                a['poll']()
                self.assertEqual(thread.call_args.kwargs['args'][0],bytes([0]))
                self.assertEqual(len(a['pending']),2)
                a['stop_tasks']()
                self.assertFalse(a['pending'])
                self.assertTrue(a['cancelled'].is_set())

    def test_calculator_requests(self):
        for request in ['Open Calculator','Open calculator please.','Air Dive, open calculator','Can you open the calculator for me?', 'Open the calculator, please.','open calculator, please','Open calculator for me please','Open a calculator','Open up the calculator app','please open calculator now','launch Windows Calculator','Open calculator.exe','Calculator open kar do','मेरे लिए कैलकुलेटर ओपन कर दो','कैलकुलेटर खोल दो','कैलकुलेटर चालू करो','कैलकुलेटर को खोल दीजिए।','कैलकुलेटर ओपन कर दो प्लीज','कैलकुलेटर खोल कर दो','कैलकुलेटर ओपन करो।','कैलकुलेटर ओपन कर दो भाई','कैलकुलेटर खोलो भाई','कैलकुलेटर खोल के दो','Calculator khol ke do','calculator ko open kar dena','Calculator open kar do please','Calculator on karo','मुझे कैलकुलेटर खोल कर दिखाओ','Can you please open my calculator?','Open the Windows calculator for me.'] + list(('Calculator', 'open the calculator', 'please open up Calculator',
                        'open Windows Calculator', 'Open Calculator on my laptop',
                        'कैलकुलेटर खोल दो', 'Calculator khol do', 'कैल्कुलेटर ओपन करदो')):
            with self.subTest(request=request):
                self.assertEqual(plan(request,self.app['target']),['calc'])
        for request in ("don't open calculator", 'calculator मत खोलो','open calculator and delete files'):
            self.assertFalse(plan(request,self.app['target']))

    def test_no_false_success(self):
        import calculator
        with patch.object(calculator,'user') as user, patch.object(calculator,'cloaked',return_value=False), patch('native_actions.automation',side_effect=OSError()):
            user.GetForegroundWindow.return_value=999
            user.IsChild.return_value=False
            user.IsIconic.return_value=False
            user.IsWindowVisible.return_value=True
            self.assertFalse(calculator.show(123))
            user.GetForegroundWindow.return_value=123
            self.assertTrue(calculator.show(123))
            user.IsIconic.return_value=True
            self.assertFalse(calculator.foreground(123))

    def test_launch_fallback(self):
        import calculator
        import threading
        stop=threading.Event()
        with patch.object(calculator,'window',side_effect=[None,123,123]), patch.object(calculator,'foreground',return_value=True), patch.object(calculator,'show',return_value=True), patch('os.startfile',side_effect=[OSError(),None]) as run:
            self.assertTrue(calculator.open_calculator(stop))
            self.assertEqual(run.call_args.args,('calculator:',))
        stop.set()
        with patch('os.startfile') as run:
            self.assertFalse(calculator.open_calculator(stop))
            run.assert_not_called()

    def test_restore_window(self):
        import calculator, threading
        with patch.object(calculator,'window',return_value=123), patch.object(calculator,'show',return_value=True) as show, patch('os.startfile') as run:
            self.assertTrue(calculator.open_calculator(threading.Event()))
            show.assert_called_once_with(123)
            run.assert_not_called()

    def test_live_confirmation_rules(self):
        import subprocess
        engine=self.app['engine']
        code="""import asyncio, runpy, sys
from unittest.mock import Mock
from types import SimpleNamespace
from freefall.commands import parse_line
scope=runpy.run_path('live.py')
confirm=scope['confirm']
ui=Mock()
ui.MessageBoxTimeoutW.return_value=7
confirm.__globals__['u']=ui
for command,reason in [('press return','the focused element is unknown'),('type "hello"','multiline text presses Return')]:
    assert not asyncio.run(confirm(parse_line(command),SimpleNamespace(reason=reason)))
ui.MessageBoxTimeoutW.assert_not_called()
assert not asyncio.run(confirm(parse_line('press return'),SimpleNamespace(reason='verify purchase')))
ui.MessageBoxTimeoutW.assert_called_once()
"""
        subprocess.run([str(engine),'-I','-B','-c',code],cwd=self.app['base'],check=True,capture_output=True)

    def test_alerts(self):
        import screen
        cases=[(429,"GenerateRequestsPerDayPerProjectPerModel","daily"),
               (429,"requests per minute","rate"),(429,"RESOURCE_EXHAUSTED","quota"),
               (402,"insufficient credits","billing"),(403,"access denied","key"),
               (503,"unavailable","network")]
        for code,body,expected in cases:
            self.assertEqual(screen.classify(code,body),expected)

    def test_screen_read_only(self):
        a=self.app
        for text in ("read my screen", "What's on my screen?", "स्क्रीन पर क्या दिख रहा है?", "screen par kya dikh raha hai"):
            with patch.dict(a,token='test',drive=Mock(),launch=Mock(),events=__import__('queue').Queue()), patch('screen.read_screen',return_value='answer') as read:
                a['cancelled'].clear()
                a['process'](b'',text)
                read.assert_called_once()
                a['drive'].assert_not_called()
                a['launch'].assert_not_called()
                self.assertEqual(a['events'].get_nowait(),('answer','answer'))

    def test_voice_quota(self):
        import urllib.error,io,queue
        a=self.app
        err=urllib.error.HTTPError('https://example.invalid',429,'quota',{},io.BytesIO(b'{"error":{"message":"Quota exceeded for requests per day"}}'))
        with patch.dict(a,token='test',transcribe=Mock(side_effect=err),events=queue.Queue()):
            a['cancelled'].clear()
            a['process'](b'audio')
            self.assertEqual(a['events'].get_nowait(),('notice','daily'))
            a['cancelled'].clear()

    def test_math_voice(self):
        import native_actions as n
        for request in ('Calculate two plus two on calculator', 'Open Calculator and calculate 2+2',
                        'कैलकुलेटर में दो प्लस दो कैलकुलेट करो','2 + 2','what is two plus two?'):
            self.assertEqual(n.intent(request),'math:2:+:2')
        self.assertEqual(n.intent('six times seven'),'math:6:*:7')
        self.assertEqual(n.intent('calculate 18 divided by 3'),'math:18:/:3')
        self.assertEqual(n.intent('twenty one minus five'),'math:21:-:5')

    def test_tab_voice(self):
        from native_actions import intent
        for q in ['open new tab','open a new tab','नया टैब खोलो','new tab kholo']:
            self.assertEqual(intent(q),'tab:')
        self.assertEqual(intent('open a new tab in chrome'),'tab:chrome')
        self.assertEqual(intent('एज में नया टैब खोलो'),'tab:edge')

    def test_no_eval(self):
        from native_actions import intent
        for q in ('cancel','do not open new tab','do not calculate two plus two',
                  '2+2; start cmd','2+2 and send it','open calculator and erase history'):
            self.assertIsNone(intent(q))

    def test_zero_divisor(self):
        import native_actions as n, threading
        with patch.object(n.win,'open_calculator') as call:
            self.assertFalse(n.calculate('math:4:/:0',threading.Event()))
            call.assert_not_called()

    def test_local_chain(self):
        a=self.app
        self.assertEqual(plan('open new tab and calculate two plus two',a['target']),['tab:','math:2:+:2'])
        with patch.dict(a,token='test',drive=Mock(),transcribe=Mock(),launch=Mock(return_value=True),events=__import__('queue').Queue()):
            a['cancelled'].clear()
            a['process'](b'','calculate two plus two on calculator',True)
            a['launch'].assert_called_once_with('math:2:+:2')
            a['drive'].assert_not_called()
            a['transcribe'].assert_not_called()

    def test_app_match(self):
        a=self.app
        with patch.dict(a,apps={'telegram':'testid'}):
            self.assertTrue(a['installed_command']('open telegram'))
            self.assertFalse(a['installed_command']('do not open telegram'))
            self.assertFalse(a['installed_command']('open telegram and post'))

    def test_cancel_before_tab(self):
        import native_actions as n, threading
        cancel=threading.Event()
        cancel.set()
        with patch('subprocess.Popen') as call:
            self.assertFalse(n.new_tab('edge',cancel))
            call.assert_not_called()

    def test_check_display(self):
        from native_actions import matches
        from decimal import Decimal
        self.assertTrue(matches('Display is 4',Decimal(4)))
        self.assertFalse(matches('Display is 0',Decimal(4)))
        self.assertTrue(matches('Display is −5',Decimal(-5)))

if __name__=='__main__': unittest.main()
