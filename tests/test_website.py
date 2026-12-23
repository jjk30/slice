"""Guards on the static site under website/ (served as-is by Caddy).

Three hand-written pages: index.html, how-to.html and privacy.html. The checks are about
presence and hygiene: every step the how-to promises is there, no page carries a real
credential, links use the clean URLs, every local file a page asks for exists, nothing is
loaded from another company's server, and there are no em dashes.
"""

from __future__ import annotations

import re
import struct
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEBSITE = ROOT / "website"
PAGES = ("index", "how-to", "privacy")
LOGO = WEBSITE / "logo.png"
DASHBOARD_APP = ROOT / "dashboard" / "src" / "App.vue"
PYPROJECT = ROOT / "pyproject.toml"

# The nine steps, in page order: section id and heading.
STEPS = [
    ("install", "Install"),
    ("login", "Log in"),
    ("tools", "Connect your tools"),
    ("ask", "Ask slice from Claude Code"),
    ("spend", "Watch spend"),
    ("aws", "Connect AWS"),
    ("actions", "GitHub Actions"),
    ("alerts", "Alert emails"),
    ("uninstall", "Uninstall and revoke"),
]

# Shapes of the credentials this project handles. A placeholder like ``slk_live_`` or
# ``(your slice key)`` never matches; a real value would.
SECRET_PATTERNS = {
    "slice key": r"slk_live_[A-Za-z0-9_-]{8,}",
    "anthropic key": r"sk-ant-[A-Za-z0-9_-]{8,}",
    "openai key": r"sk-proj-[A-Za-z0-9_-]{8,}",
    "aws access key id": r"AKIA[0-9A-Z]{16}",
    "github token": r"gh[pousr]_[A-Za-z0-9]{20,}",
    "resend key": r"\bre_[A-Za-z0-9]{20,}",
    "jwt": r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    "private key block": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
}


