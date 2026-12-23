# A2 · Model entitat/relació

> **RA2.** Dissenya models lògics normalitzats interpretant diagrames d'entitat/relació.

!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [2. Disseny lògic de bases de dades](teoria/2-disseny-logic.md).

!!! abstract "A2 · Model entitat/relació (16 h, setmanes 4–7)"
    - **Pt2** Entrevista amb el client, llista de regles de negoci i diagrama E/R del cas que et donarà el professorat.
    - **Q2** Qüestionari de lectura de diagrames. La prova **Pe1** (setmana 10) també avalua el RA2.

L'exemple d'aquesta pàgina, i de l'A3 i l'A4, és la **formació interna** d'`empresa.lab`. El cas de la pràctica és un altre.

## 1. De la conversa a les regles

Abans de dibuixar res, pregunta. Una entrevista curta en treu frases com aquestes:

> «Fem **cursos**. Cada curs té un codi, un títol i unes hores. Un mateix curs es repeteix: en diem **edicions**, numerades 1, 2, 3…
> amb data d'inici, de final i places. Les **persones** s'hi apunten i al final tenen una nota. Cada persona nova té un tutor, que és
> una altra persona de l'empresa.»

| Pista al text | Sol ser |
| --- | --- |
| Substantiu amb dades pròpies (curs, persona) | **Entitat** |
| Substantiu que només és una dada (títol, hores) | **Atribut** |
| Verb entre dos substantius (s'hi apunten) | **Relació** |
| «Cada», «un sol», «com a mínim», «fins a» | **Cardinalitat** o participació |

!!! danger "🔒 Seguretat: demana només les dades que calen"
    Per organitzar cursos no cal el DNI ni la data de naixement. El principi de **minimització** del RGPD s'aplica ara, al disseny:
    la dada que no es recull no es pot filtrar.

## 2. Els elements

| Element | Què és | Exemple |
| --- | --- | --- |
| **Entitat** | Allò de què volem desar dades | Curs |
| **Atribut** | Una dada de l'entitat | títol, hores |
| Atribut **clau** | Identifica cada element sense repetir-se | codi del curs |
| Atribut compost | Es pot partir | adreça → carrer, codi postal |
| Atribut multivaluat | En pot tenir més d'un | telèfons |
| Atribut derivat | Es calcula a partir d'altres | durada = fi − inici |
| **Relació** | Associació entre entitats; pot tenir atributs | s'inscriu (nota, data) |

**Grau** d'una relació: quantes entitats hi participen. Unària o **reflexiva** (1), binària (2) o **ternària** (3).

## 3. Cardinalitat i participació

Fes sempre **dues preguntes**, una per banda, i apunta mínim i màxim:

| Pregunta | Resposta | Notació |
| --- | --- | --- |
| Un curs, quantes edicions té? | Cap o moltes | (0,N) |
| Una edició, de quants cursos és? | D'un i només un | (1,1) |
| Una persona, a quantes edicions s'apunta? | Cap o moltes | (0,N) |
| Una edició, quantes persones hi té? | Cap o moltes | (0,N) |

Dels màxims en surt el tipus: curs–edició és **1:N** i persona–edició és **N:M**. El mínim 0 vol dir participació **opcional**; el mínim 1,
**obligatòria**.

## 4. Notació de Chen

![Diagrama de Chen de la formació interna: CURS té EDICIÓ (1:N, entitat feble), PERSONA s'inscriu a EDICIÓ (N:M amb data d'alta i nota) i PERSONA tutoritza PERSONA (1:N)](assets/er-chen.svg)

| Símbol | Significat |
| --- | --- |
| Rectangle | Entitat |
| Rectangle doble | Entitat feble |
| Rombe | Relació (doble, si identifica una entitat feble) |
| El·lipse | Atribut; amb el nom subratllat, clau |
| 1, N, M a la línia | Màxim de cada banda |

## 5. Notació de pota de gall

És la que fan servir DBeaver, pgAdmin i draw.io. El símbol **més proper a l'entitat** és el màxim; el de dins, el mínim.

![Diagrama de pota de gall amb les taules PERSONA, CURS, EDICIÓ i INSCRIPCIÓ, amb les claus i les relacions](assets/er-gall.svg)

