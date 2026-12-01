"""Short, push-to-talk microphone capture held in memory only."""

import io
import wave

from PySide6.QtCore import QBuffer, QIODevice, QTimer
from PySide6.QtMultimedia import QAudio, QAudioFormat, QAudioSource, QMediaDevices
from PySide6.QtWidgets import QDialog, QLabel, QMessageBox, QPushButton, QVBoxLayout

MAX_RECORDING_SECONDS = 60
SAMPLE_RATE = 16_000


def pcm_as_wav(pcm_data: bytes) -> bytes:
    """Wrap mono 16-bit PCM in a WAV container without creating a disk file."""
    output = io.BytesIO()
    with wave.open(output, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        wav_file.writeframes(pcm_data)
    return output.getvalue()


class VoiceInputDialog(QDialog):
    """Record one short clip after an explicit mic-button press."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Voice input")
        self.setModal(True)
        self.setMinimumWidth(360)
        self.recording_wav: bytes | None = None
        self._source: QAudioSource | None = None
        self._buffer: QBuffer | None = None
        self._seconds = 0
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._tick)

        self.status = QLabel("Press Start recording when you are ready.")
        self.status.setWordWrap(True)
        self.clock = QLabel("00:00 / 01:00")
        self.start_button = QPushButton("Start recording")
        self.stop_button = QPushButton("Stop and review")
        self.cancel_button = QPushButton("Cancel")
        self.stop_button.setEnabled(False)
        self.start_button.clicked.connect(self._request_microphone)
        self.stop_button.clicked.connect(self._finish_recording)
        self.cancel_button.clicked.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(self.status)
        layout.addWidget(self.clock)
        layout.addWidget(self.start_button)
        layout.addWidget(self.stop_button)
        layout.addWidget(self.cancel_button)

    def _request_microphone(self) -> None:
        self._start_recording()

    def _start_recording(self) -> None:
        device = QMediaDevices.defaultAudioInput()
        if device.isNull():
            self.status.setText("No microphone is available. Connect a microphone and try again.")
            return

        audio_format = QAudioFormat()
        audio_format.setSampleRate(SAMPLE_RATE)
        audio_format.setChannelCount(1)
        audio_format.setSampleFormat(QAudioFormat.SampleFormat.Int16)
        if not device.isFormatSupported(audio_format):
            self.status.setText(
                "The selected microphone does not support the recording format SPARK needs."
            )
            return

        self._buffer = QBuffer(self)
        if not self._buffer.open(QIODevice.OpenModeFlag.WriteOnly):
            self.status.setText("SPARK could not open an in-memory audio buffer.")
            self._buffer = None
            return
        self._source = QAudioSource(device, audio_format, self)
        self._source.start(self._buffer)
        if self._source.error() != QAudio.Error.NoError:
            self._source.stop()
            self._buffer.close()
            self._source = None
            self._buffer = None
            self.status.setText("SPARK could not start the microphone. Check that it is available.")
            return

        self._seconds = 0
        self.clock.setText("00:00 / 01:00")
        self.status.setText("Recording. Press Stop and review when finished.")
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self._timer.start()

    def _tick(self) -> None:
        self._seconds += 1
        minutes, seconds = divmod(self._seconds, 60)
        self.clock.setText(f"{minutes:02d}:{seconds:02d} / 01:00")
        if self._seconds >= MAX_RECORDING_SECONDS:
            self._finish_recording()

    def _finish_recording(self) -> None:
        self._timer.stop()
        if self._source is None or self._buffer is None:
            self.reject()
            return

        self._source.stop()
        pcm_data = bytes(self._buffer.data())
        self._buffer.close()
        self._source = None
        self._buffer = None
        if len(pcm_data) < SAMPLE_RATE * 2 // 2:
            QMessageBox.information(self, "Recording too short", "Record at least half a second.")
            self.status.setText("The recording was too short. You can record again.")
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            return

        self.recording_wav = pcm_as_wav(pcm_data)
        self.accept()

    def reject(self) -> None:
        self._timer.stop()
        if self._source is not None:
            self._source.stop()
            self._source = None
        if self._buffer is not None:
            self._buffer.close()
            self._buffer = None
        self.recording_wav = None
        super().reject()
