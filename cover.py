"""Generate an editable, unbranded A4 title page."""
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

def make_cover(cfg, target):
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21)
    sec.left_margin = sec.right_margin = Cm(3)
    sec.top_margin = sec.bottom_margin = Cm(2.5)
    title = '桥梁工程软件应用'
    doc.core_properties.title = title
    doc.core_properties.author = cfg['姓名']

    def line(text, size, before, bold=False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.bold = bold
        r.font.name = 'Arial'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体' if bold else '宋体')
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor.from_string('19384B' if bold else '202E36')

    line('课　程　设　计', 16, 72)
    line(title, 30, 32, True)
    line(cfg.get('题目') or cfg['结构'].get('桥型') or '桥梁结构设计', 15, 18)
    line('姓　　名　　' + cfg['姓名'], 15, 105)
    line('学　　号　　' + cfg['学号'], 15, 16)
    if cfg.get('指导教师'):
        line('指导教师　　' + cfg['指导教师'], 15, 16)
    line(cfg['日期'], 14, 88)
    doc.save(target)
