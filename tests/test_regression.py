import sys
import unittest
from types import ModuleType, SimpleNamespace
from unittest.mock import patch, AsyncMock

import yaml


class Response:
    def __init__(self, status=200, text="", body=b"", headers=None):
        self.status, self.text, self.body = status, text, body


pkg = ModuleType("test_listing")
pkg.__path__ = ["custom_components/listing_homeassistant"]
with patch.dict(sys.modules, {
    "test_listing": pkg,
    "homeassistant.components.http": SimpleNamespace(HomeAssistantView=object),
    "homeassistant.core": SimpleNamespace(HomeAssistant=object),
    "aiohttp": SimpleNamespace(web=SimpleNamespace(Response=Response)),
}):
    from test_listing import download


class TestDownload(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.data = {"devices": [{"name": "Écran"}, {"name": "A"}],
                     "scripts": [{"entity_id": "script.private"}]}
        self.hass = SimpleNamespace(
            data={download.DOMAIN: {"entry": SimpleNamespace(data=self.data)}},
            async_add_executor_job=AsyncMock(side_effect=lambda fn: fn()))
        self.view = download.ListingDownloadView(self.hass)
        self.req = SimpleNamespace(query={"section": "devices"})

    async def test_authenticated_section_only(self):
        self.assertTrue(self.view.requires_auth)
        response = await self.view.get(self.req)
        content = yaml.safe_load(response.body)["listing_home_assistant"]
        self.assertEqual(content["total"], 2)
        self.assertEqual(content["devices"][0]["name"], "A")
        self.assertNotIn("scripts", content)
        self.assertEqual(self.data["devices"][0]["name"], "Écran")

    async def test_unavailable(self):
        self.hass.data.clear()
        self.assertEqual((await self.view.get(self.req)).status, 404)
        self.hass.async_add_executor_job.assert_not_called()

    async def test_error_does_not_expose_details(self):
        self.hass.async_add_executor_job.side_effect = ValueError("private-marker")
        with self.assertLogs(download._LOGGER, level="ERROR") as logs:
            response = await self.view.get(self.req)
        self.assertEqual(response.status, 500)
        self.assertNotIn("private-marker", response.text)
        self.assertNotIn("private-marker", str(logs.output))
