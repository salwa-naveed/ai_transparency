"""Checks the quoted phrases in the policy paper's 'Phrasing from Existing Policies' tables against the source texts.
Usage: python3 -I tools/check_paper_phrases.py SRC_DIR   (SRC_DIR has m2521.pdf, co189.pdf, tx149.htm, ny7543b.pdf; PYLIB env var for pypdf)
Reports: exact (verbatim in text), close (best fuzzy match with a snippet), or not found."""
import difflib, html, io, os, re, sys
if os.environ.get('PYLIB'): sys.path.insert(0, os.environ['PYLIB'])
import pypdf

D = sys.argv[1]


def pdf_text(p):
    return '\n'.join((pg.extract_text() or '') for pg in pypdf.PdfReader(p).pages)


def html_text(p):
    s = open(p, encoding='utf-8', errors='replace').read()
    return html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?is)<(script|style).*?</\1>', ' ', s)))


T = {'M-25-21': pdf_text(os.path.join(D, 'm2521.pdf')), 'CO SB 26-189': pdf_text(os.path.join(D, 'co189.pdf')),
     'TX HB 149': html_text(os.path.join(D, 'tx149.htm')), 'NY S 7543-B': pdf_text(os.path.join(D, 'ny7543b.pdf'))}
for k, v in T.items():
    print('text', k, len(v), 'chars')

norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
words = lambda s: re.findall(r"[a-z0-9$,'-]+", s.lower())

P = [
 ('CO SB 26-189', 'technology that processes personal data to generate scores, rankings, predictions, or recommendations used to make or guide decisions about individuals'),
 ('CO SB 26-189', 'materially influences a consequential decision'),
 ('CO SB 26-189', 'its output is a non-trivial factor that actually affects the outcome'),
 ('CO SB 26-189', 'as opposed to incidental, clerical, or purely administrative uses'),
 ('CO SB 26-189', 'essential government services and benefits'),
 ('CO SB 26-189', 'tell consumers when ADMT is used'),
 ('CO SB 26-189', 'explain adverse outcomes within 30 days'),
 ('CO SB 26-189', "documentation on a covered tool's intended uses, limitations, and updates"),
 ('CO SB 26-189', 'Only the Attorney General can enforce the law, generally after giving a 60-day chance to cure a violation'),
 ('CO SB 26-189', 'applying only to decisions made on or after that date'),
 ('CO SB 26-189', 'offer data correction and meaningful human review'),
 ('M-25-21', "a principal basis for a decision or action that has a legal, material, binding, or significant effect on people's rights, access to programs or critical government services, health and safety, or similar interests"),
 ('M-25-21', 'adjudicate benefits applications, determine continued eligibility, detect fraud in government services, or adjudicate penalties in benefits programs'),
 ('M-25-21', 'annual AI use case inventories'),
 ('M-25-21', 'publicly report their determinations and waivers on high-impact AI'),
 ('M-25-21', 'pre-deployment testing, complete an impact assessment, monitor the system, ensure human oversight, and offer consistent remedies or appeals'),
 ('M-25-21', 'timely human review and a chance to appeal when appropriate'),
 ('M-25-21', 'ensure human oversight'),
 ('NY S 7543-B', "automated decision-making systems that affect people's benefits, rights, safety, or welfare"),
 ('NY S 7543-B', 'disclose details about the systems it already uses'),
 ('NY S 7543-B', 'anyone acting for them'),
 ('NY S 7543-B', 'publish a public impact assessment every two years testing for bias and discrimination'),
 ('NY S 7543-B', 'stop using any system found to be discriminatory'),
 ('NY S 7543-B', 'made public on the agency website'),
 ('NY S 7543-B', 'sent to the governor, the temporary president of the senate, and the speaker of the assembly at least 30 days prior to any use or implementation'),
 ('NY S 7543-B', 'unless a law specifically authorizes it'),
 ('TX HB 149', 'disclosure duties for government agencies and health care providers using AI with consumers'),
 ('TX HB 149', 'sandbox'),
 ('TX HB 149', 'seven-member Texas AI Council to advise the legislature'),
 ('TX HB 149', 'limits government use of AI for social scoring and biometric identification'),
 ('TX HB 149', 'unlawful discrimination, infringing constitutional rights'),
]


def best(text, phrase):
    """best matching window by word overlap, then SequenceMatcher on that window"""
    tw = re.findall(r"\S+", text)
    n = max(len(phrase.split()), 4)
    pw = set(words(phrase))
    bestscore, bestwin = 0, ''
    step = max(n // 2, 3)
    for i in range(0, max(len(tw) - n, 1), step):
        win = ' '.join(tw[i:i + n + 4])
        s = len(pw & set(words(win))) / max(len(pw), 1)
        if s > bestscore:
            bestscore, bestwin = s, win
    r = difflib.SequenceMatcher(None, norm(phrase), norm(bestwin)).ratio()
    return bestscore, r, bestwin


for src, ph in P:
    t = T[src]
    if norm(ph) in norm(t):
        print('EXACT     ', src, '|', ph[:80])
    else:
        sc, r, w = best(t, ph)
        tag = 'CLOSE     ' if (sc >= 0.8 or r >= 0.8) else ('PARTIAL   ' if sc >= 0.5 else 'NOT FOUND ')
        print(tag, src, '|', ph[:80], '| words %.0f%%, text %.0f%%' % (sc * 100, r * 100))
        if tag.strip() in ('CLOSE', 'PARTIAL'):
            print('             text says:', re.sub(r'\s+', ' ', w)[:230])
