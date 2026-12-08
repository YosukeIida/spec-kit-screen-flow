import re, sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / ".specify").is_dir())
                       / ".specify/extensions/screen-flow/scripts/python"))
from screen_flow import Mock

C = dict(bg="#17191d", canvas="#131518", raised="#2c2e31", pop="#25272b", bd="rgba(255,255,255,0.094)",
         fg="#eeeeef", mu="#98999b", dim="#696a6d", ac="#96b2d7", acfg="#17191d", wk="#e5c07b", bl="#f0705f",
         scrim="rgba(0,0,0,0.45)")
FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Text', system-ui, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, monospace"
W, H = 390, 844
PAD, GAP, BTN, SEND, CHIP_H, THUMB, R_THUMB = 10, 8, 38, 38, 36, 56, 12
R_CARD = PAD + BTN // 2
ATT_INSET = R_CARD - R_THUMB - PAD
assert R_CARD == PAD + BTN // 2 == PAD + SEND // 2 == PAD + ATT_INSET + R_THUMB

PW, CW = 1200, 340
m = Mock("herdr-pocket", "herdr-pocket chat mock",
         colors=dict(canvas=C["canvas"], fg=C["fg"], muted=C["mu"], accent=C["ac"], border=C["bd"]), font=FONT,
         css="""body{margin:0}
a{color:#96b2d7}a:hover{color:#b0cbef}
a.hot{color:inherit;text-decoration:none}
a.hot:hover,a.hot:focus-visible{outline:2px solid #96b2d7;outline-offset:2px}
code{font-family:ui-monospace,'SF Mono',Menlo,monospace;font-size:0.92em}""",
         created="2026-12-05T13:44:00Z", size=(W, H), sheet_width=PW)

