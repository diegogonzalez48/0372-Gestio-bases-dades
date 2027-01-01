"""Genera els dibuixos del web.

    python3 eines/dibuixos/genera.py    ->  docs/assets/images/*.svg

Els SVG es desen al repositori: el web no carrega cap script ni cap CDN.
Per canviar un dibuix, edita aquest fitxer i torna'l a executar; no retoquis
els SVG a mà. L'estil (estil.py) és el mateix a tots els mòduls.
"""
from estil import *


def sgbd():
    d = Dibuix("sgbd-al-mig", 430, "Ningú no toca els fitxers: tothom passa pel gestor",
        "L'aplicació web, l'eina gràfica i els guions parlen amb el SGBD. El SGBD comprova permisos, executa consultes i controla transaccions, i és l'únic que llegeix i escriu dades, índexs, diccionari i registre.")
    for x, t, s in ((150, "Aplicació web", "la fa servir la gent"), (400, "Eina gràfica", "pgAdmin, DBeaver"), (650, "Guió", "tasques de nit")):
        d.bloc(x, 92, 200, 54, t, s, c="b"); d.linia([(x, 121), (x, 158)], BLAU, 3, doble=True); d.text(x + 10, 145, "SQL", 13, BLAU, "start", 600)
    d.zona(28, 162, 744, 106, "SGBD", "t")
    for x, t, s in ((150, "Permisos", "qui pot fer què"), (400, "Consultes", "el camí més curt"), (650, "Transaccions", "tot o res")): d.bloc(x, 226, 200, 54, t, s, c="t", ple=True)
    for x, t, s, c in ((120, "Dades", "les taules", "o"), (306, "Índexs", "per buscar ràpid", "o"), (492, "Diccionari", "què hi ha", "l"), (680, "Registre", "tots els canvis", "v")):
        d.linia([(x, 270), (x, 300)], C[c][0], 2.6, doble=True); d.disc(x, 330, 76, 50, c); d.text(x, 376, t, 15, pes=700); d.text(x, 394, s, 13, SUAU)
    d.text(400, 420, "Si algú copia o esborra els fitxers a mà, se salta els permisos i pot trencar la base.", 14, pes=600)
    return d


def index():
    d = Dibuix("index-arbre", 420, "Amb índex, buscar la «Q» són dos salts",
        "Sense índex es llegeixen totes les files fins a trobar la clau. Amb un índex en arbre es compara amb M, es va a la dreta, es troba Q i el punter porta a la fila.")
    d.text(28, 76, "Sense índex: fila per fila", 16, VERMELL, "start", 700)
    for i, k in enumerate("KCTDAMHQLB"):
        hit = k == "Q"; passat = i < 7; d.caixa(28 + i * 74.6, 90, 68, 40, VERMELL_C if passat else (TEAL_C if hit else GRIS_C), VERMELL if passat else (TEAL if hit else VORA), 6, 1.6); d.text(62 + i * 74.6, 116, k, 16, VERMELL if passat else (TEAL if hit else SUAU), pes=700, mono=True)
    d.text(28, 154, "Vuit lectures. I si la Q no hi fos, totes.", 14, anc="start")
    d.text(28, 196, "Amb índex: es descarta la meitat a cada pas", 16, TEAL, "start", 700)
    def n(x, y, ks, c): d.caixa(x - 62, y - 21, 124, 42, C[c][1], C[c][0], 7, 2); [d.text(x + (i - (len(ks) - 1) / 2) * 56, y + 6, k, 16, C[c][0], pes=700, mono=True) for i, k in enumerate(ks)]
    n(250, 236, ("M",), "t"); n(130, 316, ("D", "H"), "g"); n(370, 316, ("Q", "T"), "t")
    d.linia([(210, 258), (150, 293)], SUAU, 2, fletxa=True); d.text(128, 276, "més petites", 13, SUAU); d.linia([(290, 258), (350, 293)], TEAL, 3.4, fletxa=True); d.numero(344, 264, 1); d.text(364, 269, "Q és més gran que M", 13, TEAL, "start", 600)
    d.linia([(434, 316), (560, 316)], TEAL, 3.4, fletxa=True); d.numero(470, 292, 2); d.caixa(564, 288, 208, 56, FONS, TEAL, 7, 2); d.text(668, 312, "Fila Q", 15, TEAL, pes=700); d.text(668, 331, "amb totes les columnes", 13, SUAU)
    d.nota(356, "Amb un milió de claus ordenades calen com a màxim 20 comparacions, perquè 2²⁰ és més d'un milió.")
    return d