| Final de línia | Es llegeix |
| --- | --- |
| Dues ratlles | Un i només un |
| Cercle i ratlla | Zero o un |
| Ratlla i pota | Un o molts |
| Cercle i pota | Zero o molts |

## 6. Casos que costen

**Entitat feble.** L'edició «2» no vol dir res si no saps de quin curs és. Es diu que és feble **d'identificació**: la seva clau inclou
la clau del curs.

**Relació reflexiva.** Una persona en tutoritza d'altres. Cal escriure els **rols** a la línia (tutor i tutoritzada), perquè les dues
bandes són la mateixa entitat.

**Relació ternària.** «Una formadora fa un curs en una aula»: si la dada només té sentit amb les tres alhora, és ternària. Prova
abans si es pot expressar amb una entitat nova (sessió) i relacions binàries: gairebé sempre queda més clar.

**Relació o entitat?** Si la relació té atributs o hi ha altres coses que s'hi relacionen, converteix-la en entitat (inscripció).

## 7. Model E/R ampliat

| Concepte | Què expressa | Exemple |
| --- | --- | --- |
| **Generalització / especialització** | Un tipus general amb subtipus | Persona → interna, externa |
| Total o parcial | Tothom és d'algun subtipus, o no | Total: tothom és interna o externa |
| Exclusiva o solapada | Un sol subtipus, o més d'un | Exclusiva: no es pot ser les dues coses |
| **Agregació** | Una relació tractada com una entitat | Un certificat s'emet per a una inscripció |

Fes subtipus només si tenen **atributs o relacions diferents**. Si l'única diferència és una etiqueta, n'hi ha prou amb un atribut.

## 8. Dibuixar-ho amb draw.io

1. A [diagrams.net](https://www.diagrams.net/), activa la biblioteca **Entity Relation** (Més formes → Programari).
2. Primer les entitats, després les relacions i al final els atributs.
3. Desa el fitxer `.drawio` amb la resta de la pràctica i exporta'n un PDF o SVG per a l'informe.
4. Posa títol, data i versió al diagrama: en faràs més d'una.

## 9. El que el diagrama no diu

Escriu en una llista les regles que no es poden dibuixar. Les necessitaràs a l'A3 i l'A4:

| Regla | Es veu al diagrama? |
| --- | --- |
| La data de final no pot ser anterior a la d'inici | No |
| No es poden inscriure més persones que places | No |
| Ningú no pot ser tutor de si mateix | No |

## 10. Comprovació

**Pt2:** guió i notes de l'entrevista; llista numerada de regles de negoci; diagrama E/R fet amb eina gràfica, amb cardinalitats mínimes i
màximes; frase que justifica cada cardinalitat; llista de regles no representades; revisió d'una altra parella amb dos comentaris i la
resposta que hi has donat.

Prova del teu propi diagrama: llegeix en veu alta cada línia **en els dos sentits**. Si una frase sona falsa, la cardinalitat està malament.

## Autoavaluació

??? question "«Cada equip és d'una persona o de cap; una persona pot tenir diversos equips.» Cardinalitats?"
    Persona (0,1) — Equip (0,N): una relació 1:N amb participació opcional a les dues bandes.

??? question "La nota d'un curs, és un atribut de la persona, de l'edició o de la inscripció?"
    De la inscripció. Una persona té notes diferents a cada edició, i una edició, notes diferents per a cada persona.

??? question "Com saps que una entitat és feble?"
    Perquè no es pot identificar sola: la seva clau necessita la d'una altra entitat, i si aquesta desapareix, ella també.

??? question "«Nom del departament» apareix com a atribut de Persona. Quan hauria de ser una entitat?"
    Quan el departament té dades pròpies (pressupost, ubicació) o quan el nom es repetiria a moltes persones.

## Criteris d'avaluació treballats

| Criteri | Apartat |
| --- | --- |
| 2a Identifica el significat del simbolisme propi dels diagrames d'entitat/relació. | 2–7 |
| 2b Utilitza eines gràfiques per representar el disseny lògic. | 5, 8 |
| 2i Identifica i documenta les restriccions que no poden plasmar-se al disseny lògic. | 9 |