def svg(d, size=18, sw=1.7, color="currentColor"):
    d = re.sub(r"<(\w+)([^>]*?)\s*/>", r"<\1\2></\1>", d)
    return (f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 20 20" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{d}</svg>')
I = dict(
    back='<path d="M12.5 4 6.5 10l6 6"/>',
    more='<circle cx="4.5" cy="10" r="1.2"/><circle cx="10" cy="10" r="1.2"/><circle cx="15.5" cy="10" r="1.2"/>',
    plus='<path d="M10 4v12M4 10h12"/>',
    up='<path d="M10 16V4M5 9l5-5 5 5"/>',
    x='<path d="M5 5l10 10M15 5 5 15"/>',
    chev='<path d="M7.5 5l5 5-5 5"/>',
    chevd='<path d="M5 7.5l5 5 5-5"/>',
    term='<rect x="2.5" y="3.5" width="15" height="13" rx="2.5"/><path d="M6 8l2.5 2L6 12M10.5 12.5H14"/>',
    chat='<path d="M3.5 4.5h13v9h-7l-3.5 3v-3h-2.5z"/>',
    folder='<path d="M2.5 6V15a1.5 1.5 0 0 0 1.5 1.5h12A1.5 1.5 0 0 0 17.5 15V8A1.5 1.5 0 0 0 16 6.5H10L8.5 4H4A1.5 1.5 0 0 0 2.5 5.5"/>',
    diff='<path d="M10 3v6M7 6h6M7 14h6"/><rect x="3" y="1.5" width="14" height="17" rx="2.5"/>',
    copy='<rect x="7" y="7" width="10" height="10" rx="2"/><path d="M13 7V4.5A1.5 1.5 0 0 0 11.5 3H4.5A1.5 1.5 0 0 0 3 4.5v7A1.5 1.5 0 0 0 4.5 13H7"/>',
    check='<path d="M4.5 10.5l3.5 3.5 7.5-8"/>',
    edit='<path d="M13.5 3.5l3 3L7 16H4v-3z"/>',
    bash='<rect x="2.5" y="3.5" width="15" height="13" rx="2.5"/><path d="M6 8l2.5 2L6 12"/>',
    read='<path d="M4 3.5h8l4 4v9H4z"/><path d="M12 3.5v4h4"/>',
    photo='<rect x="2.5" y="4" width="15" height="12" rx="2"/><circle cx="7.5" cy="8.5" r="1.5"/><path d="M17.5 13l-4-4-7 7"/>',
    warn='<path d="M10 3 2.5 16.5h15z"/><path d="M10 8v4M10 14.2v.1"/>',
    hand='<path d="M7 10V4.5a1.2 1.2 0 0 1 2.4 0V9M9.4 9V3.5a1.2 1.2 0 0 1 2.4 0V9M11.8 9V4.5a1.2 1.2 0 0 1 2.4 0V11c0 3.5-2 6-5 6S4 15.5 3.5 13l-1-3a1.2 1.2 0 0 1 2.2-.9L7 12"/>',
)

def hot(href, inner, style="", label=None):
    al = f' aria-label="{label}"' if label else ""
    return f'<a class="hot" href="{href}"{al} style="{style}">{inner}</a>'

def box(inner, style=""):
    return f'<div style="{style}">{inner}</div>'

def maybe(href, inner, style, label=None):
    return hot(href, inner, style, label) if href else box(inner, style)

def ring(pct, href=None, size=40):
    color = C["bl"] if pct >= 95 else C["wk"] if pct >= 80 else C["ac"]
    r = 16.5
    circ = 2 * 3.14159 * r
    s = (f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 40 40" style="position:absolute;left:0;top:0">'
         f'<circle cx="20" cy="20" r="{r}" fill="none" stroke="{C["bd"]}" stroke-width="3"></circle>'
         f'<circle cx="20" cy="20" r="{r}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" '
         f'stroke-dasharray="{circ * pct / 100:.1f} {circ:.1f}" transform="rotate(-90 20 20)"></circle></svg>'
         f'<span style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:12.5px;font-weight:600;font-variant-numeric:tabular-nums;color:{C["fg"]}">{pct}</span>')
    return maybe(href, s, f"position:relative;display:block;width:{size}px;height:{size}px;flex:none", f"Context {pct} percent used")

def circle_btn(icon, href=None, label="", extra=""):
    st = (f"width:40px;height:40px;border-radius:20px;border:1px solid {C['bd']};background:{C['raised']};"
          f"display:flex;align-items:center;justify-content:center;color:{C['fg']};flex:none;box-sizing:border-box;{extra}")
    return maybe(href, svg(I[icon]), st, label)

def header(title="Global time slider", path="~/workspace/…/webapp/dashboard", pct=52,
           more=None, ring_href=None, top=54):
    t = (f'<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:1px">'
         f'<div style="font-size:15.5px;font-weight:600;color:{C["fg"]};white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{title}</div>'
         f'<div style="font-size:12px;color:{C["mu"]};white-space:nowrap;overflow:hidden">{path}</div></div>')
    rg = ring(pct, ring_href) if pct is not None else ""
    return (f'<div style="display:flex;align-items:center;gap:8px;padding:{top}px 12px 10px;border-bottom:1px solid {C["bd"]}">'
            f'{circle_btn("back", None, "Back")}{t}{rg}{circle_btn("more", more, "More")}</div>')

def bubble(text):
    return (f'<div style="align-self:flex-end;max-width:82%;padding:10px 14px;border-radius:18px;font-size:15px;line-height:1.4;'
            f'background:rgba(150,178,215,0.16);border:1px solid rgba(150,178,215,0.25);color:{C["fg"]};white-space:pre-line">{text}</div>')

def answer(html):
    return f'<div style="font-size:15px;line-height:1.5;color:{C["fg"]}">{html}</div>'

def fold(text, href=None, open_=False, failed=None):
    rot = "transform:rotate(90deg);" if open_ else ""
    f = f' <span style="color:{C["bl"]}">({failed} failed)</span>' if failed else ""
    inner = (f'<span style="display:flex;{rot}color:{C["mu"]}">{svg(I["chev"], 13, 2)}</span>'
             f'<span style="font-size:13px;line-height:1.4;color:{C["mu"]}">{text[0]}{f}{text[1]}</span>')
    return maybe(href, inner, "display:flex;gap:6px;align-items:flex-start;min-height:22px",
                 "Hide the steps" if open_ else "Show the steps")

def step(icon, name, summary, err=False):
    return (f'<div style="display:flex;gap:8px;align-items:center;font-size:13px;min-height:24px">'
            f'<span style="color:{C["mu"]};display:flex">{svg(I[icon], 15)}</span>'
            f'<span style="font-weight:600;color:{C["bl"] if err else C["fg"]}">{name}</span>'
            f'<span style="color:{C["mu"]};white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{summary}</span></div>')

def steps(rows):
    return (f'<div style="border-left:1.5px solid {C["bd"]};padding-left:10px;display:flex;flex-direction:column;gap:4px">'
            + "".join(rows) + "</div>")

def working(t="0:17"):
    dots = "".join(f'<span style="width:5px;height:5px;border-radius:3px;background:{C["wk"]};opacity:{o}"></span>' for o in (1, .6, .3))
    return (f'<div style="display:flex;gap:8px;align-items:center;font-size:13px;color:{C["wk"]}">'
            f'<span style="display:flex;gap:3px">{dots}</span>'
            f'<span style="font-family:{MONO};font-size:12.5px;font-variant-numeric:tabular-nums">{t}</span><span>Working</span></div>')

def chip(model="Opus 5.5", effort="Medium", href=None, on=False):
    ring_ = f"outline:2px solid {C['ac']};outline-offset:2px;" if on else ""
    inner = (f'<span style="font-weight:500">{model}</span><span style="color:{C["mu"]}">· {effort}</span>'
             f'<span style="display:flex;color:{C["mu"]}">{svg(I["chevd"], 12, 2)}</span>')
    st = (f"display:flex;gap:5px;align-items:center;height:36px;padding:0 12px;border-radius:18px;border:1px solid {C['bd']};"
          f"font-size:13.5px;color:{C['fg']};white-space:nowrap;box-sizing:border-box;{ring_}")
    return maybe(href, inner, st, f"Model {model}, effort {effort}")

def thumb(i, x_href=None, show_x=False, progress=None, failed=False):
    grads = ["linear-gradient(135deg,#3d6b8f,#9cc3a1)", "linear-gradient(135deg,#c98b5a,#e9d39b)"]
    over = ""
    if progress is not None:
        over = (f'<span style="position:absolute;left:6px;right:6px;bottom:6px;height:4px;border-radius:2px;background:rgba(0,0,0,0.4)">'
                f'<span style="display:block;height:4px;border-radius:2px;width:{progress}%;background:{C["fg"]}"></span></span>')
    if failed:
        over = (f'<span style="position:absolute;inset:0;border-radius:12px;background:rgba(0,0,0,0.45);display:flex;align-items:center;'
                f'justify-content:center;color:{C["bl"]}">{svg(I["warn"], 20)}</span>')
    x = ""
    if x_href or show_x:
        x = maybe(x_href, svg(I["x"], 11, 2.4),
                  f"position:absolute;top:-6px;right:-6px;width:22px;height:22px;border-radius:11px;background:{C['fg']};color:{C['bg']};"
                  f"display:flex;align-items:center;justify-content:center", "Remove image")
    return f'<span style="position:relative;display:block;width:56px;height:56px;border-radius:12px;background:{grads[i % 2]};flex:none">{over}{x}</span>'

def composer(text="", placeholder="Message Global time slider", state="idle", thumbs=0, send_href=None, text_href=None,
             plus_href=None, plus_off=False, chip_href=None, x_href=None, show_x=False, progress=None, failed=False,
             chip_on=False, model="Opus 5.5", effort="Medium", show_chip=True, caret=False):
    att = ""
    if thumbs:
        att = (f'<div style="display:flex;gap:10px;padding:{ATT_INSET}px {ATT_INSET}px 10px">'
               + "".join(thumb(i, x_href, show_x, progress, failed) for i in range(thumbs)) + "</div>")
    cur = f'<span style="display:inline-block;width:2px;height:18px;background:{C["ac"]};vertical-align:-3px;margin-left:1px"></span>' if caret else ""
    txt = maybe(text_href, (text or f'<span style="color:{C["dim"]}">{placeholder}</span>') + cur,
                f"display:block;padding:4px 6px 10px;font-size:15.5px;line-height:1.35;color:{C['fg']};min-height:24px", "Message")
    plus = circle_btn("plus", plus_href, "Attach images", "width:38px;height:38px;" + ("opacity:0.4;" if plus_off else ""))
    ch = chip(model, effort, chip_href, chip_on) if show_chip else ""
    if state == "working":
        sb = maybe(send_href, f'<span style="width:13px;height:13px;border-radius:3px;background:{C["bl"]}"></span>',
                   f"margin-left:auto;width:{SEND}px;height:{SEND}px;border-radius:{SEND // 2}px;border:1px solid {C['bd']};display:flex;align-items:center;justify-content:center;box-sizing:border-box",
                   "Stop")
    elif state == "sending":
        sb = box(f'<span style="width:16px;height:16px;border-radius:8px;border:2px solid {C["acfg"]};border-right-color:transparent;box-sizing:border-box"></span>',
                 f"margin-left:auto;width:{SEND}px;height:{SEND}px;border-radius:{SEND // 2}px;background:{C['ac']};display:flex;align-items:center;justify-content:center")
    else:
        enabled = bool(text or thumbs)
        st = (f"margin-left:auto;width:{SEND}px;height:{SEND}px;border-radius:{SEND // 2}px;background:{C['ac']};color:{C['acfg']};display:flex;"
              f"align-items:center;justify-content:center;{'' if enabled else 'opacity:0.4;'}")
        sb = maybe(send_href if enabled else None, svg(I["up"], 18, 2.2), st, "Send")
    return (f'<div style="margin:0 10px 30px;border:1px solid {C["bd"]};border-radius:{R_CARD}px;background:{C["raised"]};padding:{PAD}px">'
            f'{att}{txt}<div style="display:flex;align-items:center;gap:{GAP}px">{plus}{ch}{sb}</div></div>')

def toast(title, body="", href=None):
    b = f'<div style="font-size:13px;color:{C["mu"]};margin-top:2px">{body}</div>' if body else ""
    st = (f"position:absolute;left:16px;right:16px;top:112px;z-index:3;display:block;background:{C['pop']};border:1px solid {C['bd']};"
          f"border-radius:16px;padding:12px 14px;box-shadow:0 12px 30px rgba(0,0,0,0.35)")
    return maybe(href, f'<div style="font-size:14.5px;font-weight:600;color:{C["fg"]}">{title}</div>{b}', st, "Dismiss")

def scrim(href):
    return hot(href, "", f"position:absolute;inset:0;z-index:1;background:{C['scrim']};display:block", "Close")

def menu(sections, pos, width=262, foot=None):
    out = []
    for i, sec in enumerate(sections):
        sep = f"border-top:6px solid {C['bd']};" if i else ""
        rows = []
        for j, it in enumerate(sec):
            top = f"border-top:1px solid {C['bd']};" if j else ""
            if it.get("cap"):
                rows.append(f'<div style="padding:10px 14px 4px;font-size:12.5px;color:{C["mu"]}">{it["cap"]}</div>')
                continue
            off = it.get("off")
            col = C["dim"] if off else (C["bl"] if it.get("red") else C["fg"])
            ic = f'<span style="display:flex;color:{C["dim"] if off else C["mu"]}">{svg(I[it["icon"]], 17)}</span>' if it.get("icon") else ""
            ck = f'<span style="margin-left:auto;display:flex;color:{C["ac"]}">{svg(I["check"], 16, 2.2)}</span>' if it.get("on") else ""
            sub = f'<div style="font-size:12.5px;color:{C["mu"]};overflow-wrap:anywhere;line-height:1.35;margin-top:2px">{it["sub"]}</div>' if it.get("sub") else ""
            inner = f'{ic}<span style="flex:1;min-width:0"><span style="display:block">{it["t"]}</span>{sub}</span>{ck}'
            st = f"{top}display:flex;align-items:center;gap:10px;padding:11px 14px;min-height:44px;box-sizing:border-box;font-size:15px;color:{col}"
            rows.append(maybe(None if off else it.get("href"), inner, st))
        out.append(f'<div style="{sep}">' + "".join(rows) + "</div>")
    f = f'<div style="padding:9px 14px 11px;font-size:12.5px;line-height:1.35;color:{C["mu"]};border-top:1px solid {C["bd"]}">{foot}</div>' if foot else ""
    return (f'<div style="position:absolute;{pos};z-index:2;width:{width}px;background:{C["pop"]};border:1px solid {C["bd"]};'
            f'border-radius:16px;overflow:hidden;box-shadow:0 12px 30px rgba(0,0,0,0.35)">' + "".join(out) + f + "</div>")

def screen(title, head, body, comp, overlay=""):
    root = (f'<div style="width:{W}px;height:{H}px;position:relative;overflow:hidden;background:{C["bg"]};color:{C["fg"]};font-family:{FONT};'
            f'display:flex;flex-direction:column">{head}'
            f'<div style="flex:1;min-height:0;overflow:hidden;padding:14px 16px;display:flex;flex-direction:column;gap:12px">{body}</div>'
            f'{comp}{overlay}</div>')
    return root

Q = "Every chart on the dashboard now follows <b>one shared time range</b>. Tests pass (42/42). Want me to keep the range in the URL?"
ASK = bubble("Add a global time slider so every chart shares one range")
FOLD_T = ("Edited 2 files, ran 3 commands", " · 5m 18s")
def turn1(fold_href=None):
    return ASK + fold(FOLD_T, fold_href, failed=1) + answer(Q)
OPEN_STEPS = steps([step("read", "Read", "src/dashboard/Dashboard.tsx"), step("edit", "Edit", "src/dashboard/useTimeRange.ts"),
                    step("edit", "Edit", "src/dashboard/TimeSlider.tsx"), step("bash", "Bash", "npm run typecheck · exit 2", err=True),
                    step("bash", "Bash", "npm run typecheck"), step("bash", "Bash", "npm test")])
SENT_IMG = bubble("~/…/dashboard/.herdr-pocket/attachments/5f2c.jpg\n~/…/dashboard/.herdr-pocket/attachments/a91e.jpg\nThe chart overlaps here, see the photos")
SENT_TXT = bubble("Yes, put it in the URL")
RUN_IMG = steps([f'<div style="font-size:14px;color:{C["mu"]}">Looking at the two screenshots.</div>',
                 step("read", "Read", ".herdr-pocket/attachments/5f2c.jpg"), step("read", "Read", ".herdr-pocket/attachments/a91e.jpg")]) + working()

add = m.screen

LIVE = dict(more="#Chat-More", ring_href="#Chat-Context")
LIVE_COMP = dict(text_href="#Chat-Typing", plus_href="#Chat-Attach", chip_href="#Chat-ModelMenu")
LIVE_LINKS = [("context ring", "#Chat-Context"), ("•••", "#Chat-More"), ("message box", "#Chat-Typing"),
              ("+", "#Chat-Attach"), ("model chip", "#Chat-ModelMenu"), ("Back", None, "agent list, outside this mock")]

add("Chat", "Chat", screen("Chat", header(**LIVE), turn1("#Chat-FoldOpen"), composer(**LIVE_COMP)),
    [("fold row", "#Chat-FoldOpen")] + LIVE_LINKS)
add("Chat-FoldOpen", "Chat, steps open",
    screen("Chat, steps open", header(**LIVE), ASK + fold(FOLD_T, "#Chat", open_=True, failed=1) + OPEN_STEPS + answer(Q), composer(**LIVE_COMP)),
    [("fold row", "#Chat")] + LIVE_LINKS)
add("Chat-Typing", "Typing a message",
    screen("Typing a message", header(**LIVE), turn1(), composer(text="Yes, put it in the URL", caret=True, send_href="#Chat-SendingText",
                                                                 plus_href="#Chat-Attach", chip_href="#Chat-ModelMenu")),
    [("Send", "#Chat-SendingText"), ("context ring", "#Chat-Context"), ("•••", "#Chat-More"),
     ("+", "#Chat-Attach"), ("model chip", "#Chat-ModelMenu")])
add("Chat-SendingText", "Sending",
    screen("Sending", header(), turn1(), composer(text="Yes, put it in the URL", state="sending"),
           hot("#Chat-Working", "", "position:absolute;inset:0;z-index:4;display:block", "Continue when the message is sent")),
    [("message sent (by itself)", "#Chat-Working"), ("send fails (by itself)", None, "toast Not sent; the text stays in the box")])

INERT = header()
POP = (f'<div style="position:absolute;top:110px;right:60px;z-index:2;width:236px;background:{C["pop"]};border:1px solid {C["bd"]};'
       f'border-radius:16px;padding:14px 16px;box-shadow:0 12px 30px rgba(0,0,0,0.35)">'
       f'<div style="font-size:15px;font-weight:600;margin-bottom:6px">Context</div>'
       f'<div style="font-size:14px;font-variant-numeric:tabular-nums">104,922 of 200,000 tokens</div>'
       f'<div style="font-size:12.5px;color:{C["mu"]};margin-top:6px;line-height:1.35">Window assumed for Claude Code: the transcript does not record it.</div></div>')
add("Chat-Context", "Context popover", screen("Context popover", INERT, turn1(), composer(), scrim("#Chat") + POP),
    [("outside", "#Chat", "back")])

def model_secs(off, cur_href, other_href):
    return [[{"cap": "Model"}, {"t": "Opus 5.5", "on": True, "href": cur_href, "off": off},
             {"t": "Sonnet 5.5", "href": other_href, "off": off}, {"t": "Haiku 5.5", "href": other_href, "off": off}],
            [{"cap": "Effort"}, {"t": "Low", "href": other_href, "off": off}, {"t": "Medium", "on": True, "href": cur_href, "off": off},
             {"t": "High", "href": other_href, "off": off}, {"t": "Max", "href": other_href, "off": off}]]
FOOT = "Sends /model or /effort to the agent. Claude Code also keeps it as the default for new sessions."
add("Chat-ModelMenu", "Model menu",
    screen("Model menu", INERT, turn1(), composer(chip_on=True),
           scrim("#Chat") + menu(model_secs(False, "#Chat", "#Chat-Switched"), "left:12px;bottom:96px", foot=FOOT)),
    [("another model or effort", "#Chat-Switched"), ("the current one, or outside", "#Chat", "back")])
add("Chat-Switched", "Model switched",
    screen("Model switched", INERT, turn1() + f'<div style="align-self:center;font-size:12.5px;color:{C["mu"]};font-family:{MONO}">/model sonnet</div>',
           composer(model="Sonnet 5.5"), toast("Model set to Sonnet 5.5", "New Claude Code sessions start with it too.", "#Chat")),
    [("the toast (or after 4 s)", "#Chat", "back")])

def more(back):
    return [[{"t": "Copy folder path", "icon": "copy", "sub": "~/workspace/github.com/acme/webapp/dashboard", "href": "#Chat-Copied"}],
            [{"t": "Show terminal", "icon": "term", "href": "#Terminal"},
             {"t": "Files", "icon": "folder", "href": "#Files"}, {"t": "Changes", "icon": "diff", "href": "#Changes"}]]
MORE_LINKS = [("Copy folder path", "#Chat-Copied"), ("Show terminal", "#Terminal"), ("Files", "#Files"), ("Changes", "#Changes")]
add("Chat-More", "More menu", screen("More menu", INERT, turn1(), composer(), scrim("#Chat") + menu(more("#Chat"), "right:12px;top:104px")),
    MORE_LINKS + [("outside", "#Chat", "back")])
add("Chat-Copied", "Folder path copied",
    screen("Folder path copied", INERT, turn1(), composer(), toast("Copied", "~/workspace/github.com/acme/webapp/dashboard", "#Chat")),
    [("the toast (or after 4 s)", "#Chat", "back")])

GR = ["linear-gradient(135deg,#3d6b8f,#9cc3a1)", "linear-gradient(135deg,#c98b5a,#e9d39b)", "#2f3236", "#34373c", "#2a2d31", "#363a3f",
      "#2d3034", "#31343a", "#2b2e33", "#383b40"]
PICK = (scrim("#Chat") +
        f'<div style="position:absolute;left:0;right:0;bottom:0;top:120px;z-index:2;background:{C["pop"]};border-radius:18px 18px 0 0;'
        f'border-top:1px solid {C["bd"]};display:flex;flex-direction:column"><div style="display:flex;align-items:center;padding:6px 16px">'
        + hot("#Chat", "Cancel", f"font-size:15px;color:{C['ac']};min-height:44px;display:flex;align-items:center")
        + '<span style="flex:1;text-align:center;font-weight:600;font-size:15px">Photos</span>'
        + hot("#Chat-Attached", "Add (2)", f"font-size:15px;font-weight:600;color:{C['ac']};min-height:44px;display:flex;align-items:center")
        + '</div><div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2px;padding:0 2px">'
        + "".join(f'<span style="position:relative;display:block;aspect-ratio:1;background:{g}">'
                  + (f'<span style="position:absolute;right:6px;bottom:6px;width:22px;height:22px;border-radius:11px;background:{C["ac"]};color:{C["acfg"]};display:flex;align-items:center;justify-content:center">{svg(I["check"], 13, 2.6)}</span>' if k < 2 else "")
                  + "</span>" for k, g in enumerate(GR))
        + f'</div><div style="padding:12px 16px;font-size:12.5px;color:{C["mu"]}">The system photo picker. Images are scaled to 2048 px on the long side.</div></div>')
add("Chat-Attach", "Photo picker", screen("Photo picker", INERT, turn1(), composer(), PICK),
    [("Add", "#Chat-Attached"), ("Cancel, or outside", "#Chat", "back")])
IMG_TXT = "The chart overlaps here, see the photos"
add("Chat-Attached", "Images attached",
    screen("Images attached", INERT, turn1(), composer(text=IMG_TXT, thumbs=2, send_href="#Chat-Sending", x_href="#Chat")),
    [("Send", "#Chat-Sending"), ("× on an image", "#Chat")])
add("Chat-Sending", "Uploading images",
    screen("Uploading images", INERT, turn1(), composer(text=IMG_TXT, thumbs=2, state="sending", progress=60),
           hot("#Chat-WorkingImages", "", "position:absolute;inset:0;z-index:4;display:block", "Continue when the upload finishes")),
    [("upload done (by itself)", "#Chat-WorkingImages"), ("upload fails (by itself)", None, "Upload failed")])
add("Chat-UploadFailed", "Upload failed",
    screen("Upload failed", INERT, turn1(), composer(text=IMG_TXT, thumbs=2, send_href="#Chat-Sending", failed=True, x_href="#Chat"),
           toast("Not sent", "An image could not be written to the Mac. Your text and images are still in the box.")),
    [("Send again", "#Chat-Sending"), ("× on an image", "#Chat")])

WLIVE = dict(more="#Chat-MoreBusy", ring_href="#Chat-ContextBusy", pct=56)
WCOMP = dict(state="working", send_href="#Chat", chip_href="#Chat-ModelMenuBusy", plus_off=True)
W_LINKS = [("Stop", "#Chat"), ("model chip", "#Chat-ModelMenuBusy"), ("context ring", "#Chat-ContextBusy"),
           ("•••", "#Chat-MoreBusy"), ("the agent asks a question (by itself)", "#Chat-Blocked"),
           ("the turn ends (by itself)", None, "Chat with the new answer")]
ASKS = hot("#Chat-Blocked", "the agent asks", f"align-self:flex-start;font-size:12.5px;color:{C['ac']};min-height:24px")
add("Chat-Working", "Chat, agent working",
    screen("Chat, agent working", header(**WLIVE), answer(Q) + SENT_TXT + steps([step("edit", "Edit", "src/dashboard/useTimeRange.ts")]) + working() + ASKS,
           composer(**WCOMP)), W_LINKS)
add("Chat-WorkingImages", "Working on the images",
    screen("Working on the images", header(**WLIVE), answer(Q) + SENT_IMG + RUN_IMG + ASKS, composer(**WCOMP)), W_LINKS)
WINERT = header(pct=56)
add("Chat-ModelMenuBusy", "Model menu while working",
    screen("Model menu while working", WINERT, answer(Q) + SENT_TXT + working(), composer(state="working", chip_on=True, plus_off=True),
           scrim("#Chat-Working") + menu(model_secs(True, None, None), "left:12px;bottom:96px", foot="Available when the agent stops working.")),
    [("outside", "#Chat-Working", "back")])
add("Chat-ContextBusy", "Context popover while working",
    screen("Context popover while working", WINERT, answer(Q) + SENT_TXT + working(), composer(state="working", plus_off=True),
           scrim("#Chat-Working") + POP.replace("104,922", "112,480")),
    [("outside", "#Chat-Working", "back")])
add("Chat-MoreBusy", "More menu while working",
    screen("More menu while working", WINERT, answer(Q) + SENT_TXT + working(), composer(state="working", plus_off=True),
           scrim("#Chat-Working") + menu(more("#Chat-Working"), "right:12px;top:104px")),
    MORE_LINKS + [("outside", "#Chat-Working", "back")])

OPTS = [("1", "Yes", "#Chat-Working"), ("2", "Yes, and don’t ask again for npm test", "#Chat-Working"), ("3", "No, and tell Claude what to do", "#Chat")]
def card(live=True):
    return (f'<div style="border:1px solid rgba(240,112,95,0.45);background:rgba(240,112,95,0.08);border-radius:16px;padding:12px 14px;display:flex;flex-direction:column;gap:8px">'
            f'<div style="display:flex;gap:8px;align-items:center;font-size:14.5px;font-weight:600;color:{C["fg"]}"><span style="display:flex;color:{C["bl"]}">{svg(I["hand"], 17)}</span>Run npm test?</div>'
            + "".join(maybe(h if live else None, f'<span style="font-family:{MONO};font-size:13px;font-weight:600;color:{C["mu"]};width:16px">{k}</span><span style="font-size:14.5px">{t}</span>',
                            f"display:flex;gap:10px;align-items:center;min-height:44px;padding:0 10px;border-radius:12px;background:{C['raised']}")
                      for k, t, h in OPTS)
            + f'<div style="font-size:13px;color:{C["mu"]}">Open Terminal to answer it, or send a reply below.</div></div>')
add("Chat-Blocked", "The agent asks",
    screen("The agent asks", header(more="#Chat-More", ring_href="#Chat-Context", pct=57),
           answer(Q) + SENT_TXT + steps([step("edit", "Edit", "src/dashboard/useTimeRange.ts")]) + card(),
           composer(placeholder="Reply to Global time slider", text_href="#Chat-Typing", chip_href="#Chat-ModelMenu", plus_href="#Chat-Attach")),
    [("1 Yes / 2 Yes, and don’t ask again", "#Chat-Working"), ("3 No", "#Chat"), ("context ring", "#Chat-Context"),
     ("•••", "#Chat-More"), ("message box", "#Chat-Typing"), ("+", "#Chat-Attach"), ("model chip", "#Chat-ModelMenu")])

add("Chat-New", "New session, no reply yet",
    screen("New session, no reply yet", header(title="New agent", path="~/workspace/github.com/acme/webapp", pct=None, more="#Chat-More"),
           f'<div style="flex:1;display:flex;align-items:center;justify-content:center;text-align:center;font-size:14px;color:{C["mu"]};padding:0 24px">'
           f'Claude Code is ready in webapp. Send a message to start.</div>',
           composer(placeholder="Message New agent", show_chip=False, text_href="#Chat-Typing", plus_href="#Chat-Attach")),
    [("message box", "#Chat-Typing"), ("+", "#Chat-Attach"), ("•••", "#Chat-More"),
     ("the first reply arrives (by itself)", None, "chip and ring appear")])

TERM_LINES = ["$ npm run typecheck", "", "> webapp@1.4.0 typecheck", "> tsc --noEmit", "",
              "src/dashboard/useTimeRange.ts:41:9", "  error TS2322: Type 'string' is not", "  assignable to type 'Range'.", "",
              "✻ Fixing the type of range…", "", "❯ "]
TERM = f'<div style="font-family:{MONO};font-size:12.5px;line-height:1.5;color:#d2d4d9;white-space:pre">' + "\n".join(TERM_LINES) + "</div>"
KEYS = (f'<div style="display:flex;gap:6px;padding:8px 10px 30px;border-top:1px solid {C["bd"]}">'
        + "".join(f'<span style="flex:1;height:36px;border-radius:9px;background:{C["raised"]};display:flex;align-items:center;justify-content:center;font-family:{MONO};font-size:13px;color:{C["fg"]}">{k}</span>'
                  for k in ["esc", "tab", "^C", "|", "~", "/", "-"]) + "</div>")
add("Terminal", "Terminal", screen("Terminal", header(more="#Terminal-Menu", pct=None), TERM, KEYS),
    [("•••", "#Terminal-Menu"), ("keys and typing", None, "go to the terminal; the screen stays")])
TMENU = [[{"t": "Show chat", "icon": "chat", "href": "#Chat"}],
         [{"t": "Files", "icon": "folder", "href": "#Files"}, {"t": "Changes", "icon": "diff", "href": "#Changes"}],
         [{"t": "Fit to phone"}, {"t": "Reset zoom"}],
         [{"t": "Interrupt"}, {"t": "Reload screen"}, {"t": "Copy address (t14)", "icon": "copy"}],
         [{"t": "Kill terminal", "red": True}]]
add("Terminal-Menu", "Terminal menu",
    screen("Terminal menu", header(pct=None), TERM, KEYS, scrim("#Terminal") + menu(TMENU, "right:12px;top:104px")),
    [("Show chat", "#Chat"), ("Files", "#Files"), ("Changes", "#Changes"), ("outside", "#Terminal", "back"),
     ("the other items", None, "existing actions, unchanged")])

def sheet(title, rows, note):
    body = "".join(f'<div style="display:flex;gap:10px;align-items:center;min-height:44px;border-bottom:1px solid {C["bd"]};font-size:15px">'
                   f'<span style="display:flex;color:{C["mu"]}">{svg(I[ic], 17)}</span>{t}<span style="margin-left:auto;font-size:13px;color:{C["mu"]}">{m}</span></div>'
                   for ic, t, m in rows)
    return (f'<div style="position:absolute;left:0;right:0;bottom:0;top:60px;z-index:2;background:{C["bg"]};border-radius:18px 18px 0 0;'
            f'border-top:1px solid {C["bd"]};padding:0 16px;display:flex;flex-direction:column">'
            f'<div style="display:flex;align-items:center;min-height:56px"><span style="font-weight:600;font-size:16px">{title}</span>'
            + hot("#Chat", "Done", f"margin-left:auto;font-size:15px;font-weight:600;color:{C['ac']};min-height:44px;display:flex;align-items:center")
            + f'</div>{body}<div style="margin-top:16px;font-size:12.5px;color:{C["mu"]}">{note}</div></div>')
NOTE = "Placeholder for the existing sheet, which this design does not change; its rows here are sample content."
add("Files", "Files sheet", screen("Files sheet", INERT, turn1(), composer(), scrim("#Chat") + sheet("dashboard",
    [("folder", "src", ""), ("folder", "tests", ""), ("read", "package.json", "1.2 KB"), ("read", "README.md", "3.4 KB"), ("photo", "screenshot.png", "412 KB")], NOTE)),
    [("Done, or outside", "#Chat", "back")])
add("Changes", "Changes sheet", screen("Changes sheet", INERT, turn1(), composer(), scrim("#Chat") + sheet("Changes · dashboard",
    [("edit", "src/dashboard/useTimeRange.ts", "+38 −4"), ("edit", "src/dashboard/TimeSlider.tsx", "+61"), ("edit", "src/dashboard/Dashboard.tsx", "+3 −9")], NOTE)),
    [("Done, or outside", "#Chat", "back")])

def label(t):
    return f'<div style="font-size:13px;color:{C["mu"]};margin-bottom:8px">{t}</div>'
def cell(t, inner, w=CW):
    return f'<div style="width:{w}px;flex:none">{label(t)}<div style="background:{C["bg"]};border:1px solid {C["bd"]};border-radius:16px;padding:12px 0 0;position:relative;overflow:hidden">{inner}</div></div>'
def sheetpage(name, title, intro, groups, h):
    g = "".join(f'<div style="display:flex;flex-direction:column;gap:12px"><div style="font-size:17px;font-weight:600">{gt}</div>'
                f'<div style="display:flex;flex-wrap:wrap;gap:24px;align-items:flex-start">{"".join(cells)}</div></div>' for gt, cells in groups)
    root = (f'<div style="width:{PW}px;height:{h}px;box-sizing:border-box;background:{C["canvas"]};color:{C["fg"]};font-family:{FONT};padding:48px;'
            f'display:flex;flex-direction:column;gap:32px"><div><h1 style="margin:0;font-size:32px;letter-spacing:-0.02em">{title}</h1>'
            f'<p style="margin:8px 0 0;color:{C["mu"]};font-size:15px;max-width:70ch">{intro}</p></div>{g}</div>')
    m.sheet(name, title, root, h, "parts")
sheetpage("Parts-Composer", "Composer: states", "Every state of the message box. Send sits on the right and turns into Stop while the agent works.", [
    ("Text and send", [cell("Empty: Send is dimmed", composer()), cell("Typing: Send is live", composer(text="Keep the range in the URL", caret=True)),
                       cell("Sending: spinner, input locked", composer(text="Keep the range in the URL", state="sending"))]),
    ("Images", [cell("Two images attached; × removes one", composer(text="See the photos", thumbs=2, show_x=True)),
                cell("Uploading: progress on each image", composer(text="See the photos", thumbs=2, state="sending", progress=60)),
                cell("Upload failed: images marked, all kept", composer(text="See the photos", thumbs=2, failed=True, show_x=True))]),
    ("Agent state", [cell("Working: Stop replaces Send, + is off", composer(state="working", plus_off=True)),
                     cell("New session: no model yet, so no chip", composer(show_chip=False)),
                     cell("Codex: same chip, its menu is read-only", composer(model="gpt-6.2-sol"))]),
], 1180)
def hdr_cell(t, **k):
    return cell(t, header(top=4, **k))
sheetpage("Parts-Header", "Header and context ring", "The title row on the chat page. The folder keeps its start and its last two folders; whole folders drop from the middle.", [
    ("Folder path", [hdr_cell("Short path: shown whole", path="~/projects/webapp"),
                     hdr_cell("Long path: middle folders dropped", path="~/workspace/github.com/…/webapp/dashboard"),
                     hdr_cell("Very long: start and last folder", path="~/workspace/…/dashboard")]),
    ("Context ring", [hdr_cell("Under 80%: accent", pct=52), hdr_cell("80% and over: working colour", pct=86),
                      hdr_cell("95% and over: blocked colour", pct=97), hdr_cell("No reply yet: no ring", pct=None)]),
], 820)
def pad(inner):
    return f'<div style="padding:0 16px 14px;display:flex;flex-direction:column;gap:8px">{inner}</div>'
sheetpage("Parts-Turn", "Turn rows", "How a finished turn folds and opens, the row shown while the agent works, and the card shown when it asks.", [
    ("Fold row", [cell("All steps passed", pad(fold(("Edited 1 file, ran 2 commands", " · 1m 02s")))),
                  cell("A step failed: the count in the blocked colour", pad(fold(FOLD_T, failed=1))),
                  cell("Kinds in a fixed order: edited, ran, read, searched, other", pad(fold(("Edited 1 file, ran 4 commands, read 6 files, searched 2 times", " · 3m 40s"))))]),
    ("Opened steps and working", [cell("Tapping the fold row shows each step", pad(fold(FOLD_T, open_=True, failed=1) + OPEN_STEPS), 520),
                                  cell("Dots, timer and Working; the step is the line above", pad(working()))]),
    ("The agent asks", [cell("Existing card, unchanged: options answer it, or reply below", pad(card(live=False)), 520)]),
], 1260)
def menu_cell(t, secs, foot=None, h=420):
    return cell(t, f'<div style="position:relative;height:{h}px">' + menu(secs, "left:16px;top:4px", foot=foot) + "</div>")
sheetpage("Parts-Menus", "Menus", "The model menu from the chip, the ••• menu on the chat page, and the terminal page's menu.", [
    ("Model menu", [menu_cell("Agent idle: choices live", model_secs(False, None, None), FOOT, 520),
                    menu_cell("Agent working: greyed out", model_secs(True, None, None), "Available when the agent stops working.", 500),
                    menu_cell("Codex: read-only", [[{"cap": "Model"}, {"t": "gpt-6.2-sol", "on": True}], [{"cap": "Effort"}, {"t": "Medium", "on": True}]],
                              "Change the model in the terminal: Codex asks with its own picker.", 300)]),
    ("••• menus", [menu_cell("Chat page", [[dict(x, href=None) for x in s] for s in more(None)], None, 260),
                   menu_cell("Terminal page: the existing menu plus Show chat", [[dict(x, href=None) for x in s] for s in TMENU], None, 520)]),
], 1540)

RED, RED_BG = "#ff5fa2", "rgba(255,95,162,0.22)"
def tag(text, pos="left:0;top:-15px"):
    return (f'<span style="position:absolute;{pos};z-index:5;font-family:{MONO};font-size:9.5px;line-height:13px;white-space:nowrap;'
            f'background:{RED};color:#fff;padding:0 4px;border-radius:3px">{text}</span>')
def gap_bar(w, label=True):
    t = tag(str(w), "left:50%;top:-15px;transform:translateX(-50%)") if label else ""
    return f'<span style="position:relative;display:block;align-self:stretch;width:{w}px;flex:none;background:{RED_BG}">{t}</span>'
def tree(lines):
    return (f'<pre style="margin:0;font-family:{MONO};font-size:13px;line-height:1.7;color:{C["fg"]};white-space:pre;overflow:hidden">'
            + "\n".join(lines) + "</pre>")
def spec_page(name, title, intro, left, right, h):
    root = (f'<div style="width:{PW}px;height:{h}px;box-sizing:border-box;background:{C["canvas"]};color:{C["fg"]};font-family:{FONT};padding:48px;'
            f'display:flex;flex-direction:column;gap:28px"><div><h1 style="margin:0;font-size:32px;letter-spacing:-0.02em">{title}</h1>'
            f'<p style="margin:8px 0 0;color:{C["mu"]};font-size:15px;max-width:76ch">{intro}</p></div>'
            f'<div style="display:flex;flex-wrap:wrap;gap:40px 56px;align-items:flex-start">{left}<div style="flex:1 1 640px;min-width:0;display:flex;flex-direction:column;gap:20px">{"".join(right)}</div></div></div>')
    m.sheet(name, title, root, h, "spec")
def zoomed(inner, w):
    return f'<div style="flex:none;width:{w * 2}px"><div style="zoom:2;width:{w}px;padding-top:16px">{inner}</div></div>'
LEGEND = (f'<div style="display:flex;gap:16px;align-items:center;font-size:13px;color:{C["mu"]}">'
          f'<span style="display:flex;gap:6px;align-items:center"><span style="width:14px;height:14px;background:{RED_BG};border:1px solid {RED}"></span>padding and gaps</span>'
          f'<span style="display:flex;gap:6px;align-items:center"><span style="width:14px;height:14px;background:{RED};border-radius:3px"></span>size, radius</span>'
          f'<span>Drawn at 2×; numbers are points.</span></div>')

def thumb_spec(i):
    return f'<span style="position:relative;display:block">{thumb(i)}{tag(f"{THUMB}×{THUMB} r{R_THUMB}") if i == 0 else ""}</span>'
COMP_SPEC = (
    f'<div style="position:relative;width:320px;box-sizing:border-box;border:1px solid {C["bd"]};border-radius:{R_CARD}px;background:{C["raised"]};'
    f'padding:{PAD}px;box-shadow:inset 0 0 0 {PAD}px {RED_BG}">{tag(f"card · r{R_CARD} = padding {PAD} + button {BTN // 2}", "left:0;top:-15px")}'
    f'<div style="position:relative;display:flex;padding:{ATT_INSET}px {ATT_INSET}px 10px;box-shadow:inset 0 0 0 {ATT_INSET}px rgba(255,95,162,0.12)">'
    f'{thumb_spec(0)}{gap_bar(10, label=False)}{thumb_spec(1)}</div>'
    f'<div style="position:relative;padding:4px 6px 10px;font-size:15.5px;line-height:1.35;color:{C["fg"]};box-shadow:inset 0 0 0 4px rgba(255,95,162,0.12)">'
    f'See the photos{tag("text · padding 4 6 10", "right:0;top:2px")}</div>'
    f'<div style="display:flex;align-items:center">'
    f'<span style="position:relative;display:block">{circle_btn("plus", None, "Attach images", f"width:{BTN}px;height:{BTN}px")}{tag(f"{BTN}×{BTN} r{BTN // 2}", "left:0;top:-15px")}</span>'
    f'{gap_bar(GAP)}<span style="position:relative;display:block">{chip()}{tag(f"h{CHIP_H} r{CHIP_H // 2} · padding 0 12", "left:0;top:-15px")}</span>'
    f'<span style="flex:1;align-self:stretch;background:repeating-linear-gradient(90deg,transparent 0 6px,{RED_BG} 6px 8px)"></span>'
    f'<span style="position:relative;display:block;width:{SEND}px;height:{SEND}px;border-radius:{SEND // 2}px;background:{C["ac"]};color:{C["acfg"]};display:flex;align-items:center;justify-content:center">'
    f'{svg(I["up"], 18, 2.2)}{tag(f"{SEND}×{SEND}", "right:0;top:-15px")}</span></div></div>')
spec_page("Spec-Composer", "Spec: composer",
    "The parts of the message box, how each one lays out, and its sizes. The card's corner radius equals the inset plus the radius of what sits in the corner, so the curves run parallel.",
    zoomed(COMP_SPEC, 320),
    [LEGEND, tree([
        f"Composer card        vertical · padding {PAD} · radius {R_CARD} · fill width",
        f"├─ Attachments row   horizontal · gap 10 · padding {ATT_INSET} {ATT_INSET} 10 · hug",
        f"│  └─ Thumbnail ×n   {THUMB} × {THUMB} · radius {R_THUMB} = {R_CARD} − ({PAD} + {ATT_INSET})",
        "├─ Message text      padding 4 6 10 · 15.5 / 1.35 · fill width · 1–6 lines",
        f"└─ Controls row      horizontal · gap {GAP} · align center · fill width",
        f"   ├─ Attach +       {BTN} × {BTN} · circle, radius {BTN // 2} = {R_CARD} − {PAD}",
        f"   ├─ Model chip     height {CHIP_H} · padding 0 12 · pill · hug",
        "   ├─ (space)        fill: pushes Send to the right edge",
        f"   └─ Send / Stop    {SEND} × {SEND} · circle · radius {SEND // 2} = {R_CARD} − {PAD}"]),
     f'<div style="font-size:14px;line-height:1.55;color:{C["mu"]};max-width:60ch">Hit areas are 44 × 44 around the 38 pt circles. '
     f'The thumbnail row is inset {ATT_INSET} more so the thumbnails\' {R_THUMB} pt corners stay parallel to the card\'s {R_CARD} pt corner. '
     f'Before this sheet the card had radius 22 with 38 pt buttons in its corners, which left the gap at the corners wider than the 10 pt padding.</div>'],
    960)

HDR_SPEC = (f'<div style="position:relative">{header(top=12)}'
            f'{tag("padding 12 12 10 (54 on screen: status bar) · gap 8", "left:0;top:-15px")}'
            f'{tag("40×40 circle", "left:12px;top:56px")}{tag("ring 40 · stroke 3", "right:60px;top:56px")}</div>')
spec_page("Spec-Header", "Spec: header",
    "The title row of the chat page. Only the title block grows; the buttons and the ring keep their size.",
    zoomed(HDR_SPEC, W),
    [LEGEND, tree([
        "Header bar         horizontal · gap 8 · padding 54 12 10 · align center · rule 1 below",
        "├─ Back            40 × 40 · circle · 1 px border",
        "├─ Title block     vertical · gap 1 · fill · clips",
        "│  ├─ Title        15.5 semibold · 1 line · ellipsis",
        "│  └─ Folder       12 · 1 line · drops whole folders from the middle",
        "├─ Context ring    40 × 40 · stroke 3 · number 12.5 semibold, tabular digits",
        "└─ More •••        40 × 40 · circle"])],
    580)

MENU_SPEC = (f'<div style="position:relative;height:450px">'
             + menu(model_secs(False, None, None), "left:0;top:16px", foot=FOOT)
             + tag("width 262 · r16 · clips", "left:0;top:0") + tag("row: padding 11 14 · gap 10 · min 44", "left:120px;top:66px")
             + tag("section rule 6", "left:150px;top:184px") + "</div>")
spec_page("Spec-Menus", "Spec: menus and popovers",
    "Menus, the context popover and toasts share one surface: popover colour, 1 pt border, radius 16, the same shadow. Rows inside never round their corners; the menu clips them.",
    zoomed(MENU_SPEC, 270),
    [LEGEND, tree([
        "Menu               vertical · width 262 · radius 16 · clips · shadow 0 12 30 / 35 %",
        "├─ Section         vertical · 6 pt rule above (not the first)",
        "│  ├─ Caption      padding 10 14 4 · 12.5 muted",
        "│  └─ Row          horizontal · gap 10 · padding 11 14 · min height 44 · 1 pt rule above",
        "│     ├─ Icon      17",
        "│     ├─ Label     15 · fill · sub-line 12.5 muted",
        "│     └─ Check     16 · accent · pushed right",
        "└─ Footnote        padding 9 14 11 · 12.5 muted · 1 pt rule above",
        "",
        "Context popover    width 236 · padding 14 16 · radius 16",
        "Toast              left and right 16 · padding 12 14 · radius 16 · top 112",
        "Sheet              top corners 18 · padding 0 16 · title row 56"])],
    1480)

def swatch(name, hexv, use):
    return (f'<div style="display:flex;gap:12px;align-items:center;min-height:36px"><span style="width:36px;height:36px;border-radius:8px;background:{hexv};border:1px solid {C["bd"]};flex:none"></span>'
            f'<span style="width:110px;font-weight:600">{name}</span><span style="width:190px;font-family:{MONO};font-size:13px;color:{C["mu"]}">{hexv}</span>'
            f'<span style="color:{C["mu"]};font-size:14px">{use}</span></div>')
COLORS = [("background", C["bg"], "screens"), ("raised", C["raised"], "composer card, buttons"), ("popover", C["pop"], "menus, popovers, toasts"),
          ("border", C["bd"], "1 pt edges and rules"), ("foreground", C["fg"], "text"), ("muted", C["mu"], "secondary text; 4.5:1 or more"),
          ("dim", C["dim"], "placeholder only"), ("accent", C["ac"], "Send, links, ring under 80 %, checks"),
          ("working", C["wk"], "working row, ring from 80 %"), ("blocked", C["bl"], "failures, Stop, ring from 95 %")]
TYPE = [("Title", "15.5 semibold"), ("Body and messages", "15 / 1.5"), ("Composer text", "15.5 / 1.35"), ("Menu rows", "15"),
        ("Fold row, steps", "13"), ("Captions, footnotes", "12.5"), ("Folder path", "12"), ("Timer, terminal", "12.5 mono, tabular")]
SPACE = [("4", "text padding top"), ("8", "header gap, controls gap"), ("10", "card padding, menu icon gap"), ("12", "header sides, toast"),
         ("14", "menu rows, popover sides"), ("16", "screen sides, toast inset"), ("17", "thumbnail inset from the card edge")]
RADII = [("12", "thumbnails, terminal keys"), ("16", "menus, popovers, toasts, cards"), ("18", "sheets' top corners, user bubble, chip (pill)"),
         (str(R_CARD), "composer card (concentric with its 38 pt circles)"), ("circle", "buttons, ring")]
def kv(rows, w=120):
    return "".join(f'<div style="display:flex;gap:12px;min-height:28px;font-size:14px"><span style="width:{w}px;font-family:{MONO};color:{C["fg"]}">{a}</span>'
                   f'<span style="color:{C["mu"]}">{b}</span></div>' for a, b in rows)
spec_page("Spec-Tokens", "Spec: tokens",
    "The values every screen uses. Colours are the app's Graphite theme (HerdrTheme.graphite); the light theme maps the same names to Paper.",
    f'<div style="flex:none;width:560px;display:flex;flex-direction:column;gap:6px"><div style="font-size:17px;font-weight:600;margin-bottom:6px">Colour</div>{"".join(swatch(*c) for c in COLORS)}</div>',
    [f'<div style="font-size:17px;font-weight:600">Type</div>{kv(TYPE, 200)}',
     f'<div style="font-size:17px;font-weight:600">Spacing</div>{kv(SPACE, 60)}',
     f'<div style="font-size:17px;font-weight:600">Radius</div>{kv(RADII, 60)}'],
    1780)
m.build([
    ("Reading and the header", [
        ["Chat",     "Chat-FoldOpen"],
        ["Chat-New", "Chat-Context"],
        [None,       "Chat-ModelMenu", "Chat-Switched"],
    ]),
    ("Sending a message", [
        ["Chat-Typing", "Chat-SendingText", "Chat-Working",       "Chat-Blocked"],
        [None,          None,               "Chat-ModelMenuBusy"],
        [None,          None,               "Chat-ContextBusy"],
        [None,          None,               "Chat-MoreBusy"],
    ]),
    ("Attaching images", [
        ["Chat-Attach", "Chat-Attached", "Chat-Sending",      "Chat-WorkingImages"],
        [None,          None,            "Chat-UploadFailed"],
    ]),
    ("More menu and terminal", [
        ["Chat-More", "Chat-Copied"],
        [None,        "Files"],
        [None,        "Changes"],
        [None,        "Terminal", "Terminal-Menu"],
    ]),
], __file__)
