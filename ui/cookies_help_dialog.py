"""'How to get cookies.txt': step-by-step help, opened from Settings.

Read-only rich text that scrolls when the window is small; the Copy link row
and the Close button stay outside the scrolling text, so they never scroll
away. No links and no network: the address is only copied to the clipboard.
"""

from __future__ import annotations

import math

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QLabel,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from ui import theme
from ui.dialog_texts import (
    COOKIES_HELP_TITLE,
    COPIED_TEXT,
    COPY_LINK_TEXT,
    ROBOTS_URL,
    STEP4_ADDRESS_TEXT,
    cookies_help_html,
)
from ui.theme import FONT, SPACE
from ui.widgets import FlowLayout

MIN_WIDTH_CHARS = 52
PREFERRED_WIDTH_CHARS = 72
MIN_TEXT_LINES = 3  # the text scrolls below this
FALLBACK_TEXT_LINES = 20  # preferred text height when there is no parent window
PARENT_HEIGHT_SHARE = 0.9  # never taller than this share of the main window
COPIED_MS = 1500


class CookiesHelpDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(COOKIES_HELP_TITLE)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(SPACE.lg, SPACE.lg, SPACE.lg, SPACE.lg)
        layout.setSpacing(SPACE.md)

        self.text = QTextBrowser()
        self.text.setObjectName("cookiesHelpText")
        self.text.setFont(theme.font(FONT.body))
        self.text.setOpenLinks(False)
        self.text.setOpenExternalLinks(False)
        self.text.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.text.setHtml(cookies_help_html())
        self.text.setMinimumHeight(theme.line_height(self.text, MIN_TEXT_LINES) + 2 * self.text.frameWidth())
        layout.addWidget(self.text, 1)

        self.address = QLabel(STEP4_ADDRESS_TEXT)
        self.address.setObjectName("robotsAddress")
        self.address.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.copy_button = QPushButton(COPY_LINK_TEXT)
        self.copy_button.setMinimumHeight(theme.control_height(self.copy_button))
        # Wide enough for both texts, so "Copied" never moves the row.
        self.copy_button.setMinimumWidth(self.copy_button.sizeHint().width())
        copy_row = QWidget()
        flow = FlowLayout(copy_row)
        flow.addWidget(self.address)
        flow.addWidget(self.copy_button)
        layout.addWidget(copy_row)

        buttons = QDialogButtonBox()
        self.close_button = buttons.addButton("Close", QDialogButtonBox.ButtonRole.RejectRole)
        self.close_button.setMinimumHeight(theme.control_height(self.close_button))
        self.close_button.setDefault(True)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.setMinimumWidth(theme.average_chars(self, MIN_WIDTH_CHARS))
        self._copied_timer = QTimer(self)
        self._copied_timer.setSingleShot(True)
        self._copied_timer.setInterval(COPIED_MS)
        self._copied_timer.timeout.connect(lambda: self.copy_button.setText(COPY_LINK_TEXT))
        self.copy_button.clicked.connect(self.copy_link)
        self.resize(self.sizeHint())

    def copy_link(self) -> None:
        QGuiApplication.clipboard().setText(ROBOTS_URL)
        self.copy_button.setText(COPIED_TEXT)
        self._copied_timer.start()

    # --- size -----------------------------------------------------------------

    def _text_height(self, width: int) -> int:
        """Height that shows the whole help text at dialog width ``width``."""
        margins = self.layout().contentsMargins()
        frame = 2 * self.text.frameWidth()
        document = self.text.document().clone(self)
        try:
            document.setTextWidth(max(1, width - margins.left() - margins.right() - frame))
            return math.ceil(document.size().height()) + frame
        finally:
            document.deleteLater()

    def sizeHint(self) -> QSize:  # noqa: N802
        """Wide enough to read comfortably; tall enough for the whole text,
        but never taller than (most of) the main window: the text scrolls."""
        layout = self.layout()
        width = max(self.minimumWidth(), theme.average_chars(self, PREFERRED_WIDTH_CHARS))
        text_hint = self.text.sizeHint().expandedTo(self.text.minimumSize())  # as the layout sees it
        others = layout.totalHeightForWidth(width) - text_hint.height()
        height = others + self._text_height(width)
        top = self.parentWidget().window() if self.parentWidget() is not None else None
        while top is not None and top.parentWidget() is not None:
            top = top.parentWidget().window()
        if top is not None:
            cap = int(top.height() * PARENT_HEIGHT_SHARE)
        else:
            cap = others + theme.line_height(self.text, FALLBACK_TEXT_LINES)
        minimum = layout.totalMinimumSize().height()
        return QSize(width, max(minimum, min(height, cap)))
