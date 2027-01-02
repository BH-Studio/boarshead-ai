"""Build the 1.6.1.5 manual from the pinned earlier edition, INSTALLATION.md and WINDOWS.md."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess

from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import DecodedStreamObject
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
MANUAL = 'BH-Codex-Harness-Manual.pdf'
PREVIOUS = 'f097539ff5b6ea3ea76bb4632df8c168812cd5a6'
BASE_HASH = '76a9183ce46fa3eeae3f45a3931810646b1f40b2f68f9095b3ada5af21dfd2ef'
SOURCE = 'https://github.com/BH-Studio/boarshead-ai/blob/main/bh-agentic-os/bh-codex-harness/'
NAVY, TEAL, INK, SLATE = '#102840', '#006D69', '#18344A', '#456073'
BODY, BOLD, CODE = 'Helvetica', 'Helvetica-Bold', 'Courier'
VERSION = '1.6.1.5'


def earlier_pages(base):
    raw = base.read_bytes() if base else subprocess.check_output(
        ['git', 'show', f'{PREVIOUS}:bh-agentic-os/bh-codex-harness/{MANUAL}'], cwd=ROOT)
    if sha256(raw).hexdigest() != BASE_HASH:
        raise ValueError('Expected the unmodified 1.6.1.3 edition')
    return PdfReader(BytesIO(raw))


def revise(page, number, total):
    # Update text operators in place so the guide never hides obsolete commands under new ones.
    raw = page.get_contents().get_data()
    changes = {
        1: [('PLANNED MODULES AND OWNER LOOKUP     /     P. 96', 'WINDOWS CLIENT     /     P. 105')],
        2: [('pinned checkout. See section 21 for the two-repository workflow.',
             'pinned checkout. For installation and repair, go to page 98.')],
        8: [
            ('distribution. See page 57 for CLI checks or page 12 for the offline lab.',
             'distribution. See page 98 for repairs and targets or page 12 for the offline lab.'),
            ('For manual setup, skip Read-Host and replace the --codex pair with --manual. For an authorized live',
             'For manual use, omit $codexExe and replace the --codex pair with --manual. For a live'),
            ('probe, append --probe to $options before preview.',
             'probe, append --probe only if authorized. Review the actual remote and registered ID.'),
            (r"$game = 'D:\\Games\\Example'", "$game = Read-Host 'Absolute Git root'"),
            ("'--project', 'Example',", "'--codex', $codexExe\\)"),
            (r"             '--platform', 'native', '--codex', $codexExe\)",
             "# See page 98 to choose registry and platform options."),
            ('$preview.preflight | Format-List', '$preview | ConvertTo-Json -Depth 12'),
            ('Check the path, file list and token. For more targets, repeat --platform. To require an independent',
             'Check the path, ID, targets, warnings and file list. Use --repair for deliberate changes.'),
            ('review, add --review independent and preview again.',
             'For a new project, repeat --platform for multiple targets. Review a fresh preview.'),
            ('rollback and upgrades.', 'rollback. Follow pages 98-104 for upgrades and repair.')],
        9: [('Choose a stable identifier such as Example. Never leave',
             'Use the exact registered ID. Never retain'),
            ('(native)Tj', '(Preview)Tj'), ('(origin)Tj', '(Git selection)Tj')],
        40: [('Repeat pages 7-9 and review the CLI checks on page 57.',
              'See pages 98-104 for repair and upgrade cases.')],
    }
    for old, new in changes.get(number, ()):
        if old.encode() not in raw:
            raise ValueError(f'Unexpected source text on page {number}: {old}')
        raw = raw.replace(old.encode(), new.encode())
    if number == 2:
        raw += (b'\nq 0 .42 .40 rg BT /hebo 10.3 Tf 1 0 0 1 405 718 Tm '
                b'(22    Installation and repair    98) Tj 0 -15 Td (23    Windows client              105) Tj ET Q\n')
    raw = raw.replace(b'1.6.1.3', VERSION.encode()).replace(b' / 97)', f' / {total})'.encode())
    obj = DecodedStreamObject()
    obj.set_data(raw)
    page.replace_contents(obj.flate_encode(level=9))


def chapter(c, number, total, title, body):
    def rect(x, y, w, h, color):
        c.setFillColor(HexColor(color))
        c.rect(x, y, w, h, fill=1, stroke=0)

    def label(x, y, string, font=BODY, size=11, color=INK):
        if x + stringWidth(string, font, size) > 569:
            raise ValueError(f'Page {number} line too long: {string}')
        c.setFillColor(HexColor(color))
        c.setFont(font, size)
        c.drawString(x, y, string)

    rect(0, 787, 612, 5, TEAL)
    label(47, 757, 'BH CODEX HARNESS', BOLD, 9, NAVY)
    section = '23   /   WINDOWS CLIENT' if number >= 105 else '22   /   INSTALLATION AND REPAIR'
    label(187, 757, section, BOLD, 9, TEAL)
    label(477, 757, 'CONTENTS    /    02', BOLD, 8.7, TEAL)
    for y in (51, 742):
        rect(47, y, 518, .65, '#D2E1E8')
    label(47, 706, title, BOLD, 24.5, NAVY)
    label(47, 31, 'SOURCE', BOLD, 7.8, SLATE)
    label(89, 31, 'WINDOWS.md' if number >= 105 else 'INSTALLATION.md', CODE, 8.6, TEAL)
    label(472, 31, VERSION, CODE, 8.8, SLATE)
    label(523, 30, f'{number} / {total}', BOLD, 9.6, NAVY)
    y = 686
    for block in body.strip().split('\n\n'):
        if block.startswith('### '):
            y -= 13
            label(47, y, block[4:], BOLD, 13.8, NAVY)
            y -= 13
        elif block.startswith('~~~powershell\n'):
            lines = block.splitlines()[1:-1]
            size = min(10, 494 / (.6 * max(map(len, lines))))
            if size < 9.1:
                raise ValueError('Wrap code source: ' + max(lines, key=len))
            height = 13 * len(lines) + 17
            rect(47, y - height, 518, height, '#EDF4F7')
            rect(47, y - height, 3, height, NAVY)
            for i, line in enumerate(lines):
                label(58, y - 18 - i * 13, line, 'Courier-Bold', size, NAVY)
            y -= height + 10
        elif block.startswith('> '):
            lines = simpleSplit(block[2:].replace('`', ''), BOLD, 10.3, 492)
            height = len(lines) * 14 + 17
            if y > height + 67:
                y = height + 67
            rect(47, y - height, 518, height, '#E1F3EF')
            rect(47, y - height, 3, height, TEAL)
            for i, line in enumerate(lines):
                label(59, y - 19 - 14 * i, line, BOLD, 10.3, TEAL)
            y -= height
        else:
            if block.startswith('#') or '\n' in block:
                raise ValueError('Unexpected source block: ' + block)
            lines = simpleSplit(block.replace('`', ''), BODY, 11.25, 516)
            for line in lines:
                label(47, y - 10.5, line, BODY, 11.25)
                y -= 15
            y -= 9
    if y < 62:
        raise ValueError(f'Page {number} overflow: {62 - y} pt')
    c.showPage()


def build(base, output):
    reader = earlier_pages(base)
    writer = PdfWriter(clone_from=reader)
    sections = (ROOT / 'INSTALLATION.md').read_text(encoding='utf-8').split('\n## ')[1:]
    sections.extend((ROOT / 'WINDOWS.md').read_text(encoding='utf-8').split('\n## ')[1:])
    before, total = len(reader.pages), len(reader.pages) + len(sections)
    if (before, total) != (97, 108):
        raise ValueError('Update all cross-references for the new pagination')
    for number, page in enumerate(writer.pages, 1):
        revise(page, number, total)
    buffer = BytesIO()
    canvas = Canvas(buffer, pagesize=(612, 792), invariant=1)
    chapters = [section.split('\n', 1) for section in sections]
    for number, (title, text) in enumerate(chapters, before + 1):
        chapter(canvas, number, total, title, text)
    canvas.save()
    for page in PdfReader(buffer).pages:
        writer.add_page(page)
    parent = writer.add_outline_item('22   Installation and repair', before)
    for i, (title, _) in enumerate(chapters, before):
        if i == 104:
            parent = writer.add_outline_item('23   Windows client', i)
        writer.add_outline_item(title, i, parent=parent)
        writer.add_annotation(i, Link(rect=(470, 745, 570, 777), target_page_index=1))
        writer.add_annotation(i, Link(rect=(84, 18, 197, 45), url=SOURCE + ('WINDOWS.md' if i >= 104 else 'INSTALLATION.md')))
    writer.add_annotation(0, Link(rect=(46, 128, 475, 149), target_page_index=104))
    writer.add_annotation(1, Link(rect=(397, 714, 566, 729), target_page_index=before))
    writer.add_annotation(1, Link(rect=(397, 697, 566, 713), target_page_index=104))
    writer.add_metadata({'/Title': f"BH Codex Harness {VERSION} | Operator's Manual and System Design",
                         '/Author': "Boar's Head Studio", '/ModDate': 'D:20270101120000-08\'00\'',
                         '/Producer': 'ReportLab and pypdf',
                         '/Subject': 'Windows clients, desktop and browser testing, and supervised game development'})
    writer.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
    result = BytesIO()
    writer.write(result)
    check = PdfReader(result)
    if len(check.pages) != total or '--project' in check.pages[7].extract_text():
        raise ValueError('Inspect revised manual')
    output.write_bytes(result.getvalue())
    print(f'Wrote {total} pages to {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, help='Local copy of the original 1.6.1.3 manual')
    parser.add_argument('--output', type=Path, default=ROOT / MANUAL)
    args = parser.parse_args()
    build(args.base, args.output)
