import hashlib
import json
import math
import sys
import threading
import time
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QStandardPaths, QThread, QTimer, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


MIN_DIFFICULTY = 8
MAX_DIFFICULTY = 28


def initial_progress() -> dict[str, Any]:
    return {
        "block_index": 0,
        "nonce": 0,
        "previous_hash": "0" * 64,
        "last_hash": "아직 없음",
        "total_hashes": 0,
        "elapsed_seconds": 0.0,
        "difficulty": 18,
    }


def load_progress(path: Path) -> dict[str, Any]:
    if not path.exists():
        return initial_progress()

    with path.open("r", encoding="utf-8") as progress_file:
        saved = json.load(progress_file)
    if not isinstance(saved, dict):
        raise ValueError("저장된 진행 데이터 형식이 올바르지 않습니다.")

    progress = initial_progress()
    progress.update(saved)
    for key in ("block_index", "nonce", "total_hashes", "difficulty"):
        if type(progress[key]) is not int or progress[key] < 0:
            raise ValueError(f"저장된 진행 데이터의 {key} 값이 올바르지 않습니다.")
    if not MIN_DIFFICULTY <= progress["difficulty"] <= MAX_DIFFICULTY:
        raise ValueError("저장된 난이도 값이 허용 범위를 벗어났습니다.")
    if not isinstance(progress["previous_hash"], str) or not isinstance(
        progress["last_hash"], str
    ):
        raise ValueError("저장된 해시 값이 올바르지 않습니다.")
    try:
        previous_hash_bytes = bytes.fromhex(progress["previous_hash"])
    except ValueError as error:
        raise ValueError("저장된 이전 해시 값이 올바르지 않습니다.") from error
    if len(previous_hash_bytes) != 32:
        raise ValueError("저장된 이전 해시 값이 올바르지 않습니다.")
    if progress["nonce"] >= 1 << 64:
        raise ValueError("저장된 nonce 값이 허용 범위를 벗어났습니다.")
    if (
        isinstance(progress["elapsed_seconds"], bool)
        or not isinstance(progress["elapsed_seconds"], (int, float))
        or progress["elapsed_seconds"] < 0
        or not math.isfinite(progress["elapsed_seconds"])
    ):
        raise ValueError("저장된 경과 시간 값이 올바르지 않습니다.")
    return progress


