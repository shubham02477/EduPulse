from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AccountAuthTests(TestCase):
    def test_register_and_redirect_to_dashboard(self):
        response = self.client.post(reverse("accounts:register"), {
            "username": "shubham_test",
            "first_name": "Shubham",
            "last_name": "Parmar",
            "email": "shubham_test@example.com",
            "password1": "StrongPass!2026",
            "password2": "StrongPass!2026",
        })
        self.assertRedirects(response, reverse("analytics:dashboard"))
        self.assertTrue(User.objects.filter(username="shubham_test").exists())

    def test_duplicate_email_rejected(self):
        User.objects.create_user(username="u1", email="dup@example.com", password="StrongPass!2026")
        response = self.client.post(reverse("accounts:register"), {
            "username": "u2",
            "first_name": "Two",
            "last_name": "User",
            "email": "DUP@example.com",
            "password1": "StrongPass!2026",
            "password2": "StrongPass!2026",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="u2").exists())
