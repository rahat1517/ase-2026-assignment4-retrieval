import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from retrieval.search import load_retriever


@pytest.fixture(scope="session")
def retriever():
    return load_retriever()
