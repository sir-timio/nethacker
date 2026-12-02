"""Choose a frozen NetHack engine using only the player's displayed identity."""

import importlib
import json
import os
import sys
import tempfile
from pathlib import Path

from identity import attributes_identity, identity

ROOT = Path(__file__).resolve().parent
ROUTES = json.loads((ROOT / "routing.json").read_text())
os.environ.setdefault("NUMBA_CACHE_DIR", str(Path(tempfile.gettempdir()) / f"portfolio-numba-{os.getpid()}"))


class Portfolio:
    def reset(self, initial_observation):
        self.driver = None
        self.character = identity(initial_observation)
        self.probe_step = 0
        if self.character and self.character.count("-") == 3:
            self._start(initial_observation)

    def _start(self, observation):
        self.engine_name = ROUTES["identities"].get(self.character, "general")
        engine = ROUTES["engines"][self.engine_name]
        sys.path.insert(0, str(ROOT / "engines" / engine["folder"]))
        if "profile" in engine:
            importlib.import_module(engine["profile"]).apply(self.character)
        module = importlib.import_module(engine["module"])
        self.driver = getattr(module, engine.get("factory", "AutoAscendDriver"))()
        self.driver.reset(observation)

    def act(self, observation):
        if self.driver is None:
            from nle import nethack as nh
            from nle.nethack import actions
            if self.probe_step == 0:
                self.probe_step = 1
                return nh.ACTIONS.index(actions.Command.ATTRIBUTES)
            if self.probe_step == 1:
                self.character = attributes_identity(observation) or self.character
                self.probe_step = 2
                return nh.ACTIONS.index(actions.Command.ESC)
            self._start(observation)
        return self.driver.act(observation)

    def close(self):
        if self.driver is not None:
            self.driver.close()


def make_agent():
    return Portfolio()
