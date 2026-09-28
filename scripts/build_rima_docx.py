#!/usr/bin/env python3
"""Generate the Rima campaign report: high-performing combinations + full templates + analysis."""
import json, re
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x1F, 0x38, 0x64)
GREEN = RGBColor(0x1B, 0x7A, 0x3D)
AMBER = RGBColor(0xB0, 0x6A, 0x00)
RED = RGBColor(0xB0, 0x1C, 0x1C)
GREY = RGBColor(0x55, 0x55, 0x55)
MONO = 'Consolas'

templates = json.load(open('/tmp/templates_full.json'))
an = json.load(open('/tmp/an.json'))

# ---------- spintax / handlebars renderer ----------
def render(text):
    if not text:
        return ''
    t = text
    ifelse = re.compile(r"\{\{#if[^}]*\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}", re.S)
    prev = None
    while prev != t:
        prev = t; t = ifelse.sub(lambda m: m.group(1), t)
    ifonly = re.compile(r"\{\{#if[^}]*\}\}(.*?)\{\{/if\}\}", re.S)
    prev = None
    while prev != t:
        prev = t; t = ifonly.sub(lambda m: m.group(1), t)
    # resolve handlebars placeholders BEFORE collapsing spintax braces
    reps = {'{{first_name}}': '[First Name]', '{{informalAddress}}': '[City]',
            '{{phone_number}}': '[phone]', '{{sl_day_of_week}}': 'Monday',
            '{{sl_time_of_day}}': 'morning'}
    for k, v in reps.items():
        t = t.replace(k, v)
    t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    # now collapse spintax {a|b|c} -> first option
    brace = re.compile(r"\{([^{}]*)\}")
    def pick(m):
        inner = m.group(1)
        return inner.split('|')[0] if '|' in inner else inner
    prev = None
    while prev != t:
        prev = t; t = brace.sub(pick, t)
    t = t.replace('%sender-firstname%', '[Keyla]').replace('%sender-name%', '[Keyla N]')
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r'\n[ \t]+', '\n', t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.strip()

def first_subject(subj):
    return render(subj)

# ---------- docx helpers ----------
def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)

def set_cell(cell, text, bold=False, color=None, size=9, align='left', white=False):
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = {'left': WD_ALIGN_PARAGRAPH.LEFT, 'center': WD_ALIGN_PARAGRAPH.CENTER,
                   'right': WD_ALIGN_PARAGRAPH.RIGHT}[align]
    run = p.add_run(text); run.bold = bold; run.font.size = Pt(size)
    if white: run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    elif color: run.font.color.rgb = color

