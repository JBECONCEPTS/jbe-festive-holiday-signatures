#!/usr/bin/env python3
"""Build JBE email signatures into docs/ (standard + festive for every person in staff.json)."""
import base64, html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ROOT, *a)
GOLD = "#f4a225"

def asset(name):
    for ext, mime in (("png", "image/png"), ("jpg", "image/jpeg")):
        f = P("assets", f"{name}.{ext}")
        if os.path.exists(f):
            return f"data:{mime};base64," + base64.b64encode(open(f, "rb").read()).decode()
    sys.exit(f"missing asset: {name}")

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def tel(n):
    return "tel:+" + re.sub(r"\D", "", n)

def icon_cell(icon, href, text, bold, pad):
    t = html.escape(text)
    fw = "font-weight:bold;" if bold else ""
    alt = "Phone" if icon == "phone" else "Email"
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td width="22" style="width:22px;padding-right:8px;"><a href="{href}"><img src="{{{{asset:{icon}}}}}" width="22" height="22" alt="{alt}" style="display:block;width:22px;height:22px;border:0;"></a></td>'
            f'<td style="font-size:12px;{fw}"><a href="{href}" style="color:#1a1a1a;text-decoration:none;"><span style="color:#1a1a1a;text-decoration:none;">{t}</span></a></td></tr></table>')

def contacts(person, cfg):
    em = lambda e: icon_cell("email", "mailto:" + e, e, False, 0)
    office = icon_cell("phone", tel(cfg["office_phone"]), cfg["office_phone"], True, 0)
    gen = cfg["general_email"]
    cell = lambda inner, pad="0 22px 9px 0", extra="": f'<td valign="middle" style="padding:{pad};{extra}white-space:nowrap;">{inner}</td>'
    if person.get("mobile"):
        mob = icon_cell("phone", tel(person["mobile"]), person["mobile"], True, 0)
        rows = [cell(mob) + cell(em(person["email"])), cell(office) + cell(em(gen))]
    else:
        sep = ('<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td style="border-left:1px solid #d9d7d4;padding-left:14px;">'
               + em(gen) + '</td></tr></table>')
        rows = ['<td colspan="2" valign="middle" style="padding:0 0 9px 0;white-space:nowrap;">' + office + '</td>',
                cell(em(person["email"]), "0 14px 9px 0") + cell(sep, "0 0 9px 14px")]
    body = "\n".join(f"    <tr>{r}</tr>" for r in rows)
    return f'<table role="presentation" cellpadding="0" cellspacing="0" border="0">\n{body}\n  </table>'

def festive_top(f):
    g = html.escape(f["greeting"])
    img = lambda n: f'<img src="{{{{asset:{n}}}}}" width="190" height="46" alt="" style="display:block;width:190px;height:46px;border:0;">'
    return ('<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="716" bgcolor="#ffffff" style="width:716px;background:#ffffff;border-collapse:collapse;"><tr>\n'
            f'<td width="190" valign="top" style="width:190px;">{img("festive-left")}</td>\n'
            f'<td width="336" valign="middle" align="center" style="width:336px;text-align:center;font-family:Georgia,\'Times New Roman\',serif;font-size:24px;font-style:italic;color:#d9931c;mso-line-height-rule:exactly;line-height:30px;">{g}</td>\n'
            f'<td width="190" valign="top" style="width:190px;">{img("festive-right")}</td>\n</tr></table>\n')

def festive_panel(f):
    items = f["dates"]
    weights = [max(len(i["date"]) * 6.2, len(i["status"]) * 5.6) + 22 for i in items]
    avail = 674 - 34 - 124
    widths = [int(avail * w / sum(weights)) for w in weights]
    cells = ""
    for n, (i, w) in enumerate(zip(items, widths)):
        bl = "border-left:1px solid #3a3a3a;padding-left:10px;" if n else ""
        cells += (f'<td width="{w}" valign="middle" style="width:{w}px;{bl}white-space:nowrap;font-family:Arial,Helvetica,sans-serif;mso-line-height-rule:exactly;line-height:14px;">'
                  f'<span style="font-size:11px;font-weight:bold;color:#ffffff;">{html.escape(i["date"])}</span><br>'
                  f'<span style="font-size:10px;font-weight:bold;color:{GOLD};">{html.escape(i["status"])}</span></td>\n')
    label = "<br>".join(html.escape(x) for x in f["label"])
    return ('<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="716" style="width:716px;border-collapse:collapse;"><tr><td style="padding:12px 0 0 0;">\n'
            '<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="716" bgcolor="#111111" style="width:716px;background:#111111;border-collapse:collapse;"><tr><td bgcolor="#111111" style="padding:8px 14px;background:#111111;border:1px solid #c8922e;">\n'
            '<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="674" bgcolor="#111111" style="width:674px;background:#111111;border-collapse:collapse;"><tr>\n'
            '<td width="34" valign="middle" style="width:34px;padding:0 8px 0 0;"><img src="{{asset:festive-calendar}}" width="24" height="24" alt="" style="display:block;width:24px;height:24px;border:0;"></td>\n'
            f'<td width="124" valign="middle" style="width:124px;padding:0 12px 0 0;white-space:nowrap;font-family:Arial,Helvetica,sans-serif;font-size:11px;font-weight:bold;letter-spacing:1px;color:#ffffff;mso-line-height-rule:exactly;line-height:15px;">{label}</td>\n'
            f'{cells}</tr></table>\n</td></tr></table>\n</td></tr></table>\n')

