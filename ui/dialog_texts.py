"""Texts and small decisions for the Settings and Update dialogs, kept free
of Qt so they are easy to test."""

from __future__ import annotations

import html
from dataclasses import dataclass

from core.cookies import CookieStatus
from core.updater import Stage, UpdateKind, UpdateResult
from core.version import APP_VERSION

UPDATE_LINK_TEXT = "Downloads not working? Update"
SETTINGS_BUTTON_TEXT = "Settings"
COOKIES_HELP = "Only needed if YouTube asks you to sign in. This file contains login information; keep it private."
NOT_WRITABLE_TEXT = "Can't save files in this folder. Choose another folder."
SETTINGS_NOT_SAVED_TEXT = "Couldn't remember this choice. It is used until you close the app."
BLOCKED_TEXT = "Please wait until the current downloads finish."
UPDATE_INTRO = "If downloads stopped working, updating the download component often fixes it."
CANCELLING_TEXT = "Cancelling..."

# --- "How to get cookies.txt" help ----------------------------------------------
COOKIES_HELP_BUTTON = "How to get cookies.txt"
COOKIES_HELP_TITLE = "How to get cookies.txt"
ROBOTS_URL = "https://www.youtube.com/robots.txt"
COPY_LINK_TEXT = "Copy link"
COPIED_TEXT = "Copied"
STEP4_ADDRESS_TEXT = f"Address for step 4: {ROBOTS_URL}"
COOKIES_HELP_INTRO = (
    "YouTube sometimes asks to confirm you're not a robot. Sending a cookies file can fix it. "
    "You only need to do this on a computer where this keeps happening."
)
COOKIES_HELP_STEPS = (
    'Install a cookies.txt export extension in your browser. For example: "Get cookies.txt LOCALLY" '
    'for Chrome or Edge, or "cookies.txt" for Firefox.',
    "Allow the extension in private windows. In Chrome: open chrome://extensions, click Details "
    'under the extension, and turn on "Allow in Incognito".',
    "Open a private (incognito) window and sign in to YouTube. Using a spare Google account is recommended.",
    f"In the same tab, open {ROBOTS_URL} (press Copy link below to copy this address).",
    "Click the extension and export the youtube.com cookies as cookies.txt.",
    "Close the private window completely.",
    "Back here: Settings > Import cookies... > choose the file, then press Retry on the failed item.",
)
COOKIES_HELP_NOTES = (
    "The cookies file is like a password for your YouTube account. Do not share it, "
    "and delete the downloaded file after importing.",
    "If the problem comes back later, repeat these steps.",
)

_COOKIE_STATUS = {
    CookieStatus.IMPORTED: "Cookies: imported",
    CookieStatus.NOT_IMPORTED: "Cookies: not imported",
    CookieStatus.NEXT_TO_APP: "Cookies: found next to the app",
}

_STAGE_TEXT = {
    Stage.CHECKING: "Checking for a new version...",
    Stage.DOWNLOADING: "Downloading the new version...",
    Stage.VERIFYING: "Checking the download...",
    Stage.INSTALLING: "Installing...",
}


def cookie_status_text(status: CookieStatus) -> str:
    return _COOKIE_STATUS[status]


def app_version_text(version: str = APP_VERSION) -> str:
    return f"App {version}"


def component_version_text(version: str | None) -> str:
    return f"Download component (yt-dlp): {version or 'checking...'}"


def current_version_text(version: str | None) -> str:
    return f"Current version: {version or 'checking...'}"


def stage_text(stage: Stage) -> str:
    return _STAGE_TEXT[stage]


def cookies_help_html() -> str:
    """Simple rich text for the help dialog: no links, no sizes, no images."""
    steps = "".join(f"<li>{html.escape(step)}</li>" for step in COOKIES_HELP_STEPS)
    notes = "".join(f"<p><b>{html.escape(note)}</b></p>" for note in COOKIES_HELP_NOTES)
    return f"<p>{html.escape(COOKIES_HELP_INTRO)}</p><ol>{steps}</ol>{notes}"


@dataclass(frozen=True)
class ProgressState:
    """QProgressBar range and value; maximum 0 means "busy" (no percentage)."""

    maximum: int
    value: int


def progress_state(stage: Stage, done: int, total: int | None) -> ProgressState:
    if stage is not Stage.DOWNLOADING or not total or total <= 0:
        return ProgressState(0, 0)
    return ProgressState(100, max(0, min(100, int(done * 100 / total))))


@dataclass(frozen=True)
class ResultText:
    text: str
    role: str  # QLabel role: done | warn | error | message
    tooltip: str  # raw details, only ever shown as a tooltip


def result_text(result: UpdateResult) -> ResultText:
    if result.kind is UpdateKind.UPDATED:
        return ResultText(f"Updated to {result.version}. You can try again now.", "done", "")
    if result.kind is UpdateKind.INSTALLED:
        return ResultText(f"Installed version {result.version}. You can try again now.", "done", "")
    if result.kind is UpdateKind.ALREADY_LATEST:
        return ResultText(f"You already have the latest version ({result.version}).", "done", "")
    if result.kind is UpdateKind.CANCELLED:
        return ResultText("Update cancelled. Nothing was changed.", "message", "")
    return ResultText(result.message or "Couldn't update. Your current version still works.", "error", result.details)