def _read(name: str) -> str:
    path = WEBSITE / f"{name}.html"
    assert path.is_file(), f"missing {path}"
    # Inline images are base64 noise: drop them so no check trips over their bytes.
    return re.sub(r"data:image/[^)\"']+", "data:", path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def how_to() -> str:
    return _read("how-to")


@pytest.fixture(scope="module")
def index() -> str:
    return _read("index")


@pytest.fixture(scope="module")
def privacy() -> str:
    return _read("privacy")


def _section(page: str, section_id: str) -> str:
    start = page.index(f'<section id="{section_id}">')
    return page[start : page.index("</section>", start)]


def test_logo_png_exists_and_is_192px_wide():
    """The email HTML points at https://sliceapp.dev/logo.png (app/alerts/channels.py)."""
    from app.alerts.channels import LOGO_URL

    assert LOGO_URL == "https://sliceapp.dev/logo.png"
    head = LOGO.read_bytes()[:24]
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "logo.png is not a PNG"
    width, height = struct.unpack(">II", head[16:24])
    assert width == 192 and height >= 96
    assert LOGO.stat().st_size < 100 * 1024


# --- Every page ---------------------------------------------------------------


@pytest.mark.parametrize("name", PAGES)
def test_page_is_html_with_a_title_and_description(name):
    page = _read(name)
    assert page.lstrip().lower().startswith("<!doctype html>")
    assert "<title>" in page and '<meta name="description"' in page
    assert 'name="viewport"' in page


@pytest.mark.parametrize("name", PAGES)
def test_page_has_no_em_dash(name):
    assert chr(0x2014) not in _read(name)


@pytest.mark.parametrize("name", PAGES)
@pytest.mark.parametrize("secret,pattern", sorted(SECRET_PATTERNS.items()))
def test_page_carries_no_secret(name, secret, pattern):
    hit = re.search(pattern, _read(name))
    assert hit is None, f"{secret} shaped string on {name}: {hit.group(0)[:12]}..."


@pytest.mark.parametrize("name", PAGES)
def test_links_use_the_clean_urls(name):
    hrefs = re.findall(r'href="([^"]+)"', _read(name))
    assert "/" in hrefs or name == "index"
    assert not [h for h in hrefs if ".html" in h]
    assert not [h for h in hrefs if h.startswith(("https://sliceapp.dev/how-to", "https://sliceapp.dev/privacy"))]
    assert not [h for h in hrefs if h.startswith("https://api.sliceapp.dev")]


@pytest.mark.parametrize("name", PAGES)
def test_nothing_loads_from_another_server(name):
    """The privacy page says nothing tracks a visitor, so fonts and scripts are our own."""
    page = _read(name)
    assert not re.findall(r'<script[^>]+src="https?:', page)
    assert not re.findall(r'<link[^>]+href="https?:', page)
    assert "googleapis.com" not in page and "gstatic.com" not in page


@pytest.mark.parametrize("name", PAGES)
def test_local_files_exist(name):
    page = _read(name)
    files = re.findall(r"url\((fonts/[^)]+)\)", page) + re.findall(r'(?:src|href)="((?:vendor|fonts)/[^"]+|favicon\.png)"', page)
    assert files
    for file in files:
        assert (WEBSITE / file).is_file(), file


@pytest.mark.parametrize("name", ["index", "how-to"])
def test_page_links_to_privacy(name):
    assert 'href="/privacy"' in _read(name)


@pytest.mark.parametrize("name", ["index", "how-to"])
def test_privacy_note_opens_before_the_dashboard(name):
    note = re.search(r'<dialog id="pv".*?</dialog>', _read(name), re.S).group(0)
    assert 'href="/privacy"' in note and 'href="https://sliceapp.dev/dashboard"' in note
    assert "What slice keeps" in note
    assert ">Yes, I agree</a>" in note and ">No</button>" in note


# --- Front page ---------------------------------------------------------------


def test_every_get_started_link_goes_to_how_to(index):
    links = re.findall(r"<a([^>]*)>Get started</a>", index)
    assert len(links) == 3, links
    for attrs in links:
        assert 'href="/how-to"' in attrs and 'target="_blank"' in attrs and 'rel="noopener"' in attrs


def test_front_page_numbers_reconcile(index):
    """The cake is a real bill: the two cuts and what is left add up to the whole."""
    whole, routed, cached = 0.258801, 0.087675, 0.029511
    for value in (whole, routed, cached):
        assert str(value)[1:] in index
    assert round(whole - routed - cached, 6) == 0.141615 and "$0.141615" in index
    assert round((routed + cached) / whole * 100, 2) == 45.28 and "45.28%" in index


def test_front_page_ladder_matches_the_loop(index):
    """No rung checks another: Haiku grades, and the numbers are labelled as an example."""
    assert "Haiku grades each answer" in index
    assert "Example ladder and example numbers" in index
    assert "Gemini checks" not in index and "Slack" not in index


def test_front_page_installs_with_pipx(index):
    assert "pipx install slice-gateway" in index
    assert not re.search(r"\bpip install slice-gateway", index)


# --- How-to page --------------------------------------------------------------


def test_how_to_has_the_nine_steps_in_order(how_to):
    at = -1
    for number, (section_id, heading) in enumerate(STEPS, 1):
        section = _section(how_to, section_id)
        assert f"<h2><span>{number}</span>{heading}" in section, section_id
        assert how_to.index(f'<section id="{section_id}">') > at
        at = how_to.index(f'<section id="{section_id}">')


def test_how_to_shows_the_current_cli_commands(how_to):
    version = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))["project"]["version"]
    install = _section(how_to, "install")
    pres = dict(re.findall(r'<pre data-os="(\w+)">(.*?)</pre>', install, re.S))
    assert set(pres) == {"mac", "linux", "win"}
    for os_name, body in pres.items():
        assert "pipx install slice-gateway" in body and "slice --version" in body, os_name
    assert "brew install pipx" in pres["mac"] and "sudo apt install pipx" in pres["linux"]
    assert "py -m pip install --user pipx" in pres["win"]
    assert f"slice-gateway {version}" in install
    assert not re.search(r"\bpip install slice-gateway", how_to)
    assert "slice login" in how_to and "localhost" not in how_to
    assert _section(how_to, "uninstall").count("pipx uninstall slice-gateway") == 2


