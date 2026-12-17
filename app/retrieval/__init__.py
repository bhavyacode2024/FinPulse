"""Retrieval package.

macOS note: faiss-cpu and torch (used by sentence-transformers) each bundle their own OpenMP
runtime (libomp). Loading both in one process makes the second one abort with
"OMP: Error #15 ... libomp already initialized". Setting KMP_DUPLICATE_LIB_OK lets them coexist.
This is a widely used but officially "unsupported" workaround; it is acceptable here because
FAISS runs single-threaded (see vector_index.py) and we only do small-scale inference.
It must be set before either library initialises OpenMP, so it lives at package import time.
"""

import os

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
