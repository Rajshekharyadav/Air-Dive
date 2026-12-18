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

if __name__=='__main__': unittest.main()
