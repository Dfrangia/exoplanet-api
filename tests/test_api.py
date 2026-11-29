import unittest

from fastapi.testclient import TestClient

from app.main import app


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.client = self.enterContext(TestClient(app))

    def test_home_and_health(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn("Discovery method", home.text)
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_config(self):
        config = self.client.get("/api/config").json()
        self.assertIn("team_name", config)
        self.assertEqual(config["title"], app.title)

    def test_catalog_filter_and_detail(self):
        catalog = self.client.get("/api/planets").json()
        self.assertGreater(len(catalog), 1)
        transit_planets = self.client.get(
            "/api/planets", params={"method": " TRANSIT "}
        ).json()
        self.assertTrue(transit_planets)
        self.assertEqual({planet["discovery_method"] for planet in transit_planets}, {"Transit"})
        self.assertEqual(self.client.get("/api/planets?method=unknown").json(), [])

        planet = transit_planets[0]
        response = self.client.get(f"/api/planets/{planet['id']}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), planet)
        self.assertEqual(self.client.get("/api/planets/unknown-id").status_code, 404)
