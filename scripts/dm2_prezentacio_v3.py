import copy
import sys

# A DM II. diasor v3: új 6. dia (AIT-ADS és labor egymás mellett), a csoportosításos dia törölve,
# a diaszámok átszámozva. Használat: python3 scripts/dm2_prezentacio_v3.py be.pptx aitads.png labor.png ki.pptx
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Pt

be, ait, lab, ki = sys.argv[1:5]
p = Presentation(be)
sl = list(p.slides)
s7, s6 = sl[6], sl[5]

# cím
for sh in list(s7.shapes):
    if sh.name == "Cím 2":
        cim6 = next(x for x in s6.shapes if x.name == "Title 2")
        uj = copy.deepcopy(cim6._element)
        sh._element.addprevious(uj)
        sh._element.getparent().remove(sh._element)
    elif sh.name in ("Tartalom helye 1", "Dia számának helye 3"):
        sh._element.getparent().remove(sh._element)
cim = next(x for x in s7.shapes if x.name == "Title 2")
r0 = cim.text_frame.paragraphs[0].runs
r0[0].text = "Tesztkörnyezetek: AIT-ADS és saját labor"
for x in r0[1:]:
    x.text = ""
# diaszám-doboz átmásolása
dsz = next(x for x in s6.shapes if x.name == "Diaszám")
s7.shapes._spTree.append(copy.deepcopy(dsz._element))

NAVY = RGBColor(0x1D, 0x29, 0x4D)
def felirat(x, y, w, szoveg, meret, bold, szin=NAVY):
    tb = s7.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(300000))
    tf = tb.text_frame; tf.word_wrap = True
    r = tf.paragraphs[0].add_run(); r.text = szoveg
    r.font.size = Pt(meret); r.font.bold = bold; r.font.color.rgb = szin
    return tb

bal, szel, res = 274320, 4206240, 182880
jobb = bal + szel + res
top = 1645920
felirat(bal, top, szel, "Nyilvános adathalmaz: AIT-ADS (8 forgatókönyv)", 13, True)
felirat(jobb, top, szel, "Saját laboratóriumi tesztkörnyezet (terv)", 13, True)
kt = top + 380000
s7.shapes.add_picture(ait, Emu(bal), Emu(kt), width=Emu(szel))
s7.shapes.add_picture(lab, Emu(jobb), Emu(kt), width=Emu(szel))
alja = kt + int(szel * 1170 / 1825) + 120000
felirat(bal, alja, szel, "Legkisebb forgatókönyv (russellmitchell): 23 116 gépi riasztás, ebből 7 661 "
        "támadási; 9 186 hálózati, ebből 44 támadási. Nincs CVE-hivatkozás, minden gép egyformán "
        "megfigyelt.", 10.5, False)
felirat(jobb, alja, szel, "Az AIT-ADS szerkezetét követi: WordPress + wpDiscuz (CVE-2020-24186), "
        "egy munkaállomás gépi érzékelő nélkül, háttérzaj-generátor; a címkék a támadási naplóból.",
        10.5, False)

n = s7.notes_slide.notes_text_frame
n.text = ("[kb. 20 mp – csak felvillantom] Két helyen mérek. Balra a nyilvános AIT-ADS: egy kisvállalati "
          "hálózatban szimulált felhasználók dolgoznak, közben egy többlépéses támadás zajlik; nyolc "
          "forgatókönyv, Suricata- és Wazuh-riasztásokkal. Itt a sérülékenységi hivatkozás hiányzik, és "
          "minden gép egyformán megfigyelt. Ezért jobbra a saját labor: ugyanezt a szerkezetet követi, de "
          "egy ismert sérülékenységgel és egy szándékosan nem megfigyelt géppel, így a CVE-szintű illesztés "
          "és a megfigyeltség hatása is mérhető.")

# a csoportosításos dia (3.) törlése
lst = p.slides._sldIdLst
sid = lst[2]
p.part.drop_rel(sid.rId)
lst.remove(sid)

# diaszámok
osszes = len(p.slides)
for i, s in enumerate(p.slides, 1):
    for sh in s.shapes:
        if sh.name == "Diaszám":
            r = sh.text_frame.paragraphs[0].runs
            r[0].text = f"{i}/{osszes}"
            for x in r[1:]:
                x.text = ""
p.save(ki)
print("mentve", ki, osszes, "dia")
