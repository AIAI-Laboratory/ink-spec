"""Ánh xạ tên font nhúng trong PDF gốc (vd. 'AAAAAB+TimesNewRomanPS-BoldMT') sang một
chồng font CSS: tên gốc trước, sau đó font cùng metric có sẵn, cuối cùng là họ chung đúng loại.
SVG trích từ PDF thường ghi fallback 'sans-serif' cho cả font serif; điều đó làm sai dáng chữ so với bản in."""
import re

SERIF_TNR = ["Times New Roman", "Times", "Liberation Serif", "Nimbus Roman", "TeX Gyre Termes"]
SANS_ARIAL = ["Arial", "Helvetica", "Liberation Sans", "Nimbus Sans", "TeX Gyre Heros"]
CM = ["CMU Serif", "Latin Modern Roman", "LM Roman 10", "Computer Modern"]
CM_MATH = ["Latin Modern Math", "STIX Two Math", "STIXGeneral", "DejaVu Math TeX Gyre"]
MONO = ["Courier New", "Courier", "Liberation Mono", "Nimbus Mono PS", "DejaVu Sans Mono"]

RULES = [  # (regex on squashed lowercase name, substitutes, generic)
    (r'cmsy|cmex|msbm|msam|eufm|rsfs|stixsiz|stixnonuni|mathsymbol|cmbsy', CM_MATH, 'serif'),
    (r'cambriamath|cambria(?=math)', ["Cambria Math", "Cambria", "Caladea", "STIX Two Math", "STIXGeneral"], 'serif'),
    (r'cambria', ["Cambria", "Caladea"], 'serif'),
    (r'calibri', ["Calibri", "Carlito"], 'sans-serif'),
    (r'computermodern|^cmu|^cm[a-z]*\d|^cm(r|mi|bx|ti|ss|csc|sl|b)\b|lmroman|latinmodern|^sf(rm|bx|ti|ss)|^ec(rm|bx)', CM, 'serif'),
    (r'^cmtt|lmmono|sftt', ["CMU Typewriter Text", "Latin Modern Mono"] + MONO, 'monospace'),
    (r'courier|mono|consolas|menlo|monaco|inconsolata|typewriter|anonymouspro|sourcecode|firacode|jetbrains', MONO, 'monospace'),
    (r'aakar|stix|times|tinos|termes|nimbusrom|nimbusroman|^roman|txfonts|newtx|ptmr|utm', SERIF_TNR, 'serif'),
    (r'palatino|pagella|p052|palladio|ppl', ["Palatino", "Palatino Linotype", "TeX Gyre Pagella", "P052"], 'serif'),
    (r'bookman', ["Bookman Old Style", "URW Bookman", "TeX Gyre Bonum"], 'serif'),
    (r'schoolbook|century(?!gothic)|c059', ["Century Schoolbook", "C059", "TeX Gyre Schola"], 'serif'),
    (r'charter', ["Charter", "Bitstream Charter"], 'serif'),
    (r'utopia', ["Utopia"], 'serif'),
    (r'georgia|garamond|minion|libertine|baskerville|didot|bodoni|cochin|caslon|sabon|lora|merriweather|serif', ["Georgia"] + SERIF_TNR, 'serif'),
    (r'verdana', ["Verdana", "DejaVu Sans"], 'sans-serif'),
    (r'centurygothic|avantgarde|adventor|urwgothic', ["Century Gothic", "URW Gothic", "TeX Gyre Adventor"], 'sans-serif'),
    (r'comic', ["Comic Sans MS", "Comic Neue"], 'sans-serif'),
    (r'symbol', ["Symbol", "Standard Symbols PS", "Standard Symbols L"], 'serif'),
    (r'dingbat|zapf|wingding', ["Wingdings", "D050000L", "Dingbats"], 'sans-serif'),
    (r'simsun|songti|zhongsong|fangsong|kaiti|mincho', ["SimSun", "Songti SC", "Noto Serif CJK SC"], 'serif'),
    (r'dengxian|yahei|simhei|pingfang|heiti|yuanti|malgun|gothic|hiragino|notosanscjk', ["Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC"], 'sans-serif'),
    (r'constantia|euler', ["Constantia", "Georgia"] + SERIF_TNR, 'serif'),
    (r'lato', ["Lato"], 'sans-serif'),
    (r'roboto', ["Roboto", "Liberation Sans"], 'sans-serif'),
    (r'inter', ["Inter"], 'sans-serif'),
    (r'firasans', ["Fira Sans"], 'sans-serif'),
    (r'montserrat', ["Montserrat"], 'sans-serif'),
    (r'dmsans', ["DM Sans"], 'sans-serif'),
    (r'poppins', ["Poppins"], 'sans-serif'),
    (r'dejavusans', ["DejaVu Sans"], 'sans-serif'),
    (r'dejavuserif', ["DejaVu Serif"], 'serif'),
    (r'arial|helvetica|arimo|liberationsans|nimbussans|heros', SANS_ARIAL, 'sans-serif'),
    (r'.', SANS_ARIAL, 'sans-serif'),   # sans khác (Optima, Segoe, Roboto, Google Sans...)
]
GENERIC = {'serif', 'sans-serif', 'monospace', 'cursive', 'fantasy', 'system-ui'}


def clean(name):
    name = name.strip().strip('\'"')
    return re.sub(r'^[A-Z]{6}\+', '', name)


def family_core(name):
    """'TimesNewRomanPS-BoldItalicMT' -> 'TimesNewRomanPS' ; giữ tên chính, bỏ hậu tố kiểu chữ."""
    core = re.split(r'[-,]', name)[0]
    core = re.sub(r'(PS|MT|PSMT|Std|Pro|LT)$', '', core)
    return core


def decamel(core):
    """'AnonymousPro' -> 'Anonymous Pro', 'GoogleSans18pt' -> 'Google Sans', 'TimesNewRoman' -> 'Times New Roman'."""
    core = re.sub(r'\d+pt$|\d+$', '', core)
    return re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', core).strip()


def font_stack(orig):
    fams = [f.strip().strip('\'"') for f in orig.split(',') if f.strip()]
    names = [clean(f) for f in fams if f.strip('\'"').lower() not in GENERIC]
    primary = names[0] if names else 'sans-serif'
    key = re.sub(r'[^a-z0-9]', '', primary.lower())
    for pat, subs, generic in RULES:
        if re.search(pat, key):
            break
    out = []
    base = re.sub(r'\d+$', '', primary.split('-')[0])
    core = re.sub(r'(PSMT|PS|MT|LT|Std)$', '', base)
    extra = [core] if core and core != primary and len(core) > 2 else []
    spaced = decamel(core or primary)
    if spaced and spaced not in extra and spaced != primary and ' ' in spaced:
        extra.append(spaced)
    for n in names[:1] + extra + names[1:] + subs:
        if n and n not in out:
            out.append(n)
    q = [f"'{n}'" if (' ' in n or not re.match(r'^[A-Za-z][\w-]*$', n)) else n for n in out]
    return ', '.join(q + [generic])