def cardinalitat():
    d = Dibuix("cardinalitat", 440, "Les tres relacions, i on acaba cada clau",
        "Una relació un a molts es resol amb una clau forana al costat de molts. Una relació molts a molts necessita una taula nova. Una relació un a un porta una clau forana única.")
    def taula(x, y, t, cols, c, w=176):
        h = 30 + 21 * len(cols); d.caixa(x, y, w, h, FONS, C[c][0], 6, 1.8); d.caixa(x, y, w, 26, C[c][0], C[c][0], 6, 1.8); d.text(x + w / 2, y + 18, t, 14, "#ffffff", pes=700)
        for i, (k, col) in enumerate(cols): d.text(x + 10, y + 45 + i * 21, k, 12, TARONJA if k == "FK" else TEAL, "start", 700); d.text(x + 42, y + 45 + i * 21, col, 13, anc="start", mono=True)
    def pota(x, y, s): d.linia([(x, y), (x + 14 * s, y - 9)], TINTA, 2); d.linia([(x, y), (x + 14 * s, y + 9)], TINTA, 2)
    def un(x, y): d.linia([(x, y - 8), (x, y + 8)], TINTA, 2)
    d.text(28, 76, "1:N", 20, BLAU, "start", 700); d.text(28, 98, "una editorial publica", 13, SUAU, "start"); d.text(28, 115, "molts llibres", 13, SUAU, "start")
    taula(200, 64, "editorial", (("PK", "id"), ("", "nom")), "b"); taula(560, 64, "llibre", (("PK", "id"), ("FK", "editorial_id")), "b"); d.linia([(378, 100), (558, 100)], TINTA, 2.2); un(390, 100); pota(544, 100, 1)
    d.text(28, 176, "N:M", 20, TARONJA, "start", 700); d.text(28, 198, "un llibre té autors,", 13, SUAU, "start"); d.text(28, 215, "i un autor, llibres", 13, SUAU, "start")
    taula(200, 164, "llibre", (("PK", "id"),), "o", 130); taula(396, 164, "llibre_autor", (("FK", "llibre_id"), ("FK", "autor_id")), "o"); taula(638, 164, "autor", (("PK", "id"),), "o", 134)
    d.linia([(332, 196), (394, 196)], TINTA, 2.2); un(342, 196); pota(380, 196, 1); d.linia([(574, 196), (636, 196)], TINTA, 2.2); un(626, 196); pota(588, 196, -1); d.text(484, 254, "taula nova: clau primària, les dues juntes", 13, TARONJA, pes=600)
    d.text(28, 286, "1:1", 20, TEAL, "start", 700); d.text(28, 308, "un país té una capital", 13, SUAU, "start")
    taula(200, 274, "pais", (("PK", "id"),), "t"); taula(560, 274, "capital", (("PK", "id"), ("FK", "pais_id  ÚNICA")), "t"); d.linia([(378, 306), (558, 306)], TINTA, 2.2); un(390, 306); un(546, 306)
    d.nota(364, "El costat amb tres potes vol dir «molts». La clau forana va sempre al costat de molts.", "Pregunta-ho dues vegades: una ocurrència d'aquí, amb quantes d'allà? I una d'allà, amb quantes d'aquí?")
    return d


def ordre():
    d = Dibuix("ordre-select", 420, "S'escriu en un ordre i s'executa en un altre",
        "Una consulta comença per SELECT, però el motor executa primer FROM, després WHERE, GROUP BY, HAVING, SELECT, ORDER BY i FETCH. Per això un àlies de SELECT no es pot fer servir a WHERE.")
    d.text(152, 74, "Com s'escriu", 15, SUAU, pes=700); d.text(600, 74, "Com s'executa", 15, TEAL, pes=700)
    esc = ("SELECT", "FROM", "WHERE", "GROUP BY", "HAVING", "ORDER BY", "FETCH"); fets = (("FROM", "quines taules", "g"), ("WHERE", "descarta files", "b"), ("GROUP BY", "fa grups", "l"), ("HAVING", "descarta grups", "l"), ("SELECT", "calcula columnes i àlies", "o"), ("ORDER BY", "ordena: ja coneix els àlies", "t"), ("FETCH", "es queda les primeres", "t"))
    col = {n: c for n, _, c in fets}
    for i, e in enumerate(esc):
        y = 84 + i * 38; c = col[e]; d.caixa(72, y, 160, 30, C[c][1], C[c][0], 6, 1.5); d.text(152, y + 20, e, 15, C[c][0], pes=700, mono=True)
        j = [n for n, _, _ in fets].index(e); d.linia([(234, y + 15), (396, 99 + j * 38)], C[c][0], 2.2 if e != "SELECT" else 3.4, fletxa=True)
    for j, (n, s, c) in enumerate(fets):
        y = 84 + j * 38; d.caixa(400, y, 372, 30, C[c][1], C[c][0], 6, 1.5); d.numero(418, y + 15, j + 1, C[c][0]); d.text(440, y + 20, n, 14, C[c][0], "start", 700, True); d.text(546, y + 20, s, 14, anc="start")
    d.nota(356, "WHERE filtra files abans d'agrupar; HAVING filtra grups després. Un àlies de SELECT no existeix encara a WHERE.")
    return d


