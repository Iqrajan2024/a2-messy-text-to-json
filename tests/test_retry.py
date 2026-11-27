import unittest
import sys

from pathlib import Path
from unittest.mock import patch

# Ensure project root is available for imports.
sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from schema import Extracted
from extract import ask


class RetryMechanismTests(unittest.TestCase):

    # ==========================================
    # TEST 1: RETRY AFTER INVALID RESPONSE
    # ==========================================

    @patch("extract.call_model")
    def test_retry_after_invalid_response(self, mock_model):

        print("\nTEST 1: RETRY AFTER INVALID RESPONSE")

        # Simulate two Gemini responses.

        mock_model.side_effect = [

            # First response: Invalid experience value.

            '{"job_title": "Python Developer", '
            '"experience_years": "two years"}',

            # Second response: Corrected experience value.

            '{"job_title": "Python Developer", '
            '"experience_years": 2}'
        ]

        # Execute our actual ask() function.

        result = ask(
            prompt="Extract job information.",
            schema=Extracted,
            tries=3
        )

        # Check that the returned data is correct.

        self.assertEqual(
            result.job_title,
            "Python Developer"
        )

        self.assertEqual(
            result.experience_years,
            2.0
        )

        # Verify that two attempts occurred.

        self.assertEqual(
            mock_model.call_count,
            2
        )

        # Check whether validation feedback
        # was included in the second prompt.

        second_message = (
            mock_model.call_args_list[1].args[0]
        )

        self.assertIn(
            "invalid",
            second_message.lower()
        )

        self.assertIn(
            "experience_years",
            second_message
        )

        self.assertIn(
            "valid number",
            second_message
        )

        print("PASS: Invalid response detected.")

        print("PASS: Validation error sent back.")

        print("PASS: Second response validated.")

        print("PASS: Retry mechanism works.")


    # ==========================================
    # TEST 2: MAXIMUM THREE ATTEMPTS
    # ==========================================

    @patch("extract.call_model")
    def test_maximum_three_attempts(self, mock_model):

        print("\nTEST 2: MAXIMUM THREE ATTEMPTS")

        # Every response contains invalid data.

        mock_model.return_value = (
            '{"job_title": "Python Developer", '
            '"experience_years": "two years"}'
        )

        # The application must raise RuntimeError
        # after exhausting all three attempts.

        with self.assertRaisesRegex(
            RuntimeError,
            "after 3 attempts"
        ):

            ask(
                prompt="Extract job information.",
                schema=Extracted,
                tries=3
            )

        # Verify that exactly three attempts occurred.

        self.assertEqual(
            mock_model.call_count,
            3
        )

        print("PASS: Three attempts executed.")

        print("PASS: Maximum retry limit enforced.")

        print("PASS: RuntimeError raised correctly.")


# ==========================================
# TEST EXECUTION
# ==========================================

if __name__ == "__main__":

    unittest.main(verbosity=2)