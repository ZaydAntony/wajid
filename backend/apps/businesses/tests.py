from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Business

User = get_user_model()

URL = "/businesses/"
DATA = {
    "category": "restaurant",
    "trading_name": "Test Business",
    "street": "Test Street",
    "area": "Test Area",
    "city": "Nairobi",
}
FAKE_RESULT = (Decimal("-1.288100"), Decimal("36.823300"), "street")


class BusinessTests(APITestCase):
    def setUp(self):
        # The geocoder is faked, so these tests never use the internet
        patcher = patch("apps.businesses.serializers.get_coordinates", return_value=FAKE_RESULT)
        self.geocoder = patcher.start()
        self.addCleanup(patcher.stop)

        self.a = User.objects.create_user("a", password="Pass#12345", role="business")
        self.b = User.objects.create_user("b", password="Pass#12345", role="business")
        self.admin = User.objects.create_user("adm", password="Pass#12345", role="admin")

    def create(self, **extra):
        return self.client.post(URL, {**DATA, **extra})

    # --- who can do what ---
    def test_create_sets_owner(self):
        self.client.force_authenticate(self.a)
        response = self.create()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Business.objects.get(id=response.data["id"]).owner, self.a)

    def test_list_only_own(self):
        self.client.force_authenticate(self.a)
        self.create()
        self.client.force_authenticate(self.b)
        self.assertEqual(len(self.client.get(URL).data), 0)

    def test_cannot_see_others(self):
        self.client.force_authenticate(self.a)
        business_id = self.create().data["id"]
        self.client.force_authenticate(self.b)
        self.assertEqual(self.client.get(f"{URL}{business_id}/").status_code, 404)

    def test_admin_blocked(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.get(URL).status_code, 403)

    def test_anonymous_blocked(self):
        self.assertEqual(self.client.get(URL).status_code, 401)

    def test_cannot_register_as_admin(self):
        self.client.post("/auth/users/", {
            "username": "evil", "password": "Strong#Pass123",
            "email": "e@x.com", "role": "admin",
        })
        user = User.objects.filter(username="evil").first()
        self.assertTrue(user is None or user.role == "business")

    # --- validation ---
    def test_bad_category_rejected(self):
        self.client.force_authenticate(self.a)
        self.assertEqual(self.create(category="spaceship").status_code, 400)

    def test_area_and_city_required(self):
        self.client.force_authenticate(self.a)
        response = self.client.post(URL, {"category": "restaurant", "trading_name": "X"})
        self.assertEqual(response.status_code, 400)

    def test_trading_name_required(self):
        self.client.force_authenticate(self.a)
        self.assertEqual(self.create(trading_name="").status_code, 400)

    # --- address and location ---
    def test_physical_address_is_built_without_repeats(self):
        self.client.force_authenticate(self.a)
        response = self.create(county="Nairobi")
        self.assertEqual(response.data["physical_address"], "Test Street, Test Area, Nairobi, Kenya")

    def test_server_generates_coordinates(self):
        self.client.force_authenticate(self.a)
        response = self.create()
        self.assertEqual(response.data["latitude"], "-1.288100")
        self.assertEqual(response.data["longitude"], "36.823300")
        self.assertEqual(response.data["location_accuracy"], "street")

    def test_client_cannot_set_coordinates(self):
        self.client.force_authenticate(self.a)
        response = self.create(latitude="10", longitude="10")
        self.assertEqual(response.data["latitude"], "-1.288100")

    def test_geocode_failure_saves_without_location(self):
        self.geocoder.return_value = None
        self.client.force_authenticate(self.a)
        response = self.create()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["location_accuracy"], "none")
        self.assertIsNone(response.data["latitude"])

    def test_address_change_looks_up_location_again(self):
        self.client.force_authenticate(self.a)
        business_id = self.create().data["id"]
        self.client.patch(f"{URL}{business_id}/", {"area": "Other Area"})
        self.assertEqual(self.geocoder.call_count, 2)

    def test_other_change_does_not_look_up_location(self):
        self.client.force_authenticate(self.a)
        business_id = self.create().data["id"]
        self.client.patch(f"{URL}{business_id}/", {"phone": "0711111111"})
        self.assertEqual(self.geocoder.call_count, 1)

    # --- owner's exact pin ---
    def test_set_location_pins(self):
        self.client.force_authenticate(self.a)
        business_id = self.create().data["id"]
        response = self.client.post(
            f"{URL}{business_id}/set-location/",
            {"latitude": -1.2911234567, "longitude": 36.8201234567},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["location_accuracy"], "pinned")
        self.assertEqual(response.data["latitude"], "-1.291123")

    def test_set_location_rejects_bad_values(self):
        self.client.force_authenticate(self.a)
        business_id = self.create().data["id"]
        response = self.client.post(
            f"{URL}{business_id}/set-location/",
            {"latitude": 95, "longitude": 36.8}, format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_cannot_set_location_for_others(self):
        self.client.force_authenticate(self.a)
        business_id = self.create().data["id"]
        self.client.force_authenticate(self.b)
        response = self.client.post(
            f"{URL}{business_id}/set-location/",
            {"latitude": -1.29, "longitude": 36.82}, format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_address_edit_keeps_pin(self):
        self.client.force_authenticate(self.a)
        business_id = self.create().data["id"]
        self.client.post(
            f"{URL}{business_id}/set-location/",
            {"latitude": -1.29, "longitude": 36.82}, format="json",
        )
        response = self.client.patch(f"{URL}{business_id}/", {"area": "Other Area"})
        self.assertEqual(response.data["location_accuracy"], "pinned")
        self.assertEqual(self.geocoder.call_count, 1)

    # --- delete ---
    def test_owner_can_delete_plain_business(self):
        self.client.force_authenticate(self.a)
        business_id = self.create().data["id"]
        self.assertEqual(self.client.delete(f"{URL}{business_id}/").status_code, 204)


class NearbyTests(APITestCase):
    def setUp(self):
        owner = User.objects.create_user("o", password="Pass#12345", role="business")
        Business.objects.create(
            owner=owner, category="restaurant", trading_name="Near",
            area="Test Area", city="Nairobi",
            latitude=Decimal("-1.274000"), longitude=Decimal("36.850000"),
        )
        Business.objects.create(
            owner=owner, category="butchery", trading_name="Far",
            area="Far Area", city="Mombasa",
            latitude=Decimal("-4.040000"), longitude=Decimal("39.660000"),
        )

    def test_nearby_returns_only_close_businesses(self):
        response = self.client.get("/map/nearby/?lat=-1.27&lng=36.85&radius_km=10")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([b["trading_name"] for b in response.data], ["Near"])

    def test_nearby_requires_lat_and_lng(self):
        self.assertEqual(self.client.get("/map/nearby/").status_code, 400)

    def test_map_lists_all_with_location(self):
        self.assertEqual(len(self.client.get("/map/businesses/").data), 2)