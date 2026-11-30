# Expulsion orders around the 2017 Danish reform

Code for a descriptive study of expulsion orders issued to foreign nationals
convicted in Denmark, before and after the 2017 reform of the Aliens Act. It
builds the data from Danish administrative registers and produces every figure
and table in the paper.

## Data access

The data are Statistics Denmark (DST) registers and the Danish National
Police's expulsion order data (PAC), available only on DST's research servers
through an authorised project. No data or results are included in this
repository.

| Source | Content |
|--------|---------|
| BEF, FAIN | Population register: residence, citizenship, family |
| VNDS, BEFBOP | Migration register and addresses: date of first appearance |
| BFL | Monthly employment |
| PAC | Expulsion orders (entry bans) |
| Conviction data | Final convictions from KRAF, KRSI and KRAN, built with [dk-convictions](https://github.com/manselans/dk-convictions) |

## Setup

Requires Python ≥ 3.8.

```
pip install -e .
cp local_paths.example.py local_paths.py
```

Edit `local_paths.py` so that `dst` points to the DST register files and
`crime` to the conviction data.

## Running

```
python scripts/collect_data.py     # build intermediate files in temp/
python scripts/run_analysis.py     # write the CSV behind each figure and table to output/
python scripts/visualize.py        # draw figures and tables from the CSVs
```

`collect_data.py` skips steps whose output already exists; add `--overwrite` to
rebuild. Figures are saved in the formats set by `FORMATS` in
`src/reform/visualization/style.py`.

Counts of one or two persons are suppressed in all output, as required by DST.

## Structure

```
src/reform/
  etl/             data collection: population, convictions and orders, presence, employment
  analysis/        analysis sample; one module per figure and table, writing CSVs
  visualization/   one module per figure and table, drawing from the CSVs
  lookups/         country groups
  config.py        paths
  defaults.py      years, reform year, before/after periods, suppression
scripts/           entry points
```

| Output | Content |
|--------|---------|
| `figure_1` | Convictions with a prison sentence, with and without an expulsion order, by year |
| `figure_2` | Orders and convictions by citizenship group |
| `figure_3` | Offences |
| `figure_4` | Sentence lengths |
| `figure_5` | Share of convictions with an order, by group |
| `figure_6` | Presence in Denmark around the order |
| `figure_a1` | As `figure_5`, MENAPT citizens only |
| `table_a1` | Characteristics of the convicted, by order and period |

## License

MIT; see `LICENSE`.
