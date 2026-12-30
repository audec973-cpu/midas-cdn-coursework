"""Offline regression tests with synthetic identities. No MIDAS calls."""
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

import pymupdf as fitz
from docx import Document
import course

class JobTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = Path(tmp.name)
        source = p / 'example.pdf'
        with fitz.open() as pdf:
            for i in range(2):
                pdf.new_page().insert_text((72, 72), 'Task %d' % i)
            pdf.save(source)
        self.args = Namespace(source=source, id='000000025', name='示例', out=p/'jobs')
        course.init(self.args)
        self.job = next(self.args.out.iterdir()).resolve()
        self.config = self.job/'任务.json'
        self.cfg = course.read(self.config)
        self.cfg.update(设计依据='示例', 人群规则='尾号', 人群值=2.5, 人群依据='示例公式',
                        模型路线='T45', 结构=course.base(), 任务书页=[2])

    def build(self):
        course.dump(self.config, self.cfg)
        course.prepare(self.job)
        return course.context(self.job)[2]

    def test_load_and_identity(self):
        v = self.build()
        state = course.read(v/'准备.json')
        self.assertEqual(float(state['人群kN每平方米']), 2.75)
        self.assertEqual(float(state['线荷载']), 4.125)
        model = (v/'待导入.mct').read_bytes().decode('gbk')
        self.assertIn('USER=示例', model)
        self.assertIn(self.args.id, model)
        self.assertNotIn('@@', model)
        self.assertEqual(model.count('-4.125,'), 160)
        self.assertIn('-0.45375', model)
        self.assertIn(' 0.45375', model)
        self.assertIn(self.args.id, ''.join(p.text for p in Document(v/'封面.docx').paragraphs))
        with fitz.open(v/'任务书.pdf') as task:
            self.assertEqual(len(task), 1)
            self.assertIn('Task 1', task[0].get_text())
        self.assertEqual(v, self.build())

    def test_change_route(self):
        first = self.build()
        self.cfg['结构']['桥宽m'] = 12
        with self.assertRaises(ValueError):
            self.build()
        self.cfg['模型路线'] = '新建'
        other = self.build()
        self.assertNotEqual(first, other)
        self.assertFalse((other/'待导入.mct').exists())
        self.assertTrue((first/'待导入.mct').exists())

    def test_fixed_load_and_tampering(self):
        self.cfg.update(人群规则='定值', 人群值=3)
        v = self.build()
        self.assertEqual(float(course.read(v/'准备.json')['线荷载']), 4.5)
        (v/'待导入.mct').write_text('edited', encoding='utf8')
        with self.assertRaises(ValueError):
            self.build()

    def test_no_silent_default(self):
        with self.assertRaises(ValueError):
            course.prepare(self.job)

if __name__ == '__main__':
    unittest.main()
