import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from tools.run_tests_isolated import selected_modules,run_modules


class IsolatedRunnerTests(unittest.TestCase):
    def test_shards_cover_every_module_once(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)
            expected={root/f'test_{i:02}.py' for i in range(17)}
            for path in expected:path.touch()
            shards=[set(selected_modules(root,index,4)) for index in range(4)]
            self.assertEqual(set.union(*shards),expected)
            self.assertEqual(sum(map(len,shards)),len(expected))
            self.assertTrue(all(shards))

    def test_child_failure_and_empty_suite_are_not_reported_as_success(self):
        results=iter((SimpleNamespace(returncode=1,stdout='Ran 7 tests in 0.1s\nFAILED'),SimpleNamespace(returncode=0,stdout='Ran 0 tests in 0.1s\nOK')))
        records=run_modules([Path('tests/test_a.py'),Path('tests/test_b.py')],runner=lambda *a,**k:next(results))
        self.assertEqual([r['passed'] for r in records],[False,False])
        self.assertEqual([r['tests'] for r in records],[7,0])

    def test_each_module_uses_a_separate_python_invocation(self):
        commands=[]
        def runner(command,**options):
            commands.append(command)
            self.assertEqual(options['env']['PYTHONUTF8'],'1')
            return SimpleNamespace(returncode=0,stdout='Ran 2 tests in 0.1s\nOK')
        records=run_modules([Path('tests/test_a.py'),Path('tests/test_b.py')],runner)
        self.assertEqual(len(commands),2)
        self.assertNotEqual(commands[0][-2],commands[1][-2])
        self.assertTrue(all(r['passed'] for r in records))
