from app.core.text import slug
from app.corpus.fields import SEASONS
from app.corpus.store import Corpus


def build_options(corpus: Corpus | None) -> dict:
    rows = corpus.rows if corpus else []

    def pairs(attribute: str, label: str) -> list[dict]:
        names = {slug(getattr(r, attribute)): getattr(r, attribute) for r in rows if slug(getattr(r, attribute))
                 and not getattr(r, attribute).strip().isdigit()}  # junk codes such as 9999
        return [{"id": key, label: names[key]} for key in sorted(names, key=lambda k: names[k])]

    present = {r.season for r in rows}
    return {
        "districts": pairs("district", "name"),
        "crops": pairs("crop", "nameEn"),
        "seasons": [s for s in SEASONS if s in present],
        "queryTypes": pairs("query_type", "nameEn"),
    }
