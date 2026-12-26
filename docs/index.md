# 0372 · Gestió de bases de dades

Apunts de teoria del mòdul **0372 (MP02) Gestió de bases de dades** del CFGS **Administració de Sistemes Informàtics en Xarxa (ASIX)**, perfil
professional en ciberseguretat, 1r curs. Curs 2026-27.

!!! info "Què és aquest mòdul"
    A 0372 segueixes la vida d'una base de dades: entendre per a què serveix, **dissenyar-la**, crear-la, fer-hi **preguntes amb SQL**, canviar-ne
    les dades sense espatllar res i fer-ne **còpies que es puguin restaurar**. Els apunts s'organitzen per resultats d'aprenentatge (RA), sense
    unitats formatives.

| Camp | Valor |
| --- | --- |
| Durada | 121 h al centre (4 h/setmana, setmanes 1–31) + 66 h d'estada a l'empresa |
| Entorn | PostgreSQL 18 (principal) i MariaDB 11.8 LTS (comparació) en contenidors; pgAdmin i DBeaver; draw.io |
| Referència | RD 1629/2009 (títol ASIX), RD 500/2024 i currículum de Catalunya, perfil de ciberseguretat (promocions 2024-2026 i posteriors) |

!!! note "Calendari provisional"
    Les setmanes són una proposta i poden canviar segons l'horari i el calendari de l'estada.

## Resultats d'aprenentatge

| RA | Enunciat | Activitats | Pes |
| --- | --- | --- | --- |
| RA1 | Reconeix els elements de les bases de dades analitzant-ne les funcions i valorant la utilitat dels sistemes gestors. | A1 | 10 % |
| RA2 | Dissenya models lògics normalitzats interpretant diagrames d'entitat/relació. | A2, A3 | 23 % |
| RA3 | Realitza el disseny físic de bases de dades utilitzant assistents, eines gràfiques i el llenguatge de definició de dades. | A4 | 13 % |
| RA4 | Consulta la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades. | A5, A6 | 26 % |
| RA5 | Modifica la informació emmagatzemada emprant assistents, eines gràfiques i el llenguatge de manipulació de dades. | A7, A8 | 17 % |
| RA6 | Executa tasques d'assegurament de la informació, analitzant-les i aplicant mecanismes de salvaguarda i transferència. | A9 | 11 % |

## Activitats i calendari

| Setmanes | Activitat | RA | Hores |
| --- | --- | --- | --- |
| 1–3 | [A1 · Del full de càlcul al SGBD](a1-sgbd.md) | RA1 | 12 |
| 4–7 | [A2 · Model entitat/relació](a2-entitat-relacio.md) | RA2 | 16 |
| 8–10 | [A3 · Model relacional i normalització](a3-relacional.md) (Pe1) | RA2 | 12 |
| 11–14 | [A4 · Disseny físic amb DDL](a4-ddl.md) | RA3 | 16 |
| 15–18 | [A5 · Consultes sobre una taula i resums](a5-consultes.md) | RA4 | 16 |
| 19–22 | [A6 · Consultes sobre diverses taules](a6-composicions.md) (Pe2) | RA4 | 16 |
| 23–25 | [A7 · Edició, transaccions i bloquejos](a7-transaccions.md) | RA5 | 12 |
| 26–27 | [A8 · Guions SQL](a8-guions.md) | RA5 | 8 |
| 28–31 | [A9 · Còpies, importació i migració](a9-copies.md) (Pe3) | RA6 | 13 |

## Com s'avalua

Cada RA es qualifica de 0 a 10 i se supera amb un 5. Amb tots els RA superats:

**QMP = 0,9 · (0,10 · RA1 + 0,23 · RA2 + 0,13 · RA3 + 0,26 · RA4 + 0,17 · RA5 + 0,11 · RA6) + 0,1 · Estada**

| Instrument | Què és | Quan |
| --- | --- | --- |
| **Pt1–Pt9** · Pràctiques amb guions `.sql` executables i informe tècnic | 50–55 % de cada RA | A cada activitat |
| **Pe1–Pe3** · Proves individuals teoricopràctiques | 25–30 % del RA | Setmanes 10, 22 i 31 |
| **Q1–Q9** · Qüestionaris a Moodle; des de l'A5, amb consultes corregides per CodeRunner | 10 % del RA | Al final de cada activitat |
| **G** · Graella d'observació | 10 % | A totes les sessions |

Un guió que no s'executa de zero no està acabat. Les consultes de les proves es comproven amb dades diferents de les que veus.

## Com fer servir aquests apunts

Els apunts tenen dues parts:

- **[Teoria del currículum](teoria/index.md)**: els continguts oficials del mòdul, amb els mateixos títols i la mateixa numeració que el currículum, explicats de
  manera general. És la referència per estudiar i preparar les proves.
- **Guia del laboratori** (les pàgines A1–A9): com es fa tot això amb els motors i les eines de l'aula, activitat per activitat.

Cada pàgina de la guia segueix la mateixa estructura:

1. **Pràctiques de l'activitat**: què es lliura.
2. **Explicació**: conceptes i ordres reals, provades als dos motors.
3. **Comprovació**: com demostres que funciona.
4. **Autoavaluació**: preguntes per preparar els qüestionaris.
5. **Criteris d'avaluació**: el text de cada criteri i l'apartat on es treballa. Els marcats amb un asterisc (*) estan contextualitzats o afegits
   a la programació.

!!! tip "Convencions"
    - A la guia, l'empresa fictícia `empresa.lab`, la mateixa de 0371, 0378 i de 2n; a la teoria, una biblioteca. Totes les persones i les dades són inventades.
    - `$` és el terminal; `empresa=#`, `psql`; `MariaDB [empresa]>`, el client de MariaDB.
    - Els resultats mostrats són de PostgreSQL 18.
    - L'ús d'IA generativa es permet per entendre ordres i errors, però s'ha de declarar a l'informe i cal provar cada ordre. No hi enganxis mai
      dades personals ni contrasenyes.

!!! note "Llicència i autoria"
    Material docent de Diego González (curs 2026-27), amb llicència [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ca). Les marques són dels seus propietaris. Els textos oficials del currículum (resultats d'aprenentatge, criteris i títols dels continguts) són de la Generalitat de Catalunya.
