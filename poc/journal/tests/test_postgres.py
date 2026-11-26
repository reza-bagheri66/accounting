from django.db import connection
from django.test import SimpleTestCase


class PostgreSQLRuntimeGateTests(SimpleTestCase):
    databases = {"default"}

    def test_runtime_is_postgresql_and_server_version_is_reported(self):
        self.assertEqual(connection.vendor, "postgresql")
        with connection.cursor() as cursor:
            cursor.execute("SHOW server_version_num")
            version_num = int(cursor.fetchone()[0])
        self.assertGreaterEqual(version_num, 180000)
        self.assertLess(version_num, 190000)
