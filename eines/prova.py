#!/usr/bin/env python3
"""Executa el SQL dels apunts a PostgreSQL i a MariaDB i comprova que fa el que diu la pàgina.

A les pàgines, un comentari just abans d'un bloc ```sql diu com s'ha de provar:
  <!-- prova: pg ma -->                funciona als dos motors
  <!-- prova: pg falla=23505 -->       a PostgreSQL ha de fallar amb aquest SQLSTATE
  <!-- prova: pg falla=23505 ma falla=1062 -->
  <!-- prova: pg vars=persona:10,dept:4 -->    variables de psql (-v)
I <!-- sortida --> abans d'un bloc ```text: ha de ser la sortida de PostgreSQL del bloc anterior.
Una pàgina amb <!-- base: empresa --> comença amb la base de SQL-Segur carregada, i amb <!-- base: biblioteca -->, amb exemples/biblioteca.sql.

  python3 eines/prova.py [--escriu] BASE [pàgina.md …]     BASE: carpeta exemples/base de SQL-Segur
Variables: PG i MA, les ordres dels clients (sense el nom de la base).
"""
import os, re, shlex, subprocess, sys
from pathlib import Path

PG = shlex.split(os.environ.get("PG", "psql -h 127.0.0.1 -U postgres"))
MA = shlex.split(os.environ.get("MA", "mariadb -h 127.0.0.1 -u root"))
BLOC = re.compile(r"<!-- (prova: [^>]*|sortida) -->\n+( *)```(\w+)[^\n]*\n(.*?)^\2```", re.S | re.M)


def pg(sql, base="prova", *vars):
    return subprocess.run([*PG, *(x for v in vars for x in ("-v", v.replace(":", "="))), "-X", "-q", "-v", "ON_ERROR_STOP=1", "-v", "VERBOSITY=sqlstate", "-P", "pager=off", "-d", base],
                          input=sql, text=True, capture_output=True)


def ma(sql, base="prova"):
    return subprocess.run([*MA, "--default-character-set=utf8mb4", "-t", *([base] if base else [])],
                          input=sql, text=True, capture_output=True)


def net(text):
    return "\n".join(l.rstrip() for l in text.strip("\n").splitlines())


def main():
    args = [a for a in sys.argv[1:] if a != "--escriu"]
    escriu, base = "--escriu" in sys.argv, Path(args[0])
    bases = {"empresa": "".join((base / f).read_text() for f in ("esquema.sql", "dades.sql")),
             "biblioteca": Path("exemples/biblioteca.sql").read_text()}
    errors = blocs = 0
    for pagina in [Path(p) for p in args[1:]] or sorted(Path("docs").rglob("*.md")):
        text = nou = pagina.read_text()
        if not BLOC.search(text):
            continue
        for r in (pg("DROP DATABASE IF EXISTS prova", "postgres"), pg("CREATE DATABASE prova", "postgres"),
                  ma("DROP DATABASE IF EXISTS prova; CREATE DATABASE prova CHARACTER SET utf8mb4", None)):
            r.check_returncode()
        if b := re.search(r"<!-- base: (\w+) -->", text):
            pg(bases[b[1]]).check_returncode(), ma(bases[b[1]]).check_returncode()
        darrera = ""
        for m in BLOC.finditer(text):
            marca, sagnat, _, codi = m.groups()
            codi = re.sub(rf"^{sagnat}", "", codi, flags=re.M)
            linia = text[:m.start()].count("\n") + 1
            if marca == "sortida":
                if net(codi) != net(darrera):
                    if escriu:
                        bo = "\n".join((sagnat + l).rstrip() for l in net(darrera).splitlines())
                        cap, cua = m.start(4) - m.start(), m.end(4) - m.start()
                        nou = nou.replace(m[0], m[0][:cap] + bo + "\n" + m[0][cua:], 1)
                    else:
                        errors += 1
                        print(f"MALAMENT {pagina}:{linia} la sortida no coincideix:\n{net(darrera)}")
                continue
            for motor, falla in re.findall(r"\b(pg|ma)\b(?: falla=(\w+))?", marca):
                blocs += 1
                vars_ = re.search(r"vars=(\S+)", marca)
                r = pg(codi, "prova", *(vars_[1].split(",") if vars_ else [])) if motor == "pg" else ma(codi)
                if motor == "pg":
                    darrera = r.stdout
                be = (falla in r.stderr and r.returncode) if falla else r.returncode == 0
                if not be:
                    errors += 1
                    print(f"MALAMENT {pagina}:{linia} [{motor}] s'esperava {falla or 'cap error'}\n{r.stderr.strip()[-200:]}")
        if nou != text:
            pagina.write_text(nou)
    print(f"{blocs} proves, {errors} errors")
    return bool(errors)


sys.exit(main())
