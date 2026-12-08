from io import BytesIO
from pathlib import Path

from bionty.base._ontology import Ontology
from bionty.base.dev._io import s3_bionty_assets


def test_ontology():
    localpath = s3_bionty_assets("ontology_all__pw__7.79__Pathway")

    try:
        onto = Ontology(localpath)
        assert onto.get_term("PW:0000014").name == "neurodegenerative pathway"

        df = onto.to_df(source="pw", include_id_prefixes={"pw": ["PW"]})
        assert df.shape == (2647, 4)
        assert df.index.name == "ontology_id"

    finally:
        if Path(localpath).exists:
            Path(localpath).unlink()


def test_to_df_includes_only_direct_matching_parents():
    ontology = Ontology(
        BytesIO(
            b"""format-version: 1.4
ontology: uberon

[Typedef]
id: part_of
name: part of
is_transitive: true

[Term]
id: UBERON:1
name: lobe
is_a: UBERON:2
relationship: part_of UBERON:3
relationship: part_of OTHER:1

[Term]
id: UBERON:2
name: organ part

[Term]
id: UBERON:3
name: lung
relationship: part_of UBERON:4

[Term]
id: UBERON:4
name: respiratory system

[Term]
id: OTHER:1
name: external term
relationship: part_of OTHER:missing
"""
        )
    )
    df = ontology.to_df(
        source="uberon",
        include_rel="part_of",
        include_id_prefixes={"uberon": ["UBERON:"]},
    )

    assert set(df.loc["UBERON:1", "parents"]) == {"UBERON:2", "UBERON:3"}
