# Laboratori i normes

El laboratori és el de la guia [SQL segur](https://diegogonzalez48.github.io/SQL-Segur/): dos motors en contenidors, amb la mateixa base de dades i
sense cap port obert a la xarxa.

## 1. Què necessites

| Element | Per a què | Activitats |
| --- | --- | --- |
| MV Ubuntu 26.04 amb Docker i Python 3 (te la dona el professorat; 8 GB de RAM a l'equip) | Executar els motors | A1, A4–A9 |
| [DBeaver Community](https://dbeaver.io/) i [pgAdmin 4](https://www.pgadmin.org/) | Eines gràfiques | A1, A4–A9 |
| [draw.io](https://www.diagrams.net/) | Diagrames | A2, A3 |
| Git | Guardar els guions | A4–A9 |

Per instal·lar Docker pel teu compte: [Docker CE segur](https://diegogonzalez48.github.io/Docker-CE-Segur/).

## 2. Engegar-lo

```bash
$ git clone https://github.com/diegogonzalez48/SQL-Segur.git
$ cd SQL-Segur/exemples
$ ./prepara.sh
```

El guió crea una clau d'administrador aleatòria a `clau_admin.txt`, engega PostgreSQL i MariaDB i hi carrega la base `empresa`.

=== "PostgreSQL"

    ```bash
    $ docker compose exec postgres psql -U postgres empresa
    ```

=== "MariaDB"

    ```bash
    $ docker compose exec mariadb sh -c 'mariadb -uroot -p"$(cat /run/secrets/clau_admin)" empresa'
    ```

| Vull… | Ordre |
| --- | --- |
| Executar un guió meu | `docker compose exec -T postgres psql -U postgres -v ON_ERROR_STOP=1 empresa < guio.sql` |
| Tornar la base `empresa` al principi | `python3 demos/demo.py --carrega` |
| Aturar-ho | `docker compose stop` |
| Esborrar-ho tot, dades incloses | `docker compose down -v` |

`-T` cal quan entra o surt un fitxer.

## 3. Connectar DBeaver o pgAdmin

| Camp | PostgreSQL | MariaDB |
| --- | --- | --- |
| Servidor | `127.0.0.1` | `127.0.0.1` |
| Port | 5432 | 3306 |
| Base | `empresa` | `empresa` |
| Usuari | `postgres` | Un usuari creat per a l'aula |
| Contrasenya | La de `clau_admin.txt` | La que hi posis |

A MariaDB, `root` només pot entrar des de dins del contenidor. Per a l'eina gràfica, crea-hi un usuari:

```sql title="MariaDB, com a root"
CREATE USER 'aula'@'%' IDENTIFIED BY 'una-frase-llarga-teva';
GRANT ALL ON empresa.* TO 'aula'@'%';
```

El `%` és acceptable aquí perquè el port només escolta a `127.0.0.1`. Els permisos a fons són de 0377.

Si els motors són en una MV i DBeaver a l'equip amfitrió, obre un túnel en lloc d'exposar el port:

```bash
$ ssh -L 5432:127.0.0.1:5432 -L 3306:127.0.0.1:3306 usuari@adreca-de-la-mv
```

## 4. La base `empresa`

| Taula | Files | Columnes |
| --- | --- | --- |
| `departaments` | 5 | `id`, `nom`, `pressupost` |
| `empleats` | 10 | `id`, `nom`, `usuari`, `departament_id`, `cap_id`, `sou`, `data_alta` |
| `equips` | 8 | `id`, `nom`, `tipus`, `empleat_id` |
| `tiquets` | 9 | `id`, `empleat_id`, `assumpte`, `prioritat`, `estat`, `creat_el`, `tancat_el` |
| `accessos` | 12 | `id`, `usuari`, `ip`, `moment`, `resultat` |

`accessos` no està lligada a `empleats` a propòsit: hi ha intents amb usuaris que no existeixen.

## 5. Normes

!!! danger "Dades i ètica"
    1. **Cap dada personal real**: ni noms de companys, ni telèfons, ni correus. Si et cal més gent, inventa-la.
    2. Cap contrasenya dins d'un guió, d'una captura ni d'un repositori. `clau_admin.txt` no es puja mai a Git.
    3. Els ports, només a `127.0.0.1`.
    4. Les proves d'injecció SQL (A8) es fan només al teu laboratori.
    5. No et connectis a la base d'un company sense permís, encara que puguis.

## 6. Bones pràctiques

- **Tot en guions**: si no es pot tornar a executar, no compta. Numera'ls (`01-crea.sql`, `02-dades.sql`…).
- `BEGIN` abans de canviar dades, i mira el resultat abans del `COMMIT`.
- Paraules clau en majúscules, noms en minúscules, sense accents ni espais (`data_alta`).
- Un comentari diu **per què**, no què.
- Una base per a cada cosa: `empresa` per a consultes i la teva pròpia per a la pràctica de disseny.

## 7. Plantilla de l'informe

Cada pràctica es lliura amb els guions `.sql` i un informe: objectiu, entorn i versions, procediment (pas, ordre, comprovació), proves amb casos que han
de fallar, incidències, documentació consultada i declaració d'ús d'IA.
