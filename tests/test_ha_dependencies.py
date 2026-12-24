"""Exercise Home Assistant's dependency loader without installing any packages."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

import homeassistant
from homeassistant import loader, requirements
from homeassistant.core import HomeAssistant
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[1]
HA = Path(homeassistant.__file__).parent
MANIFEST = json.loads((ROOT / "custom_components/local_babyphone/manifest.json").read_text())


def package_names(items):
    return {canonicalize_name(Requirement(item).name) for item in items}


class DependencyTests(unittest.IsolatedAsyncioTestCase):
    def test_no_core_version_overrides(self):
        own = package_names(MANIFEST["requirements"])
        constraints = (HA / "package_constraints.txt").read_text().splitlines()
        core = package_names(line for line in constraints if line and not line.startswith("#"))
        self.assertFalse(own & core, f"Check packages now managed by Core: {own & core}")
        self.assertTrue(own.isdisjoint({"av", "numpy"}))

    async def test_loader_resolves_media_packages_from_stream(self):
        # Exercise the real traversal, even when stream has no configured entry.
        with tempfile.TemporaryDirectory() as config:
            hass = HomeAssistant(config)
            loader.async_setup(hass)
            manager = requirements.RequirementsManager(hass)
            with patch.object(manager, "async_process_requirements", new_callable=AsyncMock) as collect:
                integration = await manager.async_get_integration_with_requirements("local_babyphone")
            self.assertEqual(integration.version, MANIFEST["version"])
            requests = {call.args[0]: call.args[1] for call in collect.await_args_list}
            self.assertEqual(requests["local_babyphone"], MANIFEST["requirements"])
            self.assertTrue({"av", "numpy"} <= package_names(requests["stream"]))

    def test_media_imports_and_card_version(self):
        import av
        import numpy as np
        from custom_components.local_babyphone import const, media

        self.assertEqual(const.VERSION, MANIFEST["version"])
        self.assertTrue(const.FRONTEND_URL.endswith("?v=" + MANIFEST["version"]))
        frame = av.VideoFrame.from_ndarray(np.zeros((12, 16, 3), dtype=np.uint8), format="rgb24")
        self.assertEqual(frame.reformat(format="yuv420p").to_ndarray().shape, (18, 16))
        self.assertIs(media.av, av)
