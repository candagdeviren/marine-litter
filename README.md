# Marine Litter Reporting, Cleanup and Monitoring System (Marmaris)

GMT352 Geographical Information Systems, Final Project. Remzi Can Dağdeviren (2210674007)

A PostGIS database that connects citizen litter reports, municipal cleanup tasks and shoreline surveys.
It supports **SDG 14.1.1b (plastic debris density)**.

## Content
| Folder / file | Description |
|---|---|
| `GMT352_Final_Report.docx` | Final report |
| `sql/01_schema.sql` | Tables, constraints, indexes, one trigger (nearest segment) |
| `sql/02_real_data.sql` | Real data: 530 coastal segments, 338 facilities (OpenStreetMap) |
| `sql/03_synthetic_data.sql` | Artificial data: 250 users, 600 reports, 250 tasks, 400 surveys, reward points |
| `sql/04_queries.sql` | Seven sample queries |
| `diagrams/` | ER, use-case, state-machine and sequence diagrams |
| `py/` | Scripts that built the data, diagrams and map |

## How to run
Requires PostgreSQL with PostGIS.

```bash
createdb litterdb
psql -d litterdb -f sql/01_schema.sql
psql -d litterdb -f sql/02_real_data.sql
psql -d litterdb -f sql/03_synthetic_data.sql
psql -d litterdb -f sql/04_queries.sql
```

In pgAdmin, open each file in the Query Tool of `litterdb` and run them in the same order.
`01_schema.sql` deletes and recreates the schema `litter`. All tables are in this schema.

To build the data again, save the OpenStreetMap extract as `data/marmaris_bodrum_osm.json`, then run
`py/build_real.py` and `py/build_synthetic.py` from the main folder.

## Data note
Reports, tasks, surveys and users are **artificial**. Query results are not real findings about Marmaris.
Coastline and facility data: © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).