def transaccio():
    d = Dibuix("estats-transaccio", 420, "Una transacció acaba bé o no ha passat mai",
        "Una transacció activa passa a parcialment confirmada després de l'última ordre i a confirmada quan s'escriu al registre. Si hi ha un error o una fallada passa a fallida i després a avortada, amb tots els canvis desfets.")
    d.bloc(130, 120, 190, 72, "Activa", "s'executen les ordres", c="b"); d.bloc(400, 120, 190, 72, "Parcialment", "confirmada", c="l"); d.bloc(670, 120, 190, 72, "Confirmada", "ja no es pot perdre", c="t", ple=True)
    d.linia([(227, 120), (302, 120)], TINTA, 3, fletxa=True); d.text(264, 76, "última ordre", 13, pes=600); d.linia([(497, 120), (572, 120)], TEAL, 3, fletxa=True); d.text(534, 76, "escrita al registre", 13, TEAL, pes=600)
    d.bloc(264, 262, 190, 64, "Fallida", "no pot continuar", c="o"); d.bloc(560, 262, 210, 64, "Avortada", "canvis desfets", c="v", ple=True)
    d.linia([(130, 158), (130, 262), (166, 262)], TARONJA, 3, fletxa=True); d.text(142, 198, "error o", 13, TARONJA, "start", 600); d.text(142, 216, "ROLLBACK", 13, TARONJA, "start", 700, True)
    d.linia([(400, 158), (400, 196), (290, 196), (290, 228)], TARONJA, 3, fletxa=True); d.text(412, 190, "fallada abans d'escriure", 13, TARONJA, "start", 600); d.linia([(361, 262), (453, 262)], VERMELL, 3, fletxa=True); d.text(406, 250, "desfer", 13, VERMELL, pes=600)
    d.nota(320, "Transferència de 50 €: treure'ls d'un compte i posar-los a l'altre. Si falla al mig, no s'ha tret res.", "El motor respon «COMMIT» quan el canvi ja és al registre del disc. Si se'n va el corrent un segon després,", "en tornar a engegar el refà. És la D d'ACID: durabilitat.")
    return d


def recuperar():
    d = Dibuix("rpo-rto", 470, "Què es perd i quant es triga a tornar",
        "Còpia a les 2, error a les 11:40 i servei recuperat a les 13. El temps entre la darrera dada recuperable i l'error és l'RPO; el temps fins a tornar a funcionar és l'RTO. Amb els registres arxivats es recupera fins just abans de l'error.")
    for y, t, c, x0, rp, peu in ((96, "Només amb la còpia de la nit", "v", 120, "es perden 9 h 40 min", ""), (226, "Amb la còpia i els registres arxivats", "t", 462, "es perd molt poc", "")):
        d.text(28, y - 8, t, 16, C[c][0], "start", 700); d.linia([(40, y + 50), (768, y + 50)], TINTA, 3, fletxa=True)
        for x, h, n in ((120, "02:00", "còpia"), (480, "11:40", "error"), (680, "13:00", "recuperat")):
            d._(f'<circle cx="{x}" cy="{y+50}" r="7" fill="{TINTA}"/>'); d.text(x, y + 76, h, 14, pes=700, mono=True); d.text(x, y + 93, n, 13, SUAU)
        d.caixa(x0, y + 12, 480 - x0, 26, C[c][1], C[c][0], 5, 1.6)
        d.text((x0 + 480) / 2 if x0 < 300 else 452, y + 30, rp if x0 < 300 else rp, 14, C[c][0], "middle" if x0 < 300 else "end", 700)
        d.caixa(484, y + 12, 196, 26, BLAU_C, BLAU, 5, 1.6); d.text(582, y + 30, "aturats 1 h 20 min", 14, BLAU, pes=700)
    d.text(28, 358, "RPO", 17, VERMELL, "start", 700); d.text(74, 358, "quantes dades es poden perdre, en temps.", 14, anc="start"); d.text(400, 358, "RTO", 17, BLAU, "start", 700); d.text(446, 358, "quant de temps es pot estar aturat.", 14, anc="start")
    d.nota(376, "Un RPO d'una hora no es compleix amb una còpia cada nit. L'RTO es mesura restaurant, no es calcula.", "Recuperar a un moment vol dir restaurar la còpia i refer els canvis fins just abans de l'error:", "cal tenir tots els registres, sense cap forat.")
    return d


desa(sgbd, index, cardinalitat, ordre, transaccio, recuperar)
