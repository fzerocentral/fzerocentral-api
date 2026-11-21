from rest_framework.test import APITestCase


class FZCAPITestCase(APITestCase):
    maxDiff = None

    def assert_dict_equal(self, d1, d2):
        """
        Compared to assertDictEqual(), this breaks up each key/value into a
        separate assertion so it's easier to see what the difference is.
        """
        for key, value in d1.items():
            self.assertIn(
                key,
                d2,
                msg=(
                    f"Key {key} is in the first dict, but not in the second."
                    f" They should have the same keys."
                ),
            )

            if isinstance(value, list):
                # Ideally we'd have a message prefix for this assertion, but
                # we can only replace the message, not prefix it...
                self.assertListEqual(value, d2[key])
            elif isinstance(value, dict):
                self.assert_dict_equal(value, d2[key])
            else:
                self.assertEqual(
                    value,
                    d2[key],
                    msg=(
                        f"First dict has value {value},"
                        f" second has value {d2[key]}."
                    ),
                )

        for key in d2.keys():
            self.assertIn(
                key,
                d1,
                msg=(
                    f"Key {key} is in the second dict, but not in the first."
                    f" They should have the same keys."
                ),
            )