def H(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.color.rgb = NAVY
    return h

def raw_block(doc, label, subject, body):
    p = doc.add_paragraph()
    r = p.add_run(label); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = NAVY
    # subject line (raw)
    ps = doc.add_paragraph()
    r = ps.add_run('Subject (raw):  '); r.bold = True; r.font.size = Pt(8.5); r.font.color.rgb = GREY
    r = ps.add_run(subject or '(continues thread — no subject)')
    r.font.name = MONO; r.font.size = Pt(8.5)
    # body raw
    pb = doc.add_paragraph()
    r = pb.add_run('Body (raw template with spintax):'); r.bold = True; r.font.size = Pt(8.5); r.font.color.rgb = GREY
    bp = doc.add_paragraph()
    shade_para(bp, 'F2F4F8')
    r = bp.add_run(body); r.font.name = MONO; r.font.size = Pt(8)
    # rendered example
    pe = doc.add_paragraph()
    r = pe.add_run('Example (one rendered version):'); r.bold = True; r.font.size = Pt(8.5); r.font.color.rgb = GREEN
    ep = doc.add_paragraph()
    shade_para(ep, 'EAF5EC')
    rendered = (('Subject: ' + first_subject(subject) + '\n\n') if subject else '') + render(body)
    r = ep.add_run(rendered); r.font.size = Pt(9); r.italic = True

def shade_para(paragraph, hexcolor):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    pPr.append(shd)

def get_variant(seq, label):
    for v in templates[str(seq)]:
        if v['label'] == label:
            return v
    return None

# ================= BUILD =================
doc = Document()
style = doc.styles['Normal']; style.font.name = 'Calibri'; style.font.size = Pt(10.5)

# ---- Title ----
t = doc.add_paragraph()
r = t.add_run('Rima AI — Cold Email Campaign'); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = NAVY
sub = doc.add_paragraph()
r = sub.add_run('Performance Analysis, High-Performing Combinations & Full Templates'); r.bold = True; r.font.size = Pt(13); r.font.color.rgb = GREY
meta = doc.add_paragraph()
r = meta.add_run('Prepared for Cedric Foudjet (Rima AI)  ·  June 9, 2026\n'); r.font.size = Pt(9); r.font.color.rgb = GREY
r = meta.add_run('Campaign: "Rima – Reconciliation Outreach to non-respondents (Nationwide)"  ·  Status: Active\n'); r.font.size = Pt(9); r.font.color.rgb = GREY
r = meta.add_run('Performance metric = interested replies per 5,000 emails sent (raw interested / sent in parentheses). '
                 'Cross-section window: "since Tuesday." Lifetime campaign figures pulled from campaign analytics.')
r.font.size = Pt(9); r.italic = True; r.font.color.rgb = GREY

# ---- Executive Summary ----
H(doc, 'Executive Summary')
bullets = [
    ('Keyla N is the single biggest lever.', ' She outperforms every other sender on every theme she runs — '
     '7.2 interested / 5K overall vs. 2.7 for Gana and 1.2 for Cedric (≈2.7× and ≈6×).'),
    ('Best reliable combination: Keyla N × "Free AI cert".', ' 13.8 interested / 5K (4 replies on ~1.4K sent, '
     '0.28% reply) — the highest rate backed by more than one response, and the most efficient per email.'),
    ('Best high-volume combination: Keyla N × "Recs".', ' 6.6 interested / 5K (4 replies on 3.1K sent) — proven at scale.'),
    ('Two themes are dead weight.', ' "Bookkeeping" (0 / 2.5K) and "AI/automation" (0 / 1.2K, since-Tuesday window) '
     'produced zero interest — pause or rebuild them.'),
    ('One eye-catching outlier is not yet real.', ' Gana × "Local firms" shows 13.4 / 5K, but on a single reply '
     'across 372 sends — statistical noise. Worth a larger test, not a conclusion.'),
    ('The machine is healthy.', ' 61,258 emails sent lifetime to 38,736 unique firms, 750 total replies, 1.37% bounce, '
     '0 spam complaints — deliverability is in good shape, so the lever is messaging, not infrastructure.'),
]
for lead, rest in bullets:
    p = doc.add_paragraph(style='List Bullet'); rr = p.add_run(lead); rr.bold = True; p.add_run(rest)

# ---- Campaign Snapshot ----
H(doc, 'Campaign Snapshot')
def _i(x):
    try: return int(x)
    except (TypeError, ValueError): return 0
sent = _i(an['sent_count']); uniq = _i(an['unique_sent_count']); replies = _i(an['reply_count'])
bounce = _i(an['bounce_count']); total = _i(an['total_count']); unsub = _i(an['unsubscribed_count'])
snap = [
    ('Status', 'Active'),
    ('Launched', '8 May 2026 (≈1 month live)'),
    ('Total leads loaded', f'{total:,}'),
    ('Unique firms emailed', f'{uniq:,}'),
    ('Total emails sent (incl. follow-ups)', f'{sent:,}'),
    ('Total replies (all types)', f'{replies:,}'),
    ('Reply rate (per send / per firm)', f'{replies/sent*100:.2f}% / {replies/uniq*100:.2f}%'),
    ('Bounces', f'{bounce:,}  ({bounce/sent*100:.2f}% of sends)'),
    ('Spam complaints / unsubscribes', f'{unsub} tracked'),
    ('Daily send cap', '5,500 leads/day  (≈20 min between emails)'),
    ('Sequence', '5 touches  ·  plain-text  ·  open/click tracking off (deliverability-first)'),
]
tb = doc.add_table(rows=0, cols=2); tb.style = 'Table Grid'; tb.alignment = WD_TABLE_ALIGNMENT.LEFT
for k, v in snap:
    cells = tb.add_row().cells
    set_cell(cells[0], k, bold=True, size=9.5); set_cell(cells[1], v, size=9.5)
    shade(cells[0], 'F2F4F8')
p = doc.add_paragraph()
r = p.add_run('Note on "replies": the 750 figure counts all replies (including not-interested and out-of-office). '
              '"Interested" replies — the metric in the table below — are a subset and are what the theme analysis tracks.')
r.italic = True; r.font.size = Pt(8.5); r.font.color.rgb = GREY

# ---- Cross-section table ----
H(doc, 'Performance: Sender × Theme (since Tuesday)')
doc.add_paragraph('Each cell = interested replies per 5K (raw interested / sent). "–" = not run. '
                  'Green = the two reliable winners.')
mh = ['Sender ↓ \\ Theme →', 'Recs', 'AI cert (free)', 'AI/automation', 'Bookkeeping', 'Local firms', 'Row /5K']
matrix = [
    ['Cedric Foudjet', '2.7 (2/3.7K)', '0 (0/2.1K)', '0 (0/1.2K)', '0 (0/802)', '0 (0/264)', '1.2'],
    ['Keyla N', '6.6 (4/3.1K)', '13.8 (4/1.4K)', '–', '0 (0/500)', '0 (0/182)', '7.2'],
    ['Gana Gwanyghaa', '2.9 (4/7.0K)', '2.6 (2/3.9K)', '–', '0 (0/1.2K)', '13.4 (1/372)', '2.7'],
    ['Col /5K', '3.7 (10/13.7K)', '4.0 (6/7.4K)', '0 (0/1.2K)', '0 (0/2.5K)', '6.1 (1/818)', '3.1'],
]
mt = doc.add_table(rows=1, cols=len(mh)); mt.alignment = WD_TABLE_ALIGNMENT.CENTER; mt.style = 'Table Grid'
hdr = mt.rows[0].cells
for i, htext in enumerate(mh):
    set_cell(hdr[i], htext, bold=True, size=8.5, align='center', white=True); shade(hdr[i], '1F3864')
highlight = {(1, 1): 'C6EFCE', (1, 2): 'C6EFCE'}
for ri, mrow in enumerate(matrix):
    cells = mt.add_row().cells
    is_total = mrow[0] == 'Col /5K'
    for ci, val in enumerate(mrow):
        bold = (ci == 0) or is_total or (ci == len(mrow) - 1)
        set_cell(cells[ci], val, bold=bold, size=8.5, align='left' if ci == 0 else 'center')
        if (ri, ci) in highlight: shade(cells[ci], highlight[(ri, ci)])
        if is_total: shade(cells[ci], 'EDEDED')

# ---- Ranked combinations ----
H(doc, 'High-Performing Combinations (Ranked)')
doc.add_paragraph('Ranked by interested-per-5K, qualified by how many actual replies back the number (confidence).')
rows = [
    ('1', 'Keyla N × Free AI cert', '13.8', '4 / ~1.4K', '0.28%', 'Strong', GREEN, 'Scale now — top play'),
    ('2', 'Keyla N × Recs', '6.6', '4 / 3.1K', '0.13%', 'Strong', GREEN, 'Scale — proven at volume'),
    ('3', 'Gana × Recs', '2.9', '4 / 7.0K', '0.06%', 'Moderate', AMBER, 'Keep as secondary'),
    ('4', 'Cedric × Recs', '2.7', '2 / 3.7K', '0.05%', 'Low–Mod', AMBER, 'Keep limited'),
    ('5', 'Gana × Free AI cert', '2.6', '2 / 3.9K', '0.05%', 'Low–Mod', AMBER, 'Keep limited'),
    ('—', 'Gana × Local firms', '13.4', '1 / 372', '0.27%', 'Noise (n=1)', RED, 'Re-test at larger volume'),
]
headers = ['#', 'Sender × Theme', 'Per 5K', 'Raw', 'Reply %', 'Confidence', 'Action']
table = doc.add_table(rows=1, cols=len(headers)); table.alignment = WD_TABLE_ALIGNMENT.CENTER; table.style = 'Table Grid'
hdr = table.rows[0].cells
for i, htext in enumerate(headers):
    set_cell(hdr[i], htext, bold=True, size=9, align='center', white=True); shade(hdr[i], '1F3864')
for row in rows:
    cells = table.add_row().cells
    set_cell(cells[0], row[0], bold=True, align='center', size=9)
    set_cell(cells[1], row[1], bold=True, size=9)
    set_cell(cells[2], row[2], align='center', size=9, bold=True)
    set_cell(cells[3], row[3], align='center', size=9)
    set_cell(cells[4], row[4], align='center', size=9)
    set_cell(cells[5], row[5], align='center', size=9, color=row[6], bold=True)
    set_cell(cells[6], row[7], size=9)
note = doc.add_paragraph()
r = note.add_run('Row #6 (Gana × Local firms) is listed separately because its high rate rests on a single reply — '
                 'do not treat it as a winner until validated at volume.')
r.italic = True; r.font.size = Pt(8.5); r.font.color.rgb = GREY

# ---- Deeper analysis ----
H(doc, 'Deeper Analysis')
paras = [
    ('By sender (overall).', ' Keyla N 7.2 › Gana 2.7 › Cedric 1.2 interested / 5K. Keyla is the single most important '
     'variable in the campaign and beats the others on every theme she touches — same templates, different name, far better '
     'numbers. The most likely driver is a more credible / approachable sender identity; the copy is held constant.'),
    ('By theme (overall).', ' Free AI cert 4.0 and Recs 3.7 carry the campaign — together they account for 16 of the 17 '
     'interested replies in the window. "Local firms" shows 6.1 but on almost no volume (1 reply). "Bookkeeping" (0/2.5K) '
     'and "AI/automation" (0/1.2K this window) returned nothing.'),
    ('Why Free AI cert ranks above Recs for Keyla.', ' Both produced 4 interested replies, but AI cert did it on less than '
     'half the volume (~1.4K vs 3.1K sent), so it is more than twice as efficient per email — while still resting on a real '
     'sample of 4. It also leads with a concrete, low-friction offer ("50 free spots") rather than a generic pitch, which '
     'tends to convert better on a first touch.'),
    ('Why "AI/automation" likely underperforms on first touch.', ' Those templates are denser and more salesy (ROI math, '
     '"before you hire another staff accountant", "bottleneck on your P&L"). They may work better as follow-up / nurture '
     'angles than as the opener. Recommend testing them at Step 3, not Step 1.'),
    ('Deliverability is not the bottleneck.', ' 1.37% bounce and zero spam complaints across 61K sends is healthy. '
     'Sending plain-text with open/click tracking disabled is the right call for inbox placement. The constraint on results '
     'is which sender + angle you put in front of people, not whether the mail lands.'),
    ('Timing.', ' Responses come fast — ~73% reply same- or next-day and ~90% within three days. So a slow start to a week '
     'is a real signal, not a lag; if the first day or two is weak, the week usually stays weak. Front-load the best '
     'sender/theme combos early in the week (Tue–Thu), since Fri–Sun are lower-response and less reliable.'),
]
for lead, rest in paras:
    p = doc.add_paragraph(); r = p.add_run(lead); r.bold = True; p.add_run(rest)

# ---- Sequence structure ----
H(doc, 'Sequence Structure (5 touches)')
doc.add_paragraph('The campaign runs a 5-step cadence. Themes live in the Step 1 opener; later steps alternate short '
                  '"is this the best number?" nudges with fresh value angles, ending on a soft break-up.')
steps = [
    ('Step 1 — Opener', 'Day 0', '15 variants', 'Main value proposition. This is where the themes (Recs / AI cert / AI-automation) are tested.'),
    ('Step 2 — Nudge', '+1 day', '6 variants', 'Short "is [phone] the best number?" follow-ups + an AI-cert resend.'),
    ('Step 3 — Re-pitch', '+7 days', '17 variants', 'Second value email from a different angle (ROI math, capacity, "same team 2× clients").'),
    ('Step 4 — Nudge', '+7 days', '6 variants', 'Repeat of the short phone-ask follow-ups + AI-cert resend.'),
    ('Step 5 — Break-up', '+2 days', '14 variants', 'Soft exit ("last note from me", "not trying to be annoying").'),
]
st = doc.add_table(rows=1, cols=4); st.style = 'Table Grid'; st.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, h in enumerate(['Step', 'Delay', 'Variants', 'Purpose']):
    set_cell(st.rows[0].cells[i], h, bold=True, white=True, size=9, align='center'); shade(st.rows[0].cells[i], '1F3864')
for s in steps:
    c = st.add_row().cells
    set_cell(c[0], s[0], bold=True, size=9); set_cell(c[1], s[1], size=9, align='center')
    set_cell(c[2], s[2], size=9, align='center'); set_cell(c[3], s[3], size=9)

# ---- FULL TEMPLATES ----
doc.add_page_break()
H(doc, 'Full Templates')
doc.add_paragraph('Below is the complete copy for each theme. Each template is shown twice: the raw version with spintax '
                  '(the {a|b|c} syntax randomly rotates wording per send to protect deliverability), and one example rendered '
                  'with Keyla N as the sender so you can read it as a recipient would. %sender-name% / %sender-firstname% '
                  'are where the sender identity is injected.')

H(doc, 'Theme 1 — Reconciliation / Bookkeeping / "Local firms" (table: Recs, Bookkeeping, Local firms)', level=2)
doc.add_paragraph('The workhorse opener and the campaign\'s highest-volume theme. Variants A/C/E share the same core copy; '
                  'D is identical with an added STOP-to-unsubscribe line; B is a softer "market-research" angle.')
raw_block(doc, 'Template 1a — core reconciliation pitch  (Step 1, variants A / C / E)',
          get_variant(1, 'A')['subject'], get_variant(1, 'A')['body'])
raw_block(doc, 'Template 1b — "tools you use?" market-research angle  (Step 1, variant B)',
          get_variant(1, 'B')['subject'], get_variant(1, 'B')['body'])

H(doc, 'Theme 2 — AI / Automation (table: AI/automation)', level=2)
doc.add_paragraph('Punchier, ROI-driven angles. Strong as nurture/follow-up; weaker as a first-touch opener in this window.')
for lab, name in [('F', 'Template 2a — "still doing bank recs manually?"  (variant F)'),
                  ('G', 'Template 2b — "your area firms are automating manual work"  (variant G)'),
                  ('H', 'Template 2c — "bank recs & 1040s"  (variant H)'),
                  ('I', 'Template 2d — "before you hire another staff accountant"  (variant I)'),
                  ('J', 'Template 2e — "your team shouldn\'t have to leave Excel"  (variant J)'),
                  ('K', 'Template 2f — "the bottleneck that doesn\'t show up on your P&L"  (variant K)'),
                  ('L', 'Template 2g — "client docs as scans & paper"  (variants L / M)')]:
    v = get_variant(1, lab)
    raw_block(doc, name + '  ·  Step 1', v['subject'], v['body'])

H(doc, 'Theme 3 — Free AI Certification (table: AI cert (free))  ★ TOP PERFORMER', level=2)
doc.add_paragraph('Highest reply efficiency in the campaign. Concrete, low-friction offer; pair with Keyla N.')
v = get_variant(1, 'N')
raw_block(doc, 'Template 3a — "Free AI cert — 50 spots left"  (Step 1, variants N / O)', v['subject'], v['body'])

# ---- Follow-up templates ----
H(doc, 'Follow-up Cadence Templates (Steps 2–5)', level=2)
doc.add_paragraph('Unique follow-up copy used across the nudge, re-pitch and break-up steps.')
follow = [
    (2, 'A', 'Step 2 — phone-ask nudge (variant A)'),
    (2, 'C', 'Step 2 — "tools to automate reconciliation?" + phone ask (variant C)'),
    (3, 'A', 'Step 3 — "getting your feedback" founder angle (variant A)'),
    (3, 'L', 'Step 3 — "the math on one staff accountant vs. automating recs" (variant L)'),
    (3, 'N', 'Step 3 — "same team, 2× the clients" (variant N)'),
    (5, 'I', 'Step 5 — break-up: "last note from me" (variant I)'),
    (5, 'K', 'Step 5 — break-up: "not trying to be annoying" (variant K)'),
]
for seq, lab, name in follow:
    v = get_variant(seq, lab)
    if v:
        raw_block(doc, name, v['subject'], v['body'])

# ---- Recommendations ----
doc.add_page_break()
H(doc, 'Recommended Action Plan')
actions = [
    'Make Keyla N the primary sender across the program — it is the biggest, cheapest lever available.',
    'Concentrate first-touch volume on the two winners: Free AI cert and Recs (Keyla as sender).',
    'Lead with Keyla N × Free AI cert as the top efficiency play; use Keyla N × Recs for raw volume.',
    'Move the AI/automation angles from Step 1 to Step 3 — they read better as nurture than as openers.',
    'Pause or rebuild Bookkeeping and AI/automation as openers — 0 interest across ~3.7K combined first-touch sends.',
    'Run a properly-sized test of "Local firms" (with Keyla as sender) before trusting the 13.4 outlier.',
    'Front-load the best combos on Tue–Thu; treat a soft Mon/Fri–Sun as expected, not as a failure of the changes.',
    'Because ~90% of interested replies land within 3 days, you can read the effect of any change within a few business days — no need to wait weeks.',
]
for a in actions:
    doc.add_paragraph(a, style='List Number')

# ---- Caveats ----
H(doc, 'Caveats')
cav = [
    'Small samples. Most "winning" cells rest on 2–4 interested replies; treat rates as directional, not precise.',
    'Any single-reply cell (e.g. Gana × Local firms) is statistical noise and should not drive decisions on its own.',
    'The cross-section window is "since Tuesday." Friday–Sunday sends skew low and reduce reliability.',
    'Open/click rates are intentionally not tracked (plain-text, deliverability-first), so reply rate is the primary signal.',
    'Rendered examples pick the first spintax option for readability; live sends rotate wording automatically.',
]
for c in cav:
    p = doc.add_paragraph(c, style='List Bullet')
    for r in p.runs:
        r.font.size = Pt(9.5); r.font.color.rgb = GREY

out = '/Users/johncarlomorre/Desktop/Clode COHAI/Rima_Campaign_Analysis_and_Templates.docx'
doc.save(out)
print('Saved:', out)
print('Paragraphs:', len(doc.paragraphs))
