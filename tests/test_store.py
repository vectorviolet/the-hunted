"""docs/store/store.yaml is valid, the generated description and checklist are exactly
what pygamine's store tool renders from it, and the tool catches what disagrees with the
repo. The checks are pygamine's (`StoreChecks`); this file only gives them this game."""

from pathlib import Path

from pygamine.devtools.store import StoreConfig
from pygamine.devtools.store_testing import StoreChecks

ROOT = Path(__file__).resolve().parent.parent


class TestStore(StoreChecks):
    config = StoreConfig(root=ROOT)