def render(person, cfg, festive):
    tpl = open(P("template.html"), encoding="utf-8").read()
    core = open(P("core.html"), encoding="utf-8").read()
    f = cfg["festive"]
    page = (tpl.replace("{{PAD}}", "10px 22px 14px 22px" if festive else "18px 22px")
               .replace("{{TOP}}", festive_top(f) if festive else "")
               .replace("{{PANEL}}", festive_panel(f) if festive else "")
               .replace("{{CORE}}", core)
               .replace("{{CONTACTS}}", contacts(person, cfg)))
    page = (page.replace("{{NAME}}", html.escape(person["name"].upper()))
                .replace("{{TITLE}}", html.escape(person["title"].upper()))
                .replace("{{EMAIL}}", html.escape(person["email"]))
                .replace("{{PAGE_TITLE}}", html.escape(f'JBE Concepts – {person["name"]}' + (" festive signature" if festive else " signature"))))
    return re.sub(r"\{\{asset:([a-z-]+)\}\}", lambda m: asset(m.group(1)), page)

INDEX = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>JBE Concepts – Email signatures</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:32px 20px 60px;background:#f3f2f2;font-family:Arial,Helvetica,sans-serif;color:#201f1d}
main{max-width:760px;margin:0 auto}
header{border-top:4px solid #111;background:#fff;border-left:1px solid #d9d7d4;border-right:1px solid #d9d7d4;border-bottom:1px solid #d9d7d4;padding:22px 24px;margin-bottom:18px}
h1{font-size:22px;margin:0 0 4px;letter-spacing:.5px}h1 span{color:#f4a225}
header p{margin:0;font-size:14px;color:#5a5754}
.steps{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:18px}
.step{background:#fff;border:1px solid #d9d7d4;padding:14px 18px;font-size:13px;line-height:20px}
.step b{display:block;font-size:12px;letter-spacing:1.5px;color:#8d6852;margin-bottom:6px}
.step ol{margin:0;padding-left:18px}
input{width:100%;padding:13px 16px;font-size:15px;border:1px solid #d9d7d4;border-radius:4px;margin-bottom:12px;background:#fff}
input:focus{outline:2px solid #f4a225;border-color:#f4a225}
.r{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 18px;margin-bottom:8px;background:#fff;border:1px solid #d9d7d4;border-left:3px solid #111}
.r b{font-size:15px}.r span{display:block;font-size:12px;color:#8d6852;margin-top:2px}
.r a{font-size:12px;font-weight:bold;letter-spacing:1px;text-decoration:none;border-radius:4px;padding:9px 14px;white-space:nowrap}
.f{background:#111;color:#fff;border:1px solid #111}.f:hover{background:#333}
.s{color:#5a5754;margin-left:6px}.s:hover{text-decoration:underline}
#none{display:none;padding:20px;text-align:center;color:#5a5754;font-size:14px}
@media(max-width:620px){.steps{grid-template-columns:1fr}}
</style></head>
<body><main>
<header><h1>JBE CONCEPTS <span>Email signatures</span></h1><p>Find your name, open your signature, copy it and paste it into Outlook.</p></header>
<div class="steps">
<div class="step"><b>NEW OUTLOOK</b><ol><li>Settings (gear) → Accounts → Signatures</li><li>New signature, then paste with Ctrl+V</li><li>Set as default for new messages and replies, then Save</li></ol></div>
<div class="step"><b>CLASSIC OUTLOOK</b><ol><li>File → Options → Mail → Signatures</li><li>New, then paste with Ctrl+V</li><li>Choose it for new messages and replies, then OK</li></ol></div>
</div>
<input id="q" type="search" placeholder="Search your name…" autocomplete="off" autofocus>
<div id="list">
%ROWS%</div>
<div id="none">No match. Check the spelling of your name.</div>
</main>
<script>
var q=document.getElementById('q'),rows=[].slice.call(document.querySelectorAll('.r')),none=document.getElementById('none');
q.addEventListener('input',function(){var v=q.value.trim().toLowerCase(),n=0;rows.forEach(function(r){var m=r.getAttribute('data-n').indexOf(v)>-1;r.style.display=m?'':'none';if(m)n++});none.style.display=n?'none':'block'});
</script>
</body></html>
"""

def main():
    cfg = json.load(open(P("config.json"), encoding="utf-8"))
    staff = json.load(open(P("staff.json"), encoding="utf-8"))
    out = P("docs")
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    rows = ""
    for s in staff:
        k = slug(s["name"])
        for festive, suffix in ((False, ""), (True, "-festive")):
            open(os.path.join(out, f"{k}{suffix}.html"), "w", encoding="utf-8").write(render(s, cfg, festive))
        rows += (f'<div class="r" data-n="{html.escape((s["name"]+" "+s["title"]).lower())}"><div><b>{html.escape(s["name"])}</b><span>{html.escape(s["title"])}</span></div>'
                 f'<div><a class="f" href="{k}-festive.html">GET SIGNATURE</a><a class="s" href="{k}.html">Standard</a></div></div>\n')
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(INDEX.replace("%ROWS%", rows))
    open(os.path.join(out, ".nojekyll"), "w").close()
    print(f"built {len(staff)} people -> docs/")

if __name__ == "__main__":
    main()
