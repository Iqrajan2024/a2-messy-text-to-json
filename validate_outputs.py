import json
from pathlib import Path

from schema import Extracted


OUTPUT_DIR = Path(__file__).parent / "outputs"


def validate_outputs():

    files = sorted(OUTPUT_DIR.glob("*.json"))

    if not files:
        print("No JSON output files found.")
        return

    passed = 0
    failed = 0

    for file in files:

        print(f"\nChecking: {file.name}")

        try:

            raw_json = file.read_text(
                encoding="utf-8-sig"
            )

            # Validate JSON syntax.

            json.loads(raw_json)

            # Validate against our Pydantic schema.

            result = Extracted.model_validate_json(
                raw_json
            )

            print("PASS: Valid JSON and Pydantic schema.")

            passed += 1

        except Exception as error:

            print(f"FAIL: {error}")

            failed += 1

    print("\n==============================")
    print("VALIDATION SUMMARY")
    print("==============================")

    print(f"Total files: {len(files)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    validate_outputs()