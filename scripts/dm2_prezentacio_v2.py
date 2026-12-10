import copy
import sys

# A szerző által kézzel módosított DM II. diasor (v1) átalakítása v2-vé: 4. dia táblázata és jegyzete,
# 5. dia (fuzzy nélkül), 6. dia (agentek egy-egy mondatban), 7. dia (két várt eredmény doboz).
# Használat: python3 scripts/dm2_prezentacio_v2.py <bemenet.pptx> <kimenet.pptx>
from pptx import Presentation
from pptx.util import Emu, Pt

be, ki = sys.argv[1], sys.argv[2]
p = Presentation(be)
sl = {i + 1: s for i, s in enumerate(p.slides)}

def shape(s, name, nth=0):
    return [x for x in s.shapes if x.name == name][nth]

def set_cell(cell, text):
    para = cell.text_frame.paragraphs[0]
    runs = para.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    for extra in cell.text_frame.paragraphs[1:]:
        extra._p.getparent().remove(extra._p)

def rebuild(tf, paras):
    """paras: [(space_after_pt, [(szöveg, minta_run, méret_pt vagy None), ...]), ...]"""
    tmpl_p = copy.deepcopy(tf.paragraphs[0]._p)
    for r in list(tmpl_p):
        if r.tag.endswith('}r') or r.tag.endswith('}br') or r.tag.endswith('}endParaRPr'):
            tmpl_p.remove(r)
    txBody = tf._txBody
    for para in tf.paragraphs:
        txBody.remove(para._p)
    for space, runs in paras:
        np_ = copy.deepcopy(tmpl_p)
        txBody.append(np_)
        for text, minta, meret in runs:
            r = copy.deepcopy(minta)
            np_.append(r)
        para = tf.paragraphs[-1]
        for (text, _, meret), run in zip(runs, para.runs):
            run.text = text
            if meret:
                run.font.size = Pt(meret)
        para.space_after = Pt(space) if space is not None else None

def rogzit(tb, doboz, fent=91440):
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE
    tb.top = Emu(doboz.top + fent)
    tb.height = Emu(doboz.height - 2 * fent)
    tb.text_frame.auto_size = MSO_AUTO_SIZE.NONE
    tb.text_frame.vertical_anchor = MSO_ANCHOR.TOP


def run_minta(tf, bold):
    for para in tf.paragraphs:
        for r in para.runs:
            if bool(r.font.bold) == bold:
                return copy.deepcopy(r._r)
    raise ValueError

# ---------- 4. dia: táblázat ugyanazzal a fejléccel, mint a 3. dián ----------
t3 = shape(sl[3], "Csoportosítás-táblázat").table
t4 = shape(sl[4], "Rangsorolás-táblázat").table
for c3, c4 in zip(t3.columns, t4.columns):
    c4.width = c3.width
sorok = [
    ("Módszercsalád", "Erősség", "Gyengeség", "Mért eredmény"),
    ("Súlyosság", "nincs szükség többletadatra", "durva, a környezettől független",
     "rangsor-pontosság 0,72"),
    ("Többszempontú (AHP)", "átlátható, szakértői tudással hangolható",
     "súlyok érzékenységvizsgálat nélkül; régi adaton mérve",
     "minden incidens rangsorolható (CVSS-sel 17,23%)"),
    ("Környezet és ellenőrzés", "a gép fontosságát, sérülékenységét is nézi",
     "szűr: hiányos nyilvántartásnál valódi támadást is eltávolít",
     "kevesebb riasztás, de valódi támadás is kiesett"),
    ("Tanuló, származáskövető", "a fontosságot adatból becsli",
     "címke vagy gépi napló kell; nehezen magyarázható", "86%-kal kevesebb téves riasztás"),
    ("Kockázatalapú pontozás", "tanítás nélküli, nyilvános, megismételhető",
     "nem használ környezeti információt", "rangsor-pontosság 0,92"),
]
for ri, sor in enumerate(sorok):
    for ci, szoveg in enumerate(sor):
        set_cell(t4.cell(ri, ci), szoveg)

n4 = sl[4].notes_slide.notes_text_frame
n4.text = n4.text.rstrip() + (
    "\n\nA kockázatalapú pontozás öt szempontja (Uetz és szerzőtársai; dolgozat 4.2.1.):"
    "\n1. Szabályszint: a riasztást kiváltó szabály súlyossági fokozata, 0 és 1 közé alakítva."
    "\n2. Halmozódás: hány riasztás érinti ugyanazt a gépet egy rövid, egyperces időablakban."
    "\n3. Változatosság: hány különböző szabály jelzett ugyanarra a gépre egyórás ablakban."
    "\n4. Ritkaság: mennyire szokatlan az adott riasztástípus egynapos ablakban."
    "\n5. Szabálytalanság: mennyire nem ismétlődő mintázatú az adott riasztástípus egynapos ablakban."
    "\nAz időablakok a riasztás időpontjára középre igazítottak és háromszög alakúak, vagyis a távolabbi"
    " riasztások kisebb súllyal számítanak. Az öt részpontszámot súlyozott számtani közép vonja össze;"
    " a nyolc adathalmazon optimalizált átlagos súlyok rendre 12, 24, 44, 10 és 10 százalék."
    " A gépet a gépi riasztásoknál a gépnév, a hálózatiaknál a forrás-IP-cím azonosítja.")

# ---------- 5. dia: a fuzzy kikerül (a dolgozat v0_7 szerint) ----------
t5 = shape(sl[5], "Követelmény-táblázat").table
for r in t5.rows:
    if r.cells[0].text == "Többszempontú (AHP, fuzzy)":
        set_cell(r.cells[0], "Többszempontú (AHP)")

