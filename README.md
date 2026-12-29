# Brazil · NOAA CPC precipitation maps

Use NOAA’s observed and forecast rainfall maps for Brazil to assess agricultural exposure. The US designation refers to the publisher.

**Climate and water** · Python 3.11 · [Portfolio index](https://github.com/pedronipalhares/br-slaughter-ibge-extractor/tree/portfolio)

> **Download verified** · The live run produced 10 local file(s) and passed the runner’s output checks. This confirms retrieval at test time. It does not establish that every historical period is complete.

## Data and method

**Source** — `www.cpc.ncep.noaa.gov`

1. [us_cpc_precipitation_maps](extractors/us_cpc_precipitation_maps.py) → `maps/CPC/Brazil/**/*`.

**Implementation guide** — [`download_image()`](extractors/us_cpc_precipitation_maps.py#L120) · [`run()`](extractors/us_cpc_precipitation_maps.py#L147)

## Installation

Use an isolated environment. The commands below use macOS or Linux.

```sh
git clone https://github.com/pedronipalhares/us-cpc-precipitation-maps-extractor.git
cd us-cpc-precipitation-maps-extractor
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Access and configuration

The code does not require an API key. Access remains subject to the source provider’s terms and availability.

## Run and verify

```sh
python -m unittest -v
python run.py --check
python run.py
```

The tests load the source modules with outbound connections disabled and check local file writes, empty results, path containment and log redaction. The second command prints the [execution plan](source.json) without downloading data. The final command runs the pipeline.

## Outputs

Look under `assets/`. The runner checks for populated files and reports how many were written during this run. A prior file can remain available when the source has no update. Check observation dates before using it.

| File or pattern | Fields and units |
| --- | --- |
| `maps/CPC/Brazil/**/*` | Forecast or observation images |

## Inspect a result

Run this from the repository root after a successful refresh.

```python
from pathlib import Path

for image in sorted(Path("assets").rglob("*")):
    if image.is_file():
        print(image.name, image.stat().st_size)
```

## Troubleshooting and reproducibility

- **Access error** — Check the provider’s availability and your access rights. For HTTP 429, wait before retrying. Keep certificate verification enabled.
- **Empty or changed output** — Compare the source release with the expected fields above. Review the parser before filling gaps or treating missing values as zero.
- **Revision history** — Archive dated copies outside Git and record the retrieval date and source release. Re-running the same query can revise prior periods.

The repository tracks code and declared reference files. Credentials, local inputs, downloaded data, logs and virtual environments stay out of Git. Review the original provider’s terms before sharing derived data.
