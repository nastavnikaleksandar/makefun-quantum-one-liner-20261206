from __future__ import annotations

import contextlib
import io
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main


class EntryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.output = Path(self.temp.name) / "out"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_entry_is_one_nonblank_line_within_limit(self) -> None:
        self.assertTrue(main.ENTRY.strip())
        self.assertNotIn("\n", main.ENTRY)
        self.assertNotIn("\r", main.ENTRY)
        self.assertLessEqual(len(main.ENTRY), main.MAX_CHARS)
        self.assertGreaterEqual(len(main.ENTRY), 1)

    def test_entry_is_quantum_themed(self) -> None:
        text = main.ENTRY.lower()
        quantum_markers = (
            "quantum",
            "qubit",
            "superposition",
            "entangle",
            "entangled",
            "schrodinger",
            "schrödinger",
            "cat",
            "observe",
            "observed",
            "collapse",
            "collapsed",
            "wave",
            "uncertainty",
        )
        self.assertTrue(any(marker in text for marker in quantum_markers))

    def test_writes_exact_utf8_bytes_without_newline(self) -> None:
        path = main.write_entry(self.output)
        self.assertEqual(path, self.output / "entry.txt")
        data = path.read_bytes()
        self.assertEqual(data, main.ENTRY.encode("utf-8"))
        self.assertEqual(data.decode("utf-8"), main.ENTRY)
        self.assertFalse(data.endswith(b"\n"))
        self.assertFalse(data.endswith(b"\r"))

    def test_creates_output_directory(self) -> None:
        path = main.write_entry(self.output / "nested")
        self.assertTrue(path.is_file())
        self.assertEqual(path.read_text(encoding="utf-8"), main.ENTRY)

    def test_empty_env_falls_back_to_output(self) -> None:
        with patch.dict(os.environ, {"MAKEFUN_OUTPUT_DIR": "", "OUTPUT_DIR": ""}, clear=False):
            with patch.object(main, "write_entry", wraps=main.write_entry) as wrapped:
                # verify resolver picks /output when envs are empty
                self.assertEqual(main._resolve_output_dir(None), Path("/output"))
        # also ensure main() uses resolved default path (no actual /output write in test)
        with patch.dict(os.environ, {"MAKEFUN_OUTPUT_DIR": "", "OUTPUT_DIR": ""}, clear=False):
            with patch.object(main, "write_entry") as fake_write:
                fake_write.return_value = Path("/output/entry.txt")
                self.assertEqual(main.main(), 0)
                fake_write.assert_called_once_with()

    def test_path_precedence_makefun_over_output_dir(self) -> None:
        makefun_dir = self.output / "makefun"
        output_dir = self.output / "output"
        with patch.dict(
            os.environ,
            {"MAKEFUN_OUTPUT_DIR": str(makefun_dir), "OUTPUT_DIR": str(output_dir)},
            clear=False,
        ):
            path = main.write_entry()
        self.assertEqual(path, makefun_dir / "entry.txt")
        self.assertTrue(path.exists())
        self.assertFalse((output_dir / "entry.txt").exists())

    def test_path_precedence_output_dir_when_makefun_empty(self) -> None:
        output_dir = self.output / "output"
        with patch.dict(os.environ, {"MAKEFUN_OUTPUT_DIR": "", "OUTPUT_DIR": str(output_dir)}, clear=False):
            path = main.write_entry()
        self.assertEqual(path, output_dir / "entry.txt")
        self.assertTrue(path.exists())

    def test_explicit_output_dir_argument_wins(self) -> None:
        explicit = self.output / "explicit"
        with patch.dict(
            os.environ,
            {"MAKEFUN_OUTPUT_DIR": str(self.output / "env"), "OUTPUT_DIR": str(self.output / "env2")},
            clear=False,
        ):
            path = main.write_entry(explicit)
        self.assertEqual(path, explicit / "entry.txt")

    def test_environment_output_directory_and_silence(self) -> None:
        with patch.dict(os.environ, {"MAKEFUN_OUTPUT_DIR": str(self.output)}, clear=False):
            with contextlib.redirect_stdout(io.StringIO()) as stdout, contextlib.redirect_stderr(io.StringIO()) as stderr:
                self.assertEqual(main.main(), 0)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "")
        self.assertEqual((self.output / "entry.txt").read_bytes(), main.ENTRY.encode("utf-8"))

    def test_repeated_runs_are_deterministic(self) -> None:
        first = main.write_entry(self.output).read_bytes()
        second = main.write_entry(self.output).read_bytes()
        self.assertEqual(first, second)

    def test_only_entry_file_remains_after_success(self) -> None:
        main.write_entry(self.output)
        self.assertEqual([p.name for p in self.output.iterdir()], ["entry.txt"])

    def test_output_mode_is_0644(self) -> None:
        path = main.write_entry(self.output)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o644)

    def test_mode_is_set_before_replace(self) -> None:
        events: list[tuple[str, int | None]] = []
        real_chmod = os.chmod
        real_replace = os.replace

        def tracked_chmod(path: str | Path, mode: int, *args: object, **kwargs: object) -> None:
            result = real_chmod(path, mode, *args, **kwargs)
            events.append(("chmod", stat.S_IMODE(mode)))
            return result

        def tracked_replace(src: str | Path, dst: str | Path, *args: object, **kwargs: object) -> None:
            events.append(("replace", None))
            return real_replace(src, dst, *args, **kwargs)

        with patch.object(main.os, "chmod", side_effect=tracked_chmod), patch.object(
            main.os, "replace", side_effect=tracked_replace
        ):
            main.write_entry(self.output)

        self.assertIn(("chmod", 0o644), events)
        self.assertIn(("replace", None), events)
        self.assertLess(events.index(("chmod", 0o644)), events.index(("replace", None)))

    def test_failed_replace_cleans_temp_and_preserves_previous_file(self) -> None:
        self.output.mkdir(parents=True)
        target = self.output / "entry.txt"
        target.write_bytes(b"previous")
        with patch.object(main.os, "replace", side_effect=OSError("simulated replace failure")):
            with self.assertRaises(OSError):
                main.write_entry(self.output)
        self.assertEqual(target.read_bytes(), b"previous")
        self.assertEqual([p.name for p in self.output.iterdir()], ["entry.txt"])

    def test_failed_write_cleans_temp_file(self) -> None:
        self.output.mkdir(parents=True)
        real_fdopen = os.fdopen

        def bad_fdopen(fd: int, mode: str, *args: object, **kwargs: object):
            os.close(fd)
            raise OSError("simulated write failure")

        with patch.object(main.os, "fdopen", side_effect=bad_fdopen):
            with self.assertRaises(OSError):
                main.write_entry(self.output)
        self.assertEqual(list(self.output.iterdir()), [])

    def test_invalid_entry_is_rejected_before_writing(self) -> None:
        with patch.object(main, "ENTRY", "\n" + "x" * (main.MAX_CHARS + 1)):
            with self.assertRaises(ValueError):
                main.write_entry(self.output)
        self.assertFalse(self.output.exists())

    def test_rejects_empty_or_whitespace_entry(self) -> None:
        for bad in ("", "   ", "\t"):
            with self.subTest(bad=bad):
                with patch.object(main, "ENTRY", bad):
                    with self.assertRaises(ValueError):
                        main.write_entry(self.output)

    def test_rejects_multiline_entry(self) -> None:
        for bad in ("hello\nworld", "hello\rworld"):
            with self.subTest(bad=bad):
                with patch.object(main, "ENTRY", bad):
                    with self.assertRaises(ValueError):
                        main.write_entry(self.output)

    def test_default_path_is_output_entry(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("MAKEFUN_OUTPUT_DIR", None)
            os.environ.pop("OUTPUT_DIR", None)
            self.assertEqual(main._resolve_output_dir(None), Path("/output"))


if __name__ == "__main__":
    unittest.main()
