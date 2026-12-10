"""Discord cards post under each site's own name and icon (discord_notify.py, Dec 10, 2026). No network.
Run: python3 -m unittest discover tests
"""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".github", "scripts"))
import discord_notify as dn  # noqa: E402


class SiteIdentity(unittest.TestCase):
    def test_each_site_posts_as_itself(self):
        for site, (name, icon) in dn.SITE_PROFILE.items():
            msg = dn.message(site, {"title": "x"})
            self.assertEqual(msg["username"], name)
            self.assertTrue(icon.startswith("https://") and icon.endswith(".png"))
            self.assertEqual(msg["avatar_url"], icon)
            self.assertNotIn("discord", name.lower())  # Discord rejects webhook names containing "discord"

    def test_unknown_site_keeps_the_webhook_default(self):
        msg = dn.message("Some Other Site", {"title": "x"})
        self.assertEqual(msg, {"embeds": [{"title": "x"}]})


if __name__ == "__main__":
    unittest.main()
