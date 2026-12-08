# Configuration

## Public bionty sources

Bionty maintains a [sources.yaml](https://raw.githubusercontent.com/laminlabs/bionty/main/bionty/base/sources.yaml) listing public sources of each entity.
These sources are curated ([bionty-assets](https://github.com/laminlabs/bionty-assets)) and stored in a [bionty-assets instance](https://lamin.ai/laminlabs/bionty-assets/) to provide fast and reliable access.
Cached sources files are stored at your local `bionty/base/_dynamic/` directory.

## Display public sources

The available and currently used ontologies can also be printed with
`bionty.base.display_available_sources` or `bionty.base.display_currently_used_sources`.

## Structure of the sources.yaml

```yaml
entity: # Bionty entity class name, e.g. CellType
  source: # short name of the source, (CURIE prefix for ontologies) e.g. cl
    organism: # organism common name, (if none applied, use 'all') e.g. human
      version: # version of the source
        url: # "link to the source file"
```

## Default ontologies and versions in sources.yaml

For each entity, the **first source** and its **maximum version** defined in [sources.yaml](https://raw.githubusercontent.com/laminlabs/bionty/main/bionty/base/sources.yaml) is used as default.
To set your own default ontology and version, shift the order of entries.
For example, in the following "doid" used when "organism" is specified as "human":

(highlighted sources are considered the default)

```{code-block} yaml
---
emphasize-lines: 2-6,12-16
---
Disease:
  mondo:
    all:
      2023-02-06:
        source: http://purl.obolibrary.org/obo/mondo/releases/2023-02-06/mondo.owl
      2022-10-11:
        source: http://purl.obolibrary.org/obo/mondo/releases/2022-10-11/mondo.owl
    name: Mondo Disease Ontology
    website: https://mondo.monarchinitiative.org/
  doid:
    human:
      2023-01-30:
        source: http://purl.obolibrary.org/obo/doid/releases/2023-01-30/doid.obo
    name: Human Disease Ontology
    website: https://disease-ontology.org/
  inhouse_diseases:
    human:
      2000-01-01:
        source: http://download-my-diseases.com/releases/2000-01-01/mydiseases.owl
    name: My in-house Disease Ontology
    website: http://my-website.com
```

<br>

We may change the default to "inhouse_diseases" when "organism" is specified as "human", by the following:

```{code-block} yaml
---
emphasize-lines: 2,3,7-9,12-16
---
Disease:
  mondo:
    all:
      2022-10-11:
        source: http://purl.obolibrary.org/obo/mondo/releases/2022-10-11/mondo.owl
      2023-02-06:
        source: http://purl.obolibrary.org/obo/mondo/releases/2023-02-06/mondo.owl
    name: Mondo Disease Ontology
    website: https://mondo.monarchinitiative.org/
  inhouse_diseases:
    human:
      2000-01-01:
        source: http://download-my-diseases.com/releases/2000-01-01/mydiseases.owl
    name: My in-house Disease Ontology
    website: http://my-website.com
  doid:
    human:
      2023-01-30:
        source: http://purl.obolibrary.org/obo/doid/releases/2023-01-30/doid.obo
    name: Human Disease Ontology
    website: https://disease-ontology.org/
```

## Regenerate published Uberon Tissue tables

The 2026-12-07 audit compared all twelve supported Uberon Tissue tables with the direct `part_of` links exposed by Pronto 2.7.4 in each release's OWL. Seven published tables were missing links. The other five, including `2024-03-22`, contained every audited link. Referenced OWL restrictions skipped by Pronto are tracked in [#401](https://github.com/laminlabs/bionty/issues/401).

| Release    | Missing links |
| ---------- | ------------: |
| 2022-08-19 |        11,606 |
| 2023-02-14 |        11,644 |
| 2023-04-19 |         9,231 |
| 2023-09-05 |         9,265 |
| 2024-01-18 |         8,963 |
| 2024-02-20 |         9,163 |
| 2024-05-13 |         9,167 |

For each affected release, use the updated converter to rebuild the DataFrame from the matching OWL. The Tissue accessor loads the published parquet into its cache and `to_pronto()` opens the release's ontology. Write the candidate to a separate directory with the published table's name and Arrow schema.

```python
from pathlib import Path

import bionty.base as bt_base
import pyarrow as pa
import pyarrow.parquet as pq

version = "2023-04-19"
tissue = bt_base.Tissue(source="uberon", version=version)
ontology = tissue.to_pronto()
assert ontology.metadata.data_version == f"releases/{version}"
df = ontology.to_df(
    source=tissue.source,
    include_rel=tissue.include_rel,
    include_id_prefixes=tissue.include_id_prefixes,
)

filename = f"df_all__uberon__{version}__Tissue.parquet"
schema = pq.read_schema(bt_base.settings.dynamicdir / filename)
table = pa.Table.from_pandas(df, schema=schema, preserve_index=True)
candidate = Path("candidates") / filename
candidate.parent.mkdir(exist_ok=True)
pq.write_table(
    table.replace_schema_metadata(schema.metadata), candidate, use_compliant_nested_type=False
)
```

Compare the two tables by ontology ID. Every existing parent must be present in the candidate and the added child-parent pairs must match the missing direct links. Check the names, definitions, and synonym sets as well. Pronto may reorder synonyms.

After review, use `register_source_in_bionty_assets(candidate, source, update=True)` from `bionty.core._source` in the `laminlabs/bionty-assets` instance. Select the `bionty.Tissue` Source with organism `all`, name `uberon`, and the matching version. A fresh Tissue accessor synchronizes its local parquet with the replacement at the same key. See [Refreshing imported Tissue parents](docs/public-ontologies.md#refreshing-imported-tissue-parents) for databases that already imported the release.
