import tempfile
import unittest
from pathlib import Path

from DemoForm import (
    double_sha256,
    initial_progress,
    load_progress,
    meets_difficulty,
    save_progress,
)


class MiningProgressTests(unittest.TestCase):
    def test_progress_round_trips_and_can_resume(self) -> None:
        progress = initial_progress()
        progress.update(
            block_index=3,
            nonce=42,
            previous_hash="a" * 64,
            total_hashes=900,
            elapsed_seconds=12.5,
            difficulty=20,
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "progress.json"
            save_progress(path, progress)

            self.assertEqual(load_progress(path), progress)

    def test_double_sha256_and_difficulty_threshold(self) -> None:
        digest = double_sha256(b"hello")

        self.assertEqual(
            digest.hex(),
            "9595c9df90075148eb06860365df33584b75bff782a510c6cd4883a419833d50",
        )
        self.assertTrue(meets_difficulty(bytes(32), 28))
        self.assertFalse(meets_difficulty(bytes([255]) * 32, 8))


if __name__ == "__main__":
    unittest.main()
