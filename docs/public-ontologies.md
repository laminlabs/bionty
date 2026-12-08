# Public biological ontologies

Bionty gives you a single API for public ontologies, served from S3 with high availability and low latency.[^outages]

## Modeling public ontologies

A biological entity type (e.g., `Organism`) is a variable that takes values from a vocabulary of terms with biological meaning:

1. There are different roughly equivalent vocabularies for the same entity type. For example, one can describe organism with the vocabulary of the scientific names, the vocabulary of the common names, or the vocabulary of ontology IDs for the same organism.
2. There are different versions & sources of these vocabularies.
3. Terms in the vocabularies have different granularity, and are often hierarchical.

Often, vocabularies are based on a given version of a public reference ontology, but contain additional “custom” terms corresponding to "new knowledge" absent from reference ontologies. For example, new cell types or states, or new synthetic genes. If you face this situation, read how to extend public ontologies with in-house terms: {doc}`docs:manage-ontologies`.

The central {class}`~bionty.base.PublicOntology` class models 3 of the 4 above-mentioned properties of biological entity types:

1. Every `PublicOntology` object comes with a table of terms in which each column corresponds to an alternative vocabulary for the entity.
2. Every table is versioned & has a tracked reference source (typically, a public ontology).
3. Most tables have a children column that allows mapping hierarchies.

## Refreshing imported Tissue parents

After a corrected Tissue table is published, create a fresh public ontology accessor to synchronize its on-disk cache. If your Source uses a separately stored DataFrame artifact, update that reference first. For a database that imported the **full** Uberon `2023-04-19` release, verify that the reference lists lung as a parent of lobe of lung, then import the same source again to add the missing links.

```python
import bionty as bt

source = bt.Source.get(
    entity="bionty.Tissue", organism="all", name="uberon", version="2023-04-19"
)
reference = bt.Tissue.public(source=source).to_dataframe()
assert "UBERON:0002048" in reference.loc["UBERON:0000101", "parents"]
bt.Tissue.import_source(source)
```

`import_source` imports the entire release. If you curate a subset, refresh the parent links for those terms separately.

## Public ontology guides

The guides cover the following entity types:

- {doc}`docs:gene` - [Ensembl](https://ensembl.org), [NCBI Gene](https://www.ncbi.nlm.nih.gov/gene)
- {doc}`docs:protein` - [Uniprot](https://www.uniprot.org/)
- {doc}`docs:organism` - [Ensembl Species](https://useast.ensembl.org/info/about/species.html). [NCBI Taxonomy](https://www.ncbi.nlm.nih.gov/taxonomy)
- {doc}`docs:cell_line` - [Cell Line Ontology](https://github.com/CLO-ontology/CLO)
- {doc}`docs:cell_type` - [Cell Ontology](https://obophenotype.github.io/cell-ontology)
- {doc}`docs:cell_marker` - [CellMarker](http://xteam.xbio.top/CellMarker)
- {doc}`docs:tissue` - [Uberon](http://obophenotype.github.io/uberon)
- {doc}`docs:disease` - [Mondo](https://mondo.monarchinitiative.org), [Human Disease](https://disease-ontology.org), [ICD](https://www.who.int/standards/classifications/classification-of-diseases)
- {doc}`docs:phenotype` - [Human Phenotype](https://hpo.jax.org/app), [Phecodes](https://phewascatalog.org/phecodes_icd10), [PATO](https://github.com/pato-ontology/pato), [Mammalian Phenotype](http://obofoundry.org/ontology/mp.html), [Zebrafish Phenotype](http://obofoundry.org/ontology/zp.html)
- {doc}`docs:pathway` - [Gene Ontology](https://bioportal.bioontology.org/ontologies/GO), [Pathway Ontology](https://bioportal.bioontology.org/ontologies/PW)
- {doc}`docs:experimental_factor` - [Experimental Factor Ontology](https://www.ebi.ac.uk/ols/ontologies/efo)
- {doc}`docs:developmental_stage` - [Human Developmental Stages](https://github.com/obophenotype/developmental-stage-ontologies/wiki/HsapDv), [Mouse Developmental Stages](https://github.com/obophenotype/developmental-stage-ontologies/wiki/MmusDv)
- {doc}`docs:ethnicity` - [Human Ancestry Ontology](https://github.com/EBISPOT/hancestro)

You can see all supported ontology versions [here](https://github.com/laminlabs/bionty/blob/main/bionty/base/sources.yaml).

```{toctree}
:maxdepth: 1
:hidden:

gene
protein
organism
cell_line
cell_type
cell_marker
tissue
disease
phenotype
pathway
experimental_factor
developmental_stage
ethnicity
```

[^outages]: Given some of the original ontology services are slow or sometimes down.