# ---------- 6. dia: egy-egy mondat az agentekről ----------
s6 = sl[6]
d1, d2, d3 = [x for x in s6.shapes if x.name == "Döntés"]
tb6, tb8, tb12 = shape(s6, "TextBox 6"), shape(s6, "TextBox 8"), shape(s6, "TextBox 12")
B = run_minta(tb6.text_frame, True)
N = run_minta(tb6.text_frame, False)
X = d1.left
d1.top, d1.height = Emu(1600200), Emu(2926080)          # 1 600 200 – 4 526 280
tb6.left, tb6.top, tb6.width = Emu(X + 109728), Emu(1645920), Emu(4224528)
agentek = [
    ("Egységesítő: ", "a Suricata- és a Wazuh-riasztást közös formára hozza; a gépnevet, ha hiányzik, IP-cím alapján keresi ki."),
    ("Csoportosító: ", "az ugyanazt a gépet érintő, időben közeli riasztásokat egy csoportba fogja."),
    ("Környezeti: ", "a gépnyilvántartásból kikeresi a gép fontosságát és megfigyeltségét."),
    ("Sérülékenységi: ", "a szabály hivatkozásait a gépen futó szoftverekkel veti össze: alkalmazható-e a támadás."),
    ("Rangsoroló: ", "a kockázati pontszámból és a rögzített súlyokkal számolt összegből sorba rendezi a csoportokat."),
    ("Magyarázó: ", "helyi nyelvi modellel rövid összefoglalót ír, amelyet ellenőrzés vet össze a csoport adataival."),
    ("Vezérlő: ", "rögzített sorrendben futtatja a lépéseket, naplóz és méri a futásidőt."),
]
rebuild(tb6.text_frame,
        [(4, [("Az agentek működése", B, 13)])] +
        [(3, [(nev, B, 10), (mondat, N, 10)]) for nev, mondat in agentek])

d2.top, d2.height = Emu(4617720), Emu(1371600)          # 4 617 720 – 5 989 320
tb8.left, tb8.top, tb8.width = Emu(X + 109728), Emu(4663440), Emu(4224528)
rebuild(tb8.text_frame, [
    (3, [("Miért nem nyelvi modellre épül?", B, 12)]),
    (2, [("Pontszám: ", B, 10.5), ("kiszámítható program – ugyanarra a bemenetre mindig ugyanaz a sorrend.", N, 10.5)]),
    (2, [("Nyelvi modell: ", B, 10.5), ("csak magyaráz, helyben fut, ellenőrzéssel.", N, 10.5)]),
    (0, [("Vezérlés: ", B, 10.5), ("rögzített (LangGraph), nem a modellek beszélgetése alakítja (mint az AutoGenben).", N, 10.5)]),
])
rogzit(tb6, d1, 45720); rogzit(tb8, d2, 45720)
for x in (d3, tb12):
    x._element.getparent().remove(x._element)

# ---------- 7. dia: két várt eredmény doboz ----------
s7 = sl[7]
vd, tb24 = shape(s7, "Várakozás doboz"), shape(s7, "TextBox 24")
B7, N7 = run_minta(tb24.text_frame, True), run_minta(tb24.text_frame, False)
szel, res = Emu(4206240), Emu(182880)
vd.width = szel
vd2_el, tb2_el = copy.deepcopy(vd._element), copy.deepcopy(tb24._element)
tb24._element.addnext(vd2_el); vd2_el.addnext(tb2_el)
vd2 = next(x for x in s7.shapes if x._element is vd2_el)
tb2 = next(x for x in s7.shapes if x._element is tb2_el)
vd2.left = Emu(vd.left + szel + res); vd2.name = "Várakozás doboz – labor"
tb2.name = "TextBox labor"
for doboz, tb, cim, szoveg in (
    (vd, tb24, "Várt eredmény – adathalmazon (AIT-ADS)",
     ("A rangsor-pontosság már a kockázatalapú pontozásnál is magas (0,98–0,99), ezért a környezet "
     "hatása a lista elején és az átnézendő listarészben látszhat; az alkalmazhatóság itt csak "
     "termékszinten mérhető, a megfigyeltség állandó.")),
    (vd2, tb2, "Várt eredmény – laborban",
     ("Teljes környezeti információ: a CVE-szintű alkalmazhatóság (wpDiscuz, CVE-2020-24186) és a "
     "megfigyeltség hatása is mérhető; emellett a magyarázó agent futásideje és az elsőre "
     "ellenőrzésen átmenő magyarázatok aránya.")),
):
    tb.left, tb.top, tb.width = Emu(doboz.left + 137160), Emu(doboz.top + 91440), Emu(szel - 274320)
    rebuild(tb.text_frame, [(4, [(cim, B7, 12)]), (0, [(szoveg, N7, 11)])])
    rogzit(tb, doboz)

n7 = s7.notes_slide.notes_text_frame
n7.text = n7.text.rstrip() + (
    "\n\nMit várok? Az AIT-ADS-en a kockázatalapú pontozás rangsor-pontossága már 0,98–0,99, ezért ezzel"
    " a mérőszámmal kevés a hely a javulásra; a környezet hatása a lista elején, az átlagos pontosságban"
    " és az átnézendő riasztások arányában látszhat. Ott az alkalmazhatóság csak termékszinten mérhető,"
    " és minden gép egyformán megfigyelt. A laborban a környezeti információ teljes: ott mérhető a"
    " CVE-szintű illesztés, a megfigyeltség hatása, és a magyarázó agent futásideje is.")

p.save(ki)
print("mentve:", ki)
