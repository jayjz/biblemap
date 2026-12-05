"""Focused narration CLI checks with lightweight stand-ins for inference."""

import contextlib
import io
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import synthesize


class SynthesisTests(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(temp).resolve()
        self.voices = self.root / "voices"
        self.voices.mkdir()
        self.reference = self.voices / "voice.wav"
        self.reference.touch()
        self.text_file = self.root / "line.txt"
        self.text_file.write_text("A short line.", encoding="utf-8")
        self.private = self.root / ".narration-local"
        self.output = self.private / "take.wav"
        self.enterContext(patch.object(
            synthesize, "__file__", str(self.root / ".agents/skills/film/scripts/synthesize.py")
        ))
        self.enterContext(patch.dict(os.environ, {"BIBLEMAP_NARRATION_VOICE_DIR": str(self.voices)}, clear=True))

        self.samples = Mock(ndim=1)
        self.samples.squeeze.return_value = self.samples
        self.samples.detach.return_value = self.samples
        self.samples.cpu.return_value = self.samples
        self.samples.numel.return_value = 3
        self.samples.min.return_value = -0.2
        self.samples.max.return_value = 0.3
        self.samples.abs.return_value.max.return_value = 0.3
        self.finite = Mock()
        self.finite.all.return_value = True
        self.model = Mock(sr=24000)
        self.model.generate.return_value = self.samples
        self.writer = Mock()
        self.missing_model = type("LocalEntryNotFoundError", (Exception,), {})
        self.loader = Mock(return_value=self.model)
        self.enterContext(patch.dict(sys.modules, {
            "torch": SimpleNamespace(cuda=SimpleNamespace(is_available=lambda: True),
                                     isfinite=lambda _: self.finite),
            "soundfile": SimpleNamespace(info=lambda _: SimpleNamespace(frames=3),
                                         write=self.writer, SoundFileError=OSError),
            "chatterbox.tts": SimpleNamespace(ChatterboxTTS=SimpleNamespace(from_pretrained=self.loader)),
            "huggingface_hub.errors": SimpleNamespace(LocalEntryNotFoundError=self.missing_model),
        }))

    def invoke(self, *args):
        argv = ["synthesize.py", "--text-file", str(self.text_file), "--reference",
                "voice.wav", "--output", "take.wav", *args]
        with patch.object(sys, "argv", argv):
            synthesize.main()

    def failure(self, code, message, *args):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as result:
            self.invoke(*args)
        self.assertEqual(result.exception.code, code)
        self.assertIn(message, stderr.getvalue())

    def test_invalid_settings_fail_before_model_load(self):
        for flag, value in (("--exaggeration", "nan"), ("--exaggeration", "1.1"),
                            ("--cfg-weight", "inf"), ("--cfg-weight", "0"),
                            ("--cfg-weight", "-0.2"), ("--seed", "-1")):
            with self.subTest(flag=flag, value=value):
                self.failure(2, flag + " must", flag, value)
        self.loader.assert_not_called()

    def test_windows_and_posix_path_syntax_is_rejected(self):
        for name in ("../escape.wav", r"..\escape.wav", r"C:\escape.wav", "take:stream.wav", "NUL.wav"):
            with self.subTest(name=name):
                self.failure(2, "WAV basename", "--output", name)
                self.failure(2, "WAV basename", "--reference", name)
        self.loader.assert_not_called()

    def test_reference_must_exist_inside_the_configured_directory(self):
        self.failure(2, "reference WAV is unavailable", "--reference", "missing.wav")
        outside = self.root / "outside.wav"
        outside.touch()
        resolve = Path.resolve
        with patch.object(Path, "resolve", lambda path: outside if path == self.reference else resolve(path)):
            self.failure(2, "reference WAV is unavailable")
        self.loader.assert_not_called()

    def test_redirected_private_directory_is_rejected(self):
        resolve = Path.resolve
        with patch.object(Path, "resolve", lambda path: self.voices if path == self.private else resolve(path)):
            self.failure(2, "private output directory")
        self.loader.assert_not_called()

    def test_missing_model_and_failed_synthesis_create_no_output(self):
        self.loader.side_effect = self.missing_model("cache absent")
        self.failure(1, "model files are unavailable locally")
        self.loader.side_effect = None
        self.model.generate.side_effect = RuntimeError("generation failed")
        self.failure(1, "Chatterbox synthesis failed")
        self.assertFalse(self.private.exists())

    def test_invalid_samples_never_reach_pcm_encoding(self):
        self.finite.all.return_value = False
        self.failure(1, "valid mono audio")
        self.finite.all.return_value = True
        self.samples.min.return_value = -1.001
        self.failure(1, "PCM_16 amplitude range")
        self.samples.min.return_value = -1
        self.samples.max.return_value = 1
        self.failure(1, "PCM_16 amplitude range")
        self.writer.assert_not_called()
        self.assertFalse(self.private.exists())

    def test_atomic_replacement_and_cleanup(self):
        self.private.mkdir()
        self.output.write_bytes(b"previous")
        # Include the exact asymmetric PCM_16 endpoints.
        self.samples.min.return_value = -1
        self.samples.max.return_value = 32767 / 32768

        def write_take(path, *args, **kwargs):
            self.assertEqual(path.parent, self.private)
            self.assertNotEqual(path, self.output)
            self.assertEqual(self.output.read_bytes(), b"previous")
            path.write_bytes(b"new")

        def failed_write(path, *args, **kwargs):
            write_take(path, *args, **kwargs)
            raise OSError("disk full")

        self.writer.side_effect = failed_write
        self.failure(1, "Cannot write the narration WAV")
        self.assertEqual(self.output.read_bytes(), b"previous")
        self.assertEqual(list(self.private.iterdir()), [self.output])

        self.writer.side_effect = write_take
        with contextlib.redirect_stdout(io.StringIO()):
            self.invoke()
        self.assertEqual(self.output.read_bytes(), b"new")
        self.assertEqual(list(self.private.iterdir()), [self.output])
