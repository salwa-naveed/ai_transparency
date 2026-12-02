"""Aligns the site's framework labels and wording with the revised policy paper (four components plus the model bill's human review and enforcement sections)."""
import os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

NEW = {
 'I': ('Component 1 · Model bill § 2', 'Each state agency administering a benefits program publishes a machine-readable inventory of every ADS used in a covered decision: name and purpose, program and decision types, vendor, date of deployment, and date of the latest impact assessment. It is updated when a system is added or materially changed and recertified every year; waivers are reported publicly; a system not on the inventory may not be used ("no inventory, no use").'),
 'N': ('Component 2 · Model bill § 3', 'Every notice of a covered decision says whether an automated system was used, names it with its inventory identifier, and describes its role. For an adverse decision the agency gives a plain-language explanation of the principal factors, data inputs, output and effect within a set number of days and before a fair hearing, with hearing deadlines tolled, and the notice explains how to request human review, correct data and appeal.'),
 'A': ('Component 3 · Model bill § 4', 'A published assessment before use, on any material change, and at least every [two] years, covering discrimination (error rates by protected class), accuracy, validity, access and take-up, human-system interaction, privacy and security, and contestability. Independent review, post-deployment monitoring and reporting, a commission that can suspend or discontinue a system, and assessments sent to the governor and legislative leaders before a new system takes effect.'),
 'H': ('Model bill § 5 (not a numbered component)', 'No adverse covered decision rests solely on automated output. The person is entitled to timely, meaningful human review (by a trained person with real authority to change the outcome) and to an appeal, preserving existing fair-hearing rights.'),
 'V': ('Component 4 · Model bill § 6', 'Contracts require documentation of intended uses, limits, validation and subgroup performance, data sources and updates, notice of material changes, and a plain-language public summary published with the inventory entry. Redactions are limited and justified; vendors cooperate with assessments and audits; the commission and auditors get technical access under confidentiality; trade-secret claims cannot block disclosure to the person affected; no contract with a vendor that refuses these terms.'),
 'O': ('Model bill § 7', 'An independent oversight office or commission that receives complaints, reviews inventories and issues determinations; attorney-general enforcement with a cure period; existing fair-hearing and due-process remedies preserved. A private right of action is optional.'),
}
ROWNAME = {'I': 'Public inventory', 'N': 'Notice and explanation', 'A': 'Impact assessment, testing and monitoring', 'H': 'Human review and appeal',
           'V': 'Vendor and developer duties', 'O': 'Oversight body and enforcement'}

# ---- app.js: chart row labels and popup descriptions
ap = os.path.join(R, 'app.js')
s = open(ap, encoding='utf-8').read()
for k, (lab, d) in NEW.items():
    pat = re.compile(r"(\{k:'%s',n:'[^']*',s:)'[^']*'(,d:)'(?:[^'\\]|\\.)*'(\})" % k)
    assert pat.search(s), k
    s = pat.sub(lambda m: m.group(1) + repr(lab).replace('\\\\u00b7', '·') + m.group(2) + repr(d) + m.group(3), s, count=1)
open(ap, 'w', encoding='utf-8').write(s)

# ---- index.html
hp = os.path.join(R, 'index.html')
h = open(hp, encoding='utf-8').read()
h = h.replace('This site maps state laws and bills against that five-part framework, plus oversight and enforcement.',
              'This site maps state laws and bills against a recommended framework with four components (public inventory, individual notice, impact assessment, vendor duties), plus the human review and enforcement sections of its model bill.')
a = h.index('<p>The six rows come from the policy paper')
b = h.index('</p>', a) + 4
h = h[:a] + ('<p>The six rows come from the policy paper this project is built on, which proposes a state bill regulating automated decision systems (ADS) in public benefits programs. Its framework has four components: (1) a public inventory of ADS, (2) individual notice and explanation, (3) impact assessment, testing and monitoring, and (4) vendor and developer obligations. Its model bill adds two more sections that this site tracks as their own rows: meaningful human review and appeal (§ 5) and enforcement with an oversight body (§ 7). The paper draws on OMB memo M-25-21, New York\'s LOADinG Act, Colorado\'s SB 26-189 and Texas\'s TRAIGA.</p>') + h[b:]
for k, (lab, d) in NEW.items():
    pat = re.compile(r'(<tr><th scope="row">%s<br><small>)[^<]*(</small></th><td>)[^<]*(</td>)' % re.escape(ROWNAME[k]))
    assert pat.search(h), k
    h = pat.sub(lambda m: m.group(1) + lab + m.group(2) + d + m.group(3), h, count=1)
h = h.replace('A policy-level requirement, or review limited to certain plans or decision types.',
              'A policy-level requirement, or review limited to certain plans or decision types. A rule that only bars decisions made "solely" or "solely on the basis" of automated output is also loose, because a rubber stamp can satisfy it.')
marker = '    <h4>Other codes</h4>'
note = '    <p class="small">What the ratings do not check: each rating compares a law with the component as a whole. The paper lists many specific features (for example event-triggered inventory updates, "no inventory, no use," an independent reviewer, a public vendor summary, and coverage of counties and contractors). Those are not coded separately here.</p>\n'
if 'What the ratings do not check' not in h:
    h = h.replace(marker, note + marker, 1)
open(hp, 'w', encoding='utf-8').write(h)
print('ok')