def save_progress(path: Path, progress: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(progress, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temporary_path.replace(path)


def double_sha256(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def meets_difficulty(digest: bytes, difficulty: int) -> bool:
    if not 1 <= difficulty <= 255:
        raise ValueError("난이도는 1에서 255 사이여야 합니다.")
    return int.from_bytes(digest, "big") < (1 << (256 - difficulty))


class MiningWorker(QThread):
    progress_changed = pyqtSignal(int, int, str, int, str)

    def __init__(
        self,
        progress: dict[str, Any],
        difficulty: int,
        stop_event: threading.Event,
    ) -> None:
        super().__init__()
        self.block_index = progress["block_index"]
        self.nonce = progress["nonce"]
        self.previous_hash = progress["previous_hash"]
        self.last_hash = progress["last_hash"]
        self.total_hashes = progress["total_hashes"]
        self.difficulty = difficulty
        self.stop_event = stop_event

    def _emit_progress(self) -> None:
        self.progress_changed.emit(
            self.block_index,
            self.nonce,
            self.previous_hash,
            self.total_hashes,
            self.last_hash,
        )

    def run(self) -> None:
        target_interval = 1 << (256 - self.difficulty)
        header = (
            f"local-bitcoin-demo:{self.block_index}:{self.previous_hash}".encode(
                "ascii"
            )
        )
        last_report = time.monotonic()

        while not self.stop_event.is_set():
            for _ in range(4096):
                if self.stop_event.is_set():
                    break

                digest = double_sha256(header + self.nonce.to_bytes(8, "big"))
                self.nonce += 1
                self.total_hashes += 1
                self.last_hash = digest.hex()

                if int.from_bytes(digest, "big") < target_interval:
                    self.block_index += 1
                    self.previous_hash = self.last_hash
                    self.nonce = 0
                    header = (
                        f"local-bitcoin-demo:{self.block_index}:"
                        f"{self.previous_hash}"
                    ).encode("ascii")
                    self._emit_progress()

            now = time.monotonic()
            if now - last_report >= 0.3:
                self._emit_progress()
                last_report = now

        self._emit_progress()


class DemoForm(QMainWindow):
    def __init__(self, progress: dict[str, Any], progress_path: Path) -> None:
        super().__init__()
        self.progress = progress
        self.progress_path = progress_path
        self.worker: MiningWorker | None = None
        self.stop_event: threading.Event | None = None
        self.run_started_at: float | None = None
        self.elapsed_before_run = float(progress["elapsed_seconds"])
        self.last_rate_sample_at = time.monotonic()
        self.last_rate_sample_hashes = progress["total_hashes"]

        self.setWindowTitle("비트코인 채굴 시뮬레이터")
        self.setMinimumWidth(520)

        heading = QLabel("Bitcoin 작업 증명 시뮬레이터")
        heading.setStyleSheet("font-size: 20px; font-weight: bold;")
        description = QLabel(
            "로컬에서 더블 SHA-256 해시를 계산하는 교육용 데모입니다. "
            "실제 비트코인을 채굴하거나 보상을 지급하지 않습니다."
        )
        description.setWordWrap(True)

        self.status_label = QLabel("대기 중")
        self.hash_rate_label = QLabel("0 H/s")
        self.total_hashes_label = QLabel()
        self.block_label = QLabel()
        self.nonce_label = QLabel()
        self.elapsed_label = QLabel()
        self.hash_label = QLabel()
        self.hash_label.setWordWrap(True)
        self.hash_label.setTextInteractionFlags(
            self.hash_label.textInteractionFlags()
            | Qt.TextInteractionFlag.TextSelectableByMouse
        )

        self.difficulty_input = QSpinBox()
        self.difficulty_input.setRange(MIN_DIFFICULTY, MAX_DIFFICULTY)
        self.difficulty_input.setValue(progress["difficulty"])
        self.difficulty_input.setSuffix(" 비트")

        details = QFormLayout()
        details.addRow("상태", self.status_label)
        details.addRow("난이도", self.difficulty_input)
        details.addRow("해시 속도", self.hash_rate_label)
        details.addRow("누적 해시", self.total_hashes_label)
        details.addRow("완료한 작업", self.block_label)
        details.addRow("현재 nonce", self.nonce_label)
        details.addRow("누적 실행 시간", self.elapsed_label)
        details.addRow("마지막 해시", self.hash_label)

        self.start_button = QPushButton("시작")
        self.stop_button = QPushButton("중지")
        self.save_button = QPushButton("지금 저장")
        self.stop_button.setEnabled(False)
        self.start_button.clicked.connect(self.start_mining)
        self.stop_button.clicked.connect(self.stop_mining)
        self.save_button.clicked.connect(lambda: self._save_progress(show_message=True))

        buttons = QHBoxLayout()
        buttons.addWidget(self.start_button)
        buttons.addWidget(self.stop_button)
        buttons.addWidget(self.save_button)

        save_location = QLabel(f"저장 위치: {self.progress_path}")
        save_location.setWordWrap(True)

        layout = QVBoxLayout()
        layout.addWidget(heading)
        layout.addWidget(description)
        layout.addLayout(details)
        layout.addLayout(buttons)
        layout.addWidget(save_location)
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._refresh_metrics)
        self.refresh_timer.start(1000)

        self.autosave_timer = QTimer(self)
        self.autosave_timer.timeout.connect(
            lambda: self._save_progress(show_message=False)
        )
        self.autosave_timer.start(10_000)

        self._refresh_metrics()

    def start_mining(self) -> None:
        if self.worker is not None:
            return

        difficulty = self.difficulty_input.value()
        self.progress["difficulty"] = difficulty
        self.stop_event = threading.Event()
        self.worker = MiningWorker(self.progress, difficulty, self.stop_event)
        self.worker.progress_changed.connect(self._update_progress)
        self.worker.finished.connect(self._mining_finished)
        self.difficulty_input.setEnabled(False)
        self.run_started_at = time.monotonic()
        self.elapsed_before_run = float(self.progress["elapsed_seconds"])
        self.last_rate_sample_at = time.monotonic()
        self.last_rate_sample_hashes = self.progress["total_hashes"]
        self.status_label.setText("실행 중")
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.worker.start()

    def stop_mining(self) -> None:
        if self.stop_event is not None:
            self.status_label.setText("중지 중...")
            self.stop_button.setEnabled(False)
            self.stop_event.set()

    def _update_progress(
        self,
        block_index: int,
        nonce: int,
        previous_hash: str,
        total_hashes: int,
        last_hash: str,
    ) -> None:
        self.progress.update(
            block_index=block_index,
            nonce=nonce,
            previous_hash=previous_hash,
            total_hashes=total_hashes,
            last_hash=last_hash,
        )
        self._refresh_metrics()

    def _mining_finished(self) -> None:
        if self.run_started_at is not None:
            self.progress["elapsed_seconds"] = self._elapsed_seconds()
        self.run_started_at = None
        self.elapsed_before_run = float(self.progress["elapsed_seconds"])
        self.worker = None
        self.stop_event = None
        self.status_label.setText("중지됨")
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.difficulty_input.setEnabled(True)
        self._refresh_metrics()
        self._save_progress(show_message=False)

    def _elapsed_seconds(self) -> float:
        if self.run_started_at is None:
            return float(self.progress["elapsed_seconds"])
        return self.elapsed_before_run + time.monotonic() - self.run_started_at

    def _refresh_metrics(self) -> None:
        now = time.monotonic()
        total_hashes = self.progress["total_hashes"]
        interval = now - self.last_rate_sample_at
        if interval >= 1:
            rate = (total_hashes - self.last_rate_sample_hashes) / interval
            self.hash_rate_label.setText(f"{rate:,.0f} H/s")
            self.last_rate_sample_at = now
            self.last_rate_sample_hashes = total_hashes

        elapsed = int(self._elapsed_seconds())
        hours, remainder = divmod(elapsed, 3600)
        minutes, seconds = divmod(remainder, 60)
        self.total_hashes_label.setText(f"{total_hashes:,}")
        self.block_label.setText(f"{self.progress['block_index']:,}")
        self.nonce_label.setText(f"{self.progress['nonce']:,}")
        self.elapsed_label.setText(f"{hours:02}:{minutes:02}:{seconds:02}")
        self.hash_label.setText(self.progress["last_hash"])

    def _save_progress(self, show_message: bool) -> None:
        self.progress["difficulty"] = self.difficulty_input.value()
        self.progress["elapsed_seconds"] = self._elapsed_seconds()
        try:
            save_progress(self.progress_path, self.progress)
        except OSError as error:
            self.status_label.setText(f"저장 실패: {error}")
            if show_message:
                QMessageBox.warning(self, "저장 실패", str(error))
            return

        if show_message:
            self.status_label.setText(
                "진행 사항 저장 완료 (실행 중)"
                if self.worker is not None
                else "진행 사항 저장 완료"
            )
        elif self.worker is None:
            self.status_label.setText("중지됨 (자동 저장 완료)")

    def closeEvent(self, event: Any) -> None:
        if self.worker is not None and self.worker.isRunning():
            if self.stop_event is not None:
                self.stop_event.set()
            if not self.worker.wait(5000):
                QMessageBox.warning(
                    self,
                    "채굴 작업 종료 대기 중",
                    "작업이 아직 종료되지 않았습니다. 잠시 후 다시 닫아 주세요.",
                )
                event.ignore()
                return

            self._update_progress(
                self.worker.block_index,
                self.worker.nonce,
                self.worker.previous_hash,
                self.worker.total_hashes,
                self.worker.last_hash,
            )
            self.progress["elapsed_seconds"] = self._elapsed_seconds()
            self.run_started_at = None

        try:
            save_progress(self.progress_path, self.progress)
        except OSError as error:
            answer = QMessageBox.question(
                self,
                "저장 실패",
                f"진행 사항을 저장하지 못했습니다.\n{error}\n저장하지 않고 종료할까요?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        event.accept()


def progress_file_path() -> Path:
    app_data = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.AppDataLocation
    )
    if not app_data:
        raise OSError("앱 데이터 저장 위치를 찾을 수 없습니다.")
    return Path(app_data) / "mining_progress.json"


def main() -> int:
    app = QApplication(sys.argv)
    app.setOrganizationName("DemoForm")
    app.setApplicationName("BitcoinMiningDemo")

    try:
        path = progress_file_path()
        progress = load_progress(path)
    except (OSError, ValueError) as error:
        QMessageBox.critical(None, "진행 데이터 오류", str(error))
        return 1

    window = DemoForm(progress, path)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
