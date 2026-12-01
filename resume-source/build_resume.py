"""Render resume.txt into a single-column, ATS-safe HTML page (printed to PDF by Edge)."""
import html, re, sys
src, out = sys.argv[1], sys.argv[2]
lines = [l.rstrip() for l in open(src, encoding='utf-8').read().splitlines()]
e = html.escape
SECTIONS = {"SUMMARY", "KEY ACHIEVEMENTS", "EXPERIENCE", "SKILLS", "EDUCATION", "CERTIFICATIONS"}
date_re = re.compile(r"^(.*?)\s{3,}(\S.*)$")

body = []
name, headline, contact = lines[0], lines[1], lines[2]
body.append(f'<h1>{e(name.title())}</h1><p class="headline">{e(headline)}</p><p class="contact">{e(contact)}</p>')
section, in_list = None, False
def close_list():
    global in_list
    if in_list: body.append('</ul>'); in_list = False
for l in lines[3:]:
    if not l.strip(): continue
    if l in SECTIONS:
        close_list(); section = l
        body.append(f'<h2>{e(l.title() if l != "KEY ACHIEVEMENTS" else "Key Achievements")}</h2>'); continue
    if l.startswith('• '):
        if not in_list: body.append('<ul>'); in_list = True
        body.append(f'<li>{e(l[2:])}</li>'); continue
    close_list()
    if section == "SUMMARY":
        body.append(f'<p class="summary">{e(l)}</p>')
    elif section == "SKILLS":
        k, v = l.split(':', 1); body.append(f'<p class="skill"><b>{e(k)}:</b>{e(v)}</p>')
    elif section in ("EXPERIENCE", "EDUCATION"):
        m = date_re.match(l)
        if m:
            left, right = m.groups()
            if ' | ' in left:
                t, c = left.split(' | ', 1)
                body.append(f'<div class="role"><span><b>{e(t)}</b> | {e(c)}</span><span class="date">{e(right)}</span></div>')
            else:
                body.append(f'<div class="role sub"><span><b>{e(left)}</b></span><span class="date">{e(right)}</span></div>')
        else:
            body.append(f'<p class="company"><b>{e(l)}</b></p>')
    else:
        body.append(f'<p>{e(l)}</p>')
close_list()

doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Giridhar Kannabiran Resume</title>
<meta name="author" content="Giridhar Kannabiran">
<style>
@page {{ size: A4; margin: 14mm 16mm 14mm 16mm; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: Arial, Helvetica, sans-serif; font-size: 10pt; line-height: 1.35; color: #1a1a1a; }}
h1 {{ font-size: 20pt; letter-spacing: .5pt; text-transform: uppercase; color: #111; }}
.headline {{ font-size: 11.5pt; font-weight: bold; color: #1f2f6b; margin-top: 2pt; }}
.contact {{ font-size: 9.5pt; color: #333; margin-top: 3pt; }}
h2 {{ font-size: 11pt; text-transform: uppercase; letter-spacing: .8pt; color: #1f2f6b; border-bottom: 1pt solid #1f2f6b; padding-bottom: 2pt; margin: 11pt 0 5pt; }}
.summary {{ margin-bottom: 2pt; }}
ul {{ margin: 2pt 0 0 14pt; }}
li {{ margin-bottom: 2pt; padding-left: 2pt; }}
.role {{ display: flex; justify-content: space-between; gap: 12pt; margin-top: 7pt; break-after: avoid; }}
.role.sub {{ margin-top: 4pt; }}
.company {{ margin-top: 7pt; break-after: avoid; }}
.date {{ white-space: nowrap; color: #333; }}
.skill {{ margin-bottom: 3pt; }}
.role + ul, .company + .role {{ break-before: avoid; }}
ul {{ break-inside: avoid; }}
</style></head><body>
{''.join(body)}
</body></html>'''
open(out, 'w', encoding='utf-8').write(doc)
print('ok')
