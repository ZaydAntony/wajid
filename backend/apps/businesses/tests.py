from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Business

User = get_user_model()
DATA = {"category": "restaurant", "legal_name": "Test Ltd",
        "physical_address": "Eastleigh, Nairobi"}


class BusinessTests(APITestCase):
    def setUp(self):
        self.a = User.objects.create_user("a", password="Pass#12345", role="business")
        self.b = User.objects.create_user("b", password="Pass#12345", role="business")
        self.admin = User.objects.create_user("adm", password="Pass#12345", role="admin")

    def test_create_sets_owner(self):
        self.client.force_authenticate(self.a)
        r = self.client.post("/business/businesses/", DATA)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Business.objects.get(id=r.data["id"]).owner, self.a)

    def test_list_only_own(self):
        self.client.force_authenticate(self.a)
        self.client.post("/business/businesses/", DATA)
        self.client.force_authenticate(self.b)
        self.assertEqual(len(self.client.get("/business/businesses/").data), 0)

    def test_cannot_see_others(self):
        self.client.force_authenticate(self.a)
        biz_id = self.client.post("/business/businesses/", DATA).data["id"]
        self.client.force_authenticate(self.b)
        self.assertEqual(self.client.get(f"/business/businesses/{biz_id}/").status_code, 404)

    def test_bad_latitude_rejected(self):
        self.client.force_authenticate(self.a)
        r = self.client.post("/business/businesses/", {**DATA, "latitude": "95"})
        self.assertEqual(r.status_code, 400)

    def test_bad_category_rejected(self):
        self.client.force_authenticate(self.a)
        r = self.client.post("/business/businesses/", {**DATA, "category": "spaceship"})
        self.assertEqual(r.status_code, 400)

    def test_admin_blocked(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.get("/business/businesses/").status_code, 403)

    def test_anonymous_blocked(self):
        self.assertEqual(self.client.get("/business/businesses/").status_code, 401)