def test_how_to_sets_the_three_variables_on_every_os(how_to):
    tools = _section(how_to, "tools")
    for name in ("ANTHROPIC_BASE_URL", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        assert f"export {name}=" in tools and f"$env:{name}=" in tools


def test_how_to_curl_body_is_one_json_argument(how_to):
    """The body was once split over two lines, which sent curl half of the JSON."""
    import json

    bodies = re.findall(r"-d '(\{[^']+)'", how_to)
    assert len(bodies) == 2
    for body in bodies:
        assert json.loads(body)["messages"][0]["content"] == "hi"


def test_how_to_screenshots_exist_and_declare_their_size(how_to):
    figures = re.findall(r'<figure data-i="([^"]+)" data-w="(\d+)" data-h="(\d+)"[^>]*>([^<]+)</figure>', how_to)
    assert len(figures) == how_to.count("<figure data-i=") == 25
    for name, width, height, caption in figures:
        assert (WEBSITE / "img" / f"{name}.png").is_file(), name
        assert int(width) > 0 and int(height) > 0 and caption.strip(), name


def test_how_to_says_spend_is_an_estimate(how_to):
    assert "your Anthropic bill is the true figure" in _section(how_to, "spend")


def test_dashboard_links(how_to):
    assert how_to.count('href="https://sliceapp.dev/dashboard"') >= 3
    assert "Open the dashboard" in how_to


def test_dashboard_header_links_to_how_to():
    app = DASHBOARD_APP.read_text(encoding="utf-8")
    assert 'href="https://sliceapp.dev/how-to"' in app
    assert 'target="_blank"' in app


# --- Privacy page -------------------------------------------------------------


def test_privacy_page_says_prompts_are_not_saved(privacy, index, how_to):
    """True while RAG_STORE_PROMPTS is off. The shipped default is off; if it ever changes,
    the three pages and the dashboard's note have to change with it."""
    assert '_bool("RAG_STORE_PROMPTS", False)' in (ROOT / "app" / "config.py").read_text(encoding="utf-8")
    assert "The text of your prompts. A prompt passes through to get its answer and is not saved." in privacy
    for page in (index, how_to):
        assert "The text of your prompts is not saved." in page
        assert "4,000 characters" not in page


def test_privacy_page_answers_the_basics(privacy):
    for heading in ("What slice keeps", "What slice never keeps", "Who else sees it", "Cookies", "How long it stays", "Getting your data deleted"):
        assert f"<h2>{heading}</h2>" in privacy, heading
    for company in ("Anthropic", "OpenAI", "Google", "NVIDIA", "Amazon Web Services", "Resend", "GitHub"):
        assert company in privacy, company
    assert "Last updated" in privacy


# --- Footer -------------------------------------------------------------------


def test_footer_drawing_never_covers_a_link(index):
    """The big word and the cake once sat over the Privacy and GitHub links."""
    assert "#word{pointer-events:none}" in index
    row = re.search(r"footer \.row\{([^}]*)\}", index).group(1)
    assert "position:relative" in row and "z-index:1" in row


# --- Phones -------------------------------------------------------------------

SIDEWAYS = r"@media ?\(max-height: ?520px\) and \(min-aspect-ratio: ?4/3\)"


@pytest.mark.parametrize("name", PAGES)
def test_page_is_laid_out_for_phones_both_ways_up(name):
    page = _read(name)
    assert "viewport-fit=cover" in page and "env(safe-area-inset-left)" in page
    assert re.search(SIDEWAYS, page), "no layout for a phone on its side"


@pytest.mark.parametrize("name", ["index", "how-to"])
def test_privacy_answers_stay_on_screen(name):
    """On a short screen the words scroll; the question and its two answers do not."""
    note = re.search(r'<dialog id="pv".*?</dialog>', _read(name), re.S).group(0)
    body, foot = note.split('<div class="ft">')
    assert "What slice keeps" in body and "Yes, I agree" not in body
    assert "Is that OK with you?" in foot and ">Yes, I agree</a>" in foot and ">No</button>" in foot


def test_front_page_camera_and_styles_agree_on_when_to_stack(index):
    """The words and the 3D cake switch layout together, or they end up on top of each other."""
    query = "(max-width:1100px) and (max-aspect-ratio:4/3)"
    assert f"@media {query}{{" in index and f"matchMedia('{query}')" in index


def test_front_page_cake_labels_cannot_widen_the_page(index):
    """Turning a phone upright once left the page as wide as it was on its side: hidden cake
    labels kept their old place outside the screen. Their layer clips them now."""
    layer = re.search(r"#tags\{([^}]*)\}", index).group(1)
    assert "overflow:hidden;overflow:clip" in layer and "height:100svh" in layer
    # Labels are also moved apart before they are shown, so none covers another.
    assert "settle(tg.tier" in index

