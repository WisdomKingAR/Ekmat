"""Save the Param 2 query vectors of the example questions, so they work after the key expires."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402

from app.core.config import Settings  # noqa: E402
from app.core.embed_client import QUERY_INSTRUCTION, SAVED_QUERIES_FILE, Param2Client  # noqa: E402
from app.core.examples import EXAMPLE_QUERIES  # noqa: E402
from app.core.text import clean  # noqa: E402


def main() -> None:
    settings = Settings(upstream_timeout_s=60)
    path = settings.data_dir / SAVED_QUERIES_FILE
    path.unlink(missing_ok=True)  # always ask the model again
    texts = [clean(q) for q in EXAMPLE_QUERIES]
    vectors = Param2Client(settings).embed(texts, "query")
    np.savez(path, texts=np.array(texts), vectors=vectors, instruction=np.array(QUERY_INSTRUCTION))
    print(f"saved {len(texts)} query vectors to {path}")


if __name__ == "__main__":
    main()
