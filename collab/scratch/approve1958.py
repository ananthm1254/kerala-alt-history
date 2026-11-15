import re
p = 'sim/steer/1958.yaml'
t = open(p, encoding='utf8', newline='').read()
nl = '\r\n' if '\r\n' in t else '\n'
t = t.replace('status: draft', 'status: approved', 1)
t = t.replace('autonomy: {autonomous: true}', 'autonomy: {autonomous: false}   # H3 (a): stops at a government fall, a defeat asking resignation, a split, a covert exposure, a Soviet offer', 1)
t = re.sub(r'elections:\r?\n  # preview only.*\r?\n  "1961":.*\r?\n', 'elections: {}   # the preview-only 1961 entry removed at approval' + nl, t)
t = t.replace('# 1958 steering file (DRAFT, pilot method', '# 1958 steering file. Proposal part 1 approved by the user 2026-11-15 ("Approve as recommended"; timeline/1958/_year.md). Pilot method', 1)
props = [
 ('education-1958', 'B', '(b) grant-in-aid and management kept, a teachers service code bill in the July-August session; Education minister by the appointment rule in January', 'T-0130'),
 ('land-commission-1958', 'C', '(b) a Land Reforms Commission in the spring session, report in 1959; no bill in 1958', 'T-0130'),
 ('foreign-investment-act-1958', 'D', '(a) pin passage of the Foreign Investment Act in the spring session', 'T-0130'),
 ('panchayats-amendment-1958', 'E', '(a) the amendment of the Kerala Panchayats Act 1953 introduced in the winter session (Nov 1958), in force by March 1959', 'T-0130'),
 ('delimitation-commission-1958', 'F', '(a) Delimitation Commission on the 1951 census appointed March 1958, a retired High Court judge as chair, report by December 1959', 'T-0130'),
 ('budget-1958', 'G1', '(a) the engine own choice for the July budget; shaped in the budget working session once built', None),
 ('second-plan-frame-1958', 'G2', 'frame only: First Plan Rs 7,751 lakh, lagging schemes re-phased to 1958; the Second Plan is sized in the August Planning Board working session (U7 and open items there)', 'T-0130'),
 ('vizhinjam-report-1958', 'H1', '(a) take the draw; the study reports in December', None),
 ('ceylon-riots-relief-1958', 'H2', '(a) about Rs 2 lakh through the Red Cross to the riots relief, and an offer to talk on Kerala nationals', 'T-0130'),
 ('stops-1958', 'H3', '(a) not autonomous', None),
]
lines = []
for i, item, val, b in props:
    s = '  - {id: %s, item: %s, value: "%s"' % (i, item, val)
    if b:
        s += ', build: %s' % b
    lines.append(s + '}')
t = t.replace('proposals: []', 'proposals:' + nl + nl.join(lines), 1)
t = t.replace('decisions: []', 'decisions:' + nl + '  - {date: "2026-11-15", by: user, text: "Approve as recommended (timeline/1958/_year.md part 1)"}', 1)
open(p, 'w', encoding='utf8', newline='').write(t)

# decisions log
d = 'state/decisions.md'
x = open(d, encoding='utf8', newline='').read()
nl2 = '\r\n' if '\r\n' in x else '\n'
row = ('| 2026-11-15 | **1958 proposal part 1 approved as recommended** (user: "Approve as recommended"; pilot method): B (b) grant-in-aid and management kept, a teachers service code bill; '
       'C (b) a Land Reforms Commission in spring 1958, report 1959, no bill; D (a) Foreign Investment Act passage pinned for the spring session; E (a) Panchayats Act 1953 amendment introduced in the winter session 1958; '
       'F (a) Delimitation Commission appointed March 1958, report by December 1959; G1 (a) the July budget by the engine; G2 the Second Plan sized in the August Planning Board working session; '
       'H1 (a) the Vizhinjam draw; H2 (a) about Rs 2 lakh for Ceylon riot relief and an offer to talk on nationals; H3 (a) not autonomous. Builds T-0128 (one owner per number), T-0129 (real death dates), T-0130 (budget and plan pins, halt, pinned bills) before the steering run | user | sim/steer/1958.yaml |')
if not x.endswith(nl2):
    x += nl2
x += row + nl2
open(d, 'w', encoding='utf8', newline='').write(x)

# year page approval line
y = 'timeline/1958/_year.md'
z = open(y, encoding='utf8', newline='').read()
z = z.replace('*Approval line: (open).*', '*Approved as recommended by the user, 2026-11-15 ("Approve as recommended"). Builds T-0128, T-0129, T-0130.*', 1)
open(y, 'w', encoding='utf8', newline='').write(z)
print('done')
