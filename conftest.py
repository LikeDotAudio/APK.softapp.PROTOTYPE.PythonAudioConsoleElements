# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""Install the mock importer once, for the whole tree, before collection.

WHY THIS EXISTS

This tree imports seven sibling packages that are not in this repository --
`oaGui`, `oaConfigurationManager`, `oaStyle`, `oaLogging`, `oaComBroker`,
`oaStateCache` and `loguru`. `mock_init.py` already stands in for all of them:
it installs a `MetaPathFinder` on `sys.meta_path` that manufactures a module for
any name under those prefixes.

**Nothing imported it.** The finder is installed as an import side-effect at the
bottom of that file, and `grep -rl mock_init` across this tree matched only
`mock_init.py` itself. So pytest collected 18 tests and reported **34 collection
errors**, every one of them a `ModuleNotFoundError` for a package the mock was
written to supply. A suite that collects a quarter of its files and exits 0 is
the lane the Soft Apps audit warns about.

`conftest.py` is the right home for it because pytest imports conftest before it
imports any test module -- which is the one ordering that makes an import-time
meta-path hook work. A per-file `import mock_init` at the top of 69 files would
also work and would be 69 places to forget.

THIS TREE IS FIRST-PARTY, NOT VENDORED. It is filed under a folder named after a
12 KB tidying script it shares no import with; see PLAN-119.01 and PLAN-119.03.
It is a READ-ONLY SNAPSHOT in this repository: the seven packages above live
where its siblings live, and `pip install` cannot resolve them here. Do not spend
a day trying.
"""
import sys
from pathlib import Path

# The tree imports its own modules by bare name, so its root has to be importable.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import mock_init  # noqa: F401  -- imported for the meta_path hook it installs
