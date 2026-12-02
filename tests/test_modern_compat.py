import json
import unittest

from turbolist3r import BaiduEnum, CrtSearch, GoogleEnum, PassiveDNS


class ModernCompatibilityTests(unittest.TestCase):
    def test_baidu_missing_response_returns_empty_links(self):
        enum = BaiduEnum("google.com", silent=True, verbose=False)

        links = enum.extract_domains(None)

        self.assertEqual([], links)
        self.assertEqual([], enum.subdomains)

    def test_google_error_check_accepts_non_text_response(self):
        enum = GoogleEnum("google.com", silent=True, verbose=False)

        self.assertTrue(enum.check_response_errors(None))

    def test_crtsh_json_extracts_names_and_ignores_wildcards(self):
        enum = CrtSearch("google.com", silent=True, verbose=False)
        response = json.dumps(
            [
                {
                    "common_name": "www.google.com",
                    "name_value": "mail.google.com\n*.wildcard.google.com\nnot-google.example",
                },
                {"name_value": "WWW.GOOGLE.COM"},
            ]
        )

        enum.extract_domains(response)

        self.assertEqual(["www.google.com", "mail.google.com"], enum.subdomains)

    def test_passivedns_extracts_hackertarget_hostsearch_csv(self):
        enum = PassiveDNS("google.com", silent=True, verbose=False)
        response = "\n".join(
            [
                "www.google.com,142.250.190.4",
                "mail.google.com,142.250.190.5",
                "google.com,142.250.190.6",
                "example.com,192.0.2.1",
            ]
        )

        enum.extract_domains(response)

        self.assertEqual(["www.google.com", "mail.google.com"], enum.subdomains)


if __name__ == "__main__":
    unittest.main()
