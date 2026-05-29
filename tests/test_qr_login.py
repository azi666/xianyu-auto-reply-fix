import unittest

from utils.qr_login import QRLoginManager


class QRLoginCookieTests(unittest.TestCase):
    def test_browser_cookies_use_playwright_url_shape(self):
        manager = QRLoginManager()

        cookies = manager._build_browser_cookies(
            "https://passport.goofish.com/iv/remote/pc/mini_login_check.htm",
            {"foo": "bar"},
        )

        self.assertEqual(cookies[0]["url"], "https://passport.goofish.com")
        self.assertNotIn("path", cookies[0])


    def test_verification_cookies_have_no_path_or_domain_when_url_present(self):
        """Playwright rejects cookies that mix 'url' with 'path' or 'domain'.

        Before the fix, _build_browser_cookies included ``'path': '/'``
        alongside ``'url'``, which made ``context.add_cookies()`` fail
        during the QR-login verification flow.  This test reproduces
        that scenario with a realistic verification URL and multiple
        session cookies, asserting that every cookie carries only
        Playwright-compatible keys.
        """
        manager = QRLoginManager()
        verification_url = (
            "https://passport.goofish.com"
            "/iv/remote/pc/mini_login_check.htm"
            "?appName=goofish&loginScene=loginSceneDefault"
        )
        session_cookies = {
            "cookie2": "abc123def456",
            "_tb_token_": "e7dba38350ab7",
            "unb": "9876543210",
            "sgcookie": "E100RcJvLzM%3D",
        }

        browser_cookies = manager._build_browser_cookies(
            verification_url, session_cookies,
        )

        playwright_allowed_keys = {"name", "value", "url", "domain", "path",
                                   "expires", "httpOnly", "secure", "sameSite"}

        self.assertEqual(len(browser_cookies), len(session_cookies))
        for cookie in browser_cookies:
            self.assertIn("url", cookie)
            self.assertNotIn("path", cookie,
                             "path must not coexist with url in Playwright cookies")
            self.assertNotIn("domain", cookie,
                             "domain must not coexist with url in Playwright cookies")
            self.assertTrue(
                set(cookie.keys()).issubset(playwright_allowed_keys),
                f"unexpected keys: {set(cookie.keys()) - playwright_allowed_keys}",
            )
            self.assertEqual(cookie["url"], "https://passport.goofish.com")
            self.assertIsInstance(cookie["value"], str)


if __name__ == "__main__":
    unittest.main()
