"""docs/store/store.yaml is valid, the generated description and checklist are exactly
what pygamine's store tool renders from it, and the tool catches what disagrees with the
repo. The checks are pygamine's (`StoreChecks`); this file only gives them this game."""

from pygamine.devtools.store_testing import StoreChecks
from store_config import load_config


class TestStore(StoreChecks):
    config = load_config()
