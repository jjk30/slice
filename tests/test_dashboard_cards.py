"""The sign-in screen, the privacy question, the sign-out screen, and the first-request band.

Same two layers as test_dashboard_tile: source checks that always run, and real renders
of the components through Vite and Vue's server renderer (the toolchain that builds the
dashboard), which skip when node or the dashboard's node_modules are missing.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DASHBOARD = ROOT / "dashboard"
COMPONENTS = DASHBOARD / "src" / "components"
APP = DASHBOARD / "src" / "App.vue"
AUTH = DASHBOARD / "src" / "auth.js"

HOW_TO_URL = "https://sliceapp.dev/how-to"

# Runs from the dashboard directory. Each case is {component, props, storage?}; the
# rendered HTML leaves as a JSON list in the same order. LoginScreen reads
# window.location at render time, so a bare window is provided for the server renderer,
# and `storage` (a plain object) stands in for localStorage for that one case, so the
# remembered-login mode can be rendered; without it there is no localStorage at all.
RENDER = """
import { createServer } from 'vite'
import { createSSRApp } from 'vue'
import { renderToString } from 'vue/server-renderer'
globalThis.window ??= { location: { search: '', href: '' } }
const cases = JSON.parse(process.env.CARD_CASES)
function fakeStorage(store) {
  return {
    getItem: (k) => (Object.hasOwn(store, k) ? store[k] : null),
    setItem: (k, v) => { store[k] = String(v) },
    removeItem: (k) => { delete store[k] },
  }
}
const server = await createServer({
  configFile: 'vite.config.js', appType: 'custom', logLevel: 'silent',
  server: { middlewareMode: true, watch: null },
})
try {
  const out = []
  for (const { component, props, storage } of cases) {
    if (storage) globalThis.localStorage = fakeStorage({ ...storage })
    else delete globalThis.localStorage
    const mod = await server.ssrLoadModule('/src/components/' + component)
    out.push(await renderToString(createSSRApp(mod.default, props)))
  }
  process.stdout.write(JSON.stringify(out))
} finally {
  await server.close()
}
"""


def _render(cases: list[dict]) -> list[str]:
    node = shutil.which("node")
    if node is None or not (DASHBOARD / "node_modules" / "vite").is_dir():
        pytest.skip("node and dashboard/node_modules are needed to render the cards")
    result = subprocess.run(
        [node, "--input-type=module", "-e", RENDER],
        cwd=DASHBOARD, capture_output=True, text=True, timeout=120,
        env={"PATH": str(Path(node).parent), "CARD_CASES": json.dumps(cases), "HOME": str(Path.home())},
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


# --- source checks ------------------------------------------------------------------


def test_login_screen_source_carries_the_new_here_line():
    source = (COMPONENTS / "LoginScreen.vue").read_text(encoding="utf-8")
    assert "New here? Install the CLI first, about three minutes." in source
    assert f'href="{HOW_TO_URL}"' in source
    # Under the GitHub button.
    assert source.index("Log in with GitHub") < source.index("New here?")


def test_auth_remembers_the_last_login_under_one_key():
    auth = AUTH.read_text(encoding="utf-8")
    assert "export const LAST_LOGIN_KEY = 'slice:last_login'" in auth
    assert "export function rememberLogin(username)" in auth
    assert "localStorage.setItem(LAST_LOGIN_KEY, username)" in auth
    assert "export function lastLogin()" in auth
    assert "localStorage.getItem(LAST_LOGIN_KEY)" in auth
    assert "export function forgetLogin()" in auth
    assert "localStorage.removeItem(LAST_LOGIN_KEY)" in auth
    # Logout leaves the remembered name alone.
    start = auth.index("export async function logout")
    logout = auth[start:auth.index("\n}\n", start)]
    assert "LAST_LOGIN_KEY" not in logout and "forgetLogin" not in logout


def test_app_remembers_the_login_when_a_session_loads():
    app = APP.read_text(encoding="utf-8")
    assert "rememberLogin" in app[app.index("import { session"):app.index("\n", app.index("import { session"))]
    start = app.index("onMounted(async () => {")
    mount = app[start:app.index("onBeforeUnmount(", start)]
    assert "rememberLogin(session.value.login)" in mount
    assert mount.index("await loadSession()") < mount.index("rememberLogin(session.value.login)")


def test_login_screen_carries_the_cookie_note():
    source = (COMPONENTS / "LoginScreen.vue").read_text(encoding="utf-8")
    assert "One cookie keeps you signed in." in source and "Never your Anthropic key." in source
    assert 'href="https://sliceapp.dev/privacy"' in source
    # Under the sign-in button.
    assert source.index("Log in with GitHub") < source.index('class="cookie-note"')


def test_sign_in_asks_for_a_yes_first():
    """Nobody is sent to GitHub before they agree; a no only closes the note. The yes is
    kept under the same key the website's own note uses, so nobody is asked twice."""
    login = (COMPONENTS / "LoginScreen.vue").read_text(encoding="utf-8")
    assert "if (hasAgreed()) goToGitHub()\n  else note.value.open()" in login
    assert login.count("/auth/github/login'") == 1
    agree = login[login.index("function onAgree"):]
    assert agree.index("rememberAgreed()") < agree.index("goToGitHub()")

    note = (COMPONENTS / "PrivacyNote.vue").read_text(encoding="utf-8")
    assert '@click="agree">Yes, I agree</button>' in note and '@click="close">No</button>' in note
    assert note.count("emit('agree')") == 1
    assert "emit" not in note[note.index("function close()"):note.index("function agree()")]
    assert "The text of your prompts is not saved." in note

    key = "slice-privacy-agreed"
    assert f"export const PRIVACY_AGREED_KEY = '{key}'" in AUTH.read_text(encoding="utf-8")
    for page in ("index", "how-to"):
        assert f"'{key}'" in (ROOT / "website" / f"{page}.html").read_text(encoding="utf-8")


def test_login_screen_reads_the_name_only_from_storage():
    source = (COMPONENTS / "LoginScreen.vue").read_text(encoding="utf-8")
    assert "const remembered = ref(lastLogin())" in source
    assert "forgetLogin()" in source
    # The name never comes from the URL or an input; the only URL read is the login error.
    assert source.count("window.location.search") == 1
    assert "<input" not in source


def test_signing_out_and_saving_share_one_screen():
    # The screen lives in StatusCard; SigningOut and Saving only supply the words.
    shell = (COMPONENTS / "StatusCard.vue").read_text(encoding="utf-8")
    assert 'class="status"' in shell and "../assets/cake.svg" in shell
    css = (DASHBOARD / "src" / "styles.css").read_text(encoding="utf-8")
    assert "prefers-reduced-motion" in css
    for name in ("SigningOut.vue", "Saving.vue"):
        source = (COMPONENTS / name).read_text(encoding="utf-8")
        assert "<StatusCard" in source and "failed:" in source and ':failed="failed"' in source


def test_app_drives_the_sign_out_card_from_the_real_logout_call():
    app = APP.read_text(encoding="utf-8")
    auth = AUTH.read_text(encoding="utf-8")
    assert "return reached" in auth
    assert "const signingOut = ref(false)" in app
    assert "if (signingOut.value) return 'signing-out'" in app
    assert "<SigningOut v-else-if=\"view === 'signing-out'\" :failed=\"logoutFailed\" />" in app
    body = app[app.index("async function onLogout"):app.index("const RECENT_LIMIT")]
    # The card goes up before the stream stops, and is released only after logout() resolves.
    assert body.index("signingOut.value = true") < body.index("stopLive()") < body.index("await logout()")
    assert body.index("await logout()") < body.index("signingOut.value = false")
    assert "SIGNOUT_MIN_MS = 4000" in app and "SIGNOUT_FAILED_MS = 1500" in app


def test_app_shows_the_first_request_band_only_when_nothing_was_ever_sent():
    """Every month starts at zero, so a zero count is not enough: the record book has to
    have been read, and be empty."""
    app = APP.read_text(encoding="utf-8")
    assert "if (!summary.value || failed.value) return null" in app
    assert "const quietMonth = computed(() => requestCount.value === 0)" in app
    assert (
        "const firstRequest = computed(() => quietMonth.value && recentChecked.value && recent.value?.length === 0)"
        in app
    )
    load = app[app.index("async function loadRecent"):app.index("// A failed load shows the banner")]
    assert load.index("await getJson(") < load.index("recentChecked.value = true")
    assert '<FirstRequestCard v-if="firstRequest" />' in app
    assert '<dl v-if="!quietMonth" class="numbers wrap">' in app
    assert '<ModelsChart v-if="!quietMonth"' in app


def test_dashboard_loads_nothing_from_another_server():
    """The privacy page says so: fonts and images are our own files."""
    sources = [DASHBOARD / "index.html", *sorted((DASHBOARD / "src").rglob("*.vue")), *sorted((DASHBOARD / "src").rglob("*.css"))]
    for path in sources:
        text = path.read_text(encoding="utf-8")
        assert "googleapis.com" not in text and "gstatic.com" not in text, path.name
        assert not re.search(r'(?:src|url\()=?["\']?https?:', text), path.name
    css = (DASHBOARD / "src" / "styles.css").read_text(encoding="utf-8")
    fonts = re.findall(r"url\('\./(assets/fonts/[^']+)'\)", css)
    assert len(fonts) == 3
    for font in fonts:
        assert (DASHBOARD / "src" / font).read_bytes()[:4] == b"wOF2", font



# --- real renders --------------------------------------------------------------------


def test_cards_render():
    signing_out, signing_out_failed, login, first = _render([
        {"component": "SigningOut.vue", "props": {}},
        {"component": "SigningOut.vue", "props": {"failed": True}},
        {"component": "LoginScreen.vue", "props": {}},
        {"component": "FirstRequestCard.vue", "props": {}},
    ])

    # SigningOut: heading, the saved-data sentence, a moving cake.
    assert "Signing you out" in signing_out
    assert "Your spend, keys, and findings stay saved. You&#39;ll see them again next time you sign in." in signing_out
    assert re.search(r'<img class="cake"[^>]*>', signing_out) and "still" not in signing_out

    # SigningOut with failed=true: the device-only sentence, and the cake stopped.
    assert "Signing you out" in signing_out_failed
    assert "Couldn&#39;t reach the server, so you&#39;re signed out on this device only." in signing_out_failed
    assert "stay saved" not in signing_out_failed
    # The renderer may order the static and dynamic classes either way.
    assert re.search(r'<img class="(cake still|still cake)"[^>]*>', signing_out_failed)

    # LoginScreen: the New here line with its link, still under the button, and the note
    # closed until someone presses it.
    assert "New here? Install the CLI first, about three minutes." in login
    # Scoped styles stamp a data-v attribute on every element, so match around it.
    assert re.search(rf'<a href="{re.escape(HOW_TO_URL)}"[^>]*>Set up slice</a>', login)
    assert login.index("Log in with GitHub") < login.index("New here?")
    dialog = re.search(r"<dialog[^>]*>", login).group(0)
    assert " open" not in dialog
    assert ">Yes, I agree</button>" in login and ">No</button>" in login

    # First-request band: its lines and link.
    assert "Send your first request" in first
    assert "export ANTHROPIC_BASE_URL=https://api.sliceapp.dev" in first
    assert re.search(r"<b[^>]*>\(your own Anthropic key\)</b>", first)
    assert re.search(r"<b[^>]*>\(your slice key\)</b>", first)
    assert f'href="{HOW_TO_URL}"' in first and "Full setup, step by step" in first
    assert "slice use claude-code" in first
    assert ">Copy</button>" in first


def test_login_screen_returning_mode_renders():
    returning, plain = _render([
        {"component": "LoginScreen.vue", "props": {"signedOut": True}, "storage": {"slice:last_login": "jjk30"}},
        {"component": "LoginScreen.vue", "props": {"signedOut": True}},
    ])

    # A remembered name: Welcome back, the switch link, no Signed out.
    assert "Welcome back, jjk30." in returning
    assert "Use a different account" in returning
    assert "Signed out" not in returning
    assert "See where your AI money goes." not in returning

    # No remembered name: the plain screen.
    assert "See where your AI money goes." in plain
    assert "Signed out" in plain
    assert "Use a different account" not in plain
    assert "Welcome back" not in plain

    # Both modes keep the one button and the New here line under it.
    for html in (returning, plain):
        assert html.index("Log in with GitHub") < html.index("New here? Install the CLI first, about three minutes.")


# --- Phase 29: the AWS block on the settings screen --------------------------------


def _connect_info(mode, status, role_arn=None):
    return {"mode": mode, "status": status, "role_arn": role_arn, "quick_create_url": None if mode == "operator" else "https://console.aws.amazon.com/x"}


def test_setup_screen_source_shows_the_aws_block_for_every_account():
    source = (COMPONENTS / "SetupScreen.vue").read_text(encoding="utf-8")
    assert "const showAws = computed(() => awsMode.value !== null)" in source
    assert "Stop scanning AWS? Your AI spend data stays." in source
    assert "slice scans its own AWS account. No role needed." in source
    assert "await awsCall('DELETE')" in source and "await awsCall('POST', {})" in source


def test_app_hides_the_findings_panel_unless_connected():
    app = APP.read_text(encoding="utf-8")
    assert "return Boolean(c && c.status === 'connected')" in app
    assert "c.mode === 'operator' ||" not in app


def test_setup_screen_renders_disconnect_and_reconnect():
    connected, operator_on, operator_off, plain = _render([
        {"component": "SetupScreen.vue", "props": {"mode": "settings", "connectInfo": _connect_info("connect", "connected", "arn:aws:iam::123456789012:role/slice-scanner")}},
        {"component": "SetupScreen.vue", "props": {"mode": "settings", "connectInfo": _connect_info("operator", "connected")}},
        {"component": "SetupScreen.vue", "props": {"mode": "settings", "connectInfo": _connect_info("operator", "not_connected")}},
        {"component": "SetupScreen.vue", "props": {"mode": "settings", "connectInfo": _connect_info("connect", "pending")}},
    ])

    # A connected account: the status, what is scanned, and Disconnect (no role form).
    assert re.search(r"<b[^>]*>connected</b>", connected)
    assert "Scanning arn:aws:iam::123456789012:role/slice-scanner once a day." in connected
    assert ">Disconnect</button>" in connected
    assert "Create the read-only role in AWS" not in connected and ">Reconnect</button>" not in connected

    # The operator scanning its own account: the same card, its own scanning line.
    assert re.search(r"<b[^>]*>connected</b>", operator_on)
    assert "Scanning slice&#39;s own AWS account once a day." in operator_on
    assert ">Disconnect</button>" in operator_on and ">Reconnect</button>" not in operator_on

    # The operator switched off: Reconnect and the no-role line, nothing else.
    assert re.search(r"<b[^>]*>not connected</b>", operator_off)
    assert "slice scans its own AWS account. No role needed." in operator_off
    assert ">Reconnect</button>" in operator_off
    assert ">Disconnect</button>" not in operator_off and "Role ARN" not in operator_off

    # Everyone else, not connected: the role flow as today.
    assert re.search(r"<b[^>]*>not connected</b>", plain)
    assert "Create the read-only role in AWS" in plain and 'aria-label="Role ARN"' in plain
    assert ">Disconnect</button>" not in plain and ">Reconnect</button>" not in plain

    # The AWS mark in every state, one size, one alt text, and never the word as a label.
    for html in (connected, operator_on, operator_off, plain):
        marks = re.findall(r'<img class="aws-mark"[^>]*>', html)
        assert len(marks) == 1 and 'alt="AWS"' in marks[0], marks
        assert "Connect AWS (optional)" not in html
        # Settings: one Save.
        assert html.count('class="btn submit"') == 1
        assert html.count(">Save</button>") == 1 and "Save and continue" not in html
        assert 'aria-label="Monthly budget cap in dollars"' in html
        assert 'href="https://sliceapp.dev/privacy"' in html


def test_setup_screen_has_one_save_and_the_mark_is_one_size():
    source = (COMPONENTS / "SetupScreen.vue").read_text(encoding="utf-8")
    assert source.count('class="btn submit"') == 1
    assert "saveBudgetIfChanged" in source and "capChanged" in source
    # The mark is styled once, so both states share its size.
    assert source.count("class=\"aws-mark\"") == 1
    assert ".aws-mark {\n  height: 32px;" in source
    # App.vue no longer listens for a close; the one Save's done brings the dashboard back.
    app = APP.read_text(encoding="utf-8")
    assert '@close=' not in app and '@done="onSettingsDone"' in app


def test_setup_screen_onboarding_mode_is_unchanged():
    html, = _render([
        {"component": "SetupScreen.vue", "props": {"mode": "onboarding", "connectInfo": _connect_info("connect", "pending")}},
    ])
    assert "Two quick things" in html
    assert ">Save and continue</button>" in html and html.count('class="btn submit"') == 1
    assert "Connect AWS later" in html
    assert "Monthly budget cap" not in html
    assert re.search(r'<img class="aws-mark"[^>]*alt="AWS"', html)


def test_aws_bill_tile_points_at_settings():
    app = APP.read_text(encoding="utf-8")
    assert '<button class="link" type="button" @click="openSettings">Connect it in Settings</button>' in app
    assert "in the scanner" not in app
    html, = _render([
        {"component": "KpiTile.vue", "props": {"label": "bill", "value": "Not connected", "words": True}},
    ])
    assert re.search(r'<dd class="[^"]*words[^"]*"[^>]*>Not connected</dd>', html)


def test_aws_bill_tile_says_no_data_yet_while_the_daily_pull_is_pending():
    """AWS switched on with no bill yet is not "Not connected": the tile says to wait."""
    waiting = "slice checks your AWS bill once a day."
    app = APP.read_text(encoding="utf-8")
    assert "'No data yet'" in app
    assert waiting in app
    assert "awsConn.value?.status" in app
    html, = _render([
        {"component": "KpiTile.vue", "props": {"label": "bill", "value": "No data yet", "words": True, "sub": waiting}},
    ])
    assert re.search(r'<dd class="[^"]*words[^"]*"[^>]*>No data yet</dd>', html)
    assert waiting in html


def test_aws_bill_tile_carries_the_mark_and_the_others_do_not():
    """The AWS mark stands before the label "bill"; a plain tile renders no image."""
    app = APP.read_text(encoding="utf-8")
    assert 'label="bill" :icon="awsMark" icon-alt="AWS"' in app
    assert "import awsMark from './assets/aws-mark.svg'" in app

    aws, plain, loading, failed = _render([
        {"component": "KpiTile.vue", "props": {"label": "bill", "icon": "/aws-mark.svg", "iconAlt": "AWS", "value": "$12.34", "sub": "$3.25 yesterday"}},
        {"component": "KpiTile.vue", "props": {"label": "Requests", "value": "12"}},
        {"component": "KpiTile.vue", "props": {"label": "Requests"}},
        {"component": "KpiTile.vue", "props": {"label": "Requests", "failed": True}},
    ])
    assert re.search(r'<dt class="kpi-label"[^>]*><img class="kpi-icon" src="/aws-mark.svg" alt="AWS"[^>]*>bill</dt>', aws)
    assert ">$12.34</dd>" in aws and "$3.25 yesterday" in aws
    assert "<img" not in plain and ">12</dd>" in plain
    # No figure yet is never shown as a zero.
    assert "Loading" in loading and re.search(r">-</dd>", failed)


def test_new_key_warns_before_it_revokes():
    """A rotate revokes every live key on the account, so the button asks first."""
    source = (COMPONENTS / "SliceKeyCard.vue").read_text(encoding="utf-8")
    assert "This turns off every key you have now," in source and "Keep my key" in source
    start = source[source.index("function startRotate"):source.index("async function rotate")]
    assert "if (card.value) asking.value = true" in start
    assert '@click="startRotate"' in source and source.count('@click="rotate"') == 1


# --- The saving card and the in-place AWS refetch ----------------------------------


def test_saving_card_renders_both_sentences():
    saving, saving_failed = _render([
        {"component": "Saving.vue", "props": {}},
        {"component": "Saving.vue", "props": {"failed": True}},
    ])
    assert "Saving your settings" in saving
    assert "Bringing your dashboard up to date so it shows what you just changed." in saving
    assert re.search(r'<img class="cake"[^>]*>', saving) and "still" not in saving

    assert "Saving your settings" in saving_failed
    assert "Couldn&#39;t save. Your changes are still on the form, try again." in saving_failed
    assert "Bringing your dashboard" not in saving_failed
    assert re.search(r'<img class="(cake still|still cake)"[^>]*>', saving_failed)


def test_app_shows_the_saving_card_and_refetches_before_hiding_it():
    app = APP.read_text(encoding="utf-8")
    assert "import Saving from './components/Saving.vue'" in app
    assert "if (savingSettings.value) return 'saving'" in app
    assert "<Saving v-else-if=\"view === 'saving'\" />" in app
    assert "SAVE_MIN_MS = 1500" in app
    body = app[app.index("async function onSettingsDone"):app.index("async function refreshAws")]
    # Card up, then the one refetch of everything, then the hold, then the card down.
    assert body.index("savingSettings.value = true") < body.index("await loadAll()")
    assert body.index("await loadAll()") < body.index("SAVE_MIN_MS - (Date.now() - shownAt)")
    assert body.index("SAVE_MIN_MS") < body.index("savingSettings.value = false")
    # loadAll is the whole dashboard: aggregates (summary, models, teams, AWS cost, AWS
    # connection, findings) plus recent calls, in one go.
    load_all = app[app.index("async function loadAll"):app.index("// The slice-key card")]
    assert "Promise.all([loadAggregates(), loadRecent()])" in load_all
    aggregates = app[app.index("async function loadAggregates"):app.index("function normalizeRecent")]
    for call in ("/dashboard/summary", "/dashboard/models", "/dashboard/teams", "getAwsCost()", "getScannerConnect()", "getFindings()"):
        assert call in aggregates, call
    # A failed save never reaches this: Settings emits done only after its writes went through.
    setup = (COMPONENTS / "SetupScreen.vue").read_text(encoding="utf-8")
    save = setup[setup.index("async function saveAndContinue"):setup.index("async function connectAws")]
    assert save.index("if (!res.ok)") < save.index("emit('done')")
    assert "if (isSettings.value && !(await saveBudgetIfChanged())) return" in save


def test_aws_changes_refetch_in_place():
    setup = (COMPONENTS / "SetupScreen.vue").read_text(encoding="utf-8")
    assert "defineEmits(['done', 'budget-saved', 'aws-changed', 'cap-preview'])" in setup
    # After the shared connect/disconnect call and after a role connect, once the
    # screen has re-read its own status.
    aws_call = setup[setup.index("async function awsCall"):setup.index("async function reconnectOperator")]
    assert aws_call.index("await loadConnect()") < aws_call.index("emit('aws-changed')")
    connect = setup[setup.index("async function connectAws"):]
    assert connect.index("await loadConnect()") < connect.index("emit('aws-changed')")
    assert setup.count("emit('aws-changed')") == 2

    app = APP.read_text(encoding="utf-8")
    assert '@aws-changed="refreshAws"' in app
    refresh = app[app.index("async function refreshAws"):app.index("// Phase 25: the cap was saved")]
    assert "Promise.all([getAwsCost(), getScannerConnect(), getFindings()])" in refresh
    for line in ("awsCost.value = a", "awsConn.value = conn", "findings.value = f"):
        assert line in refresh, line



def test_app_retries_the_aws_refetch_while_waiting_and_stops_on_logout():
    """While the bill tile says "No data yet" refreshAws runs again on a timer, a bounded
    number of times, and sign-out and unmount clear that timer."""
    app = APP.read_text(encoding="utf-8")
    assert "const AWS_RETRY_MS = 15000" in app and "const AWS_RETRY_MAX = 8" in app
    refresh = app[app.index("async function refreshAws"):app.index("// Phase 25: the cap was saved")]
    # A call that is not the timer's own (an aws-changed event) starts the count again.
    assert "if (retry !== true) awsRetries = 0" in refresh
    assert "!awsWaiting.value || awsRetries >= AWS_RETRY_MAX) return" in refresh
    assert "awsRetryTimer = setTimeout(" in refresh and "}, AWS_RETRY_MS)" in refresh
    assert "refreshAws(true)" in refresh
    assert "if (awsRetryTimer) clearTimeout(awsRetryTimer)" in app
    logout = app[app.index("async function onLogout"):app.index("const RECENT_LIMIT")]
    assert "stopAwsRetry()" in logout
    unmount = app[app.index("onBeforeUnmount("):app.index("// ---- derived display values")]
    assert "stopAwsRetry()" in unmount


# --- Phase 30: the dashboard and settings paths ---------------------------------------


def test_app_reads_and_writes_the_two_page_paths():
    app = APP.read_text(encoding="utf-8")
    assert "const DASHBOARD_PATH = '/dashboard'" in app and "const SETTINGS_PATH = '/settings'" in app
    assert "return window.location.pathname" in app
    # Opening Settings pushes /settings; Save's done pushes /dashboard; sign-out ends on /dashboard.
    opens = app[app.index("function openSettings"):app.index("function onPopState")]
    assert "settingsOpen.value = true" in opens and "pushPath(SETTINGS_PATH)" in opens
    done = app[app.index("async function onSettingsDone"):app.index("async function refreshAws")]
    assert "settingsOpen.value = false" in done and "pushPath(DASHBOARD_PATH)" in done
    logout = app[app.index("async function onLogout"):app.index("const RECENT_LIMIT")]
    assert "replaceState({}, '', DASHBOARD_PATH)" in logout
    assert "window.history.pushState({}, '', path)" in app
    # On load a confirmed session at /settings opens Settings; the back button follows the path.
    mount = app[app.index("onMounted(async () => {"):app.index("onBeforeUnmount(", app.index("onMounted(async () => {"))]
    assert "settingsOpen.value = currentPath() === SETTINGS_PATH" in mount
    assert "window.addEventListener('popstate', onPopState)" in mount
    assert "window.removeEventListener('popstate', onPopState)" in app
    assert '@click="openSettings"' in app
    # The other views never touch the path: no push in the sign-out or saving card paths.
    assert app.count("pushPath(") == 4  # the helper's own definition plus its three callers



def test_dashboard_links_use_the_clean_how_to_url():
    """Phase 31: the How to button, the Set up slice link and the Full setup link all
    point at /how-to (with #install where they did), never how-to.html."""
    app = APP.read_text(encoding="utf-8")
    login = (COMPONENTS / "LoginScreen.vue").read_text(encoding="utf-8")
    card = (COMPONENTS / "FirstRequestCard.vue").read_text(encoding="utf-8")
    assert 'href="https://sliceapp.dev/how-to" target="_blank" rel="noopener">How to</a>' in app
    assert 'href="https://sliceapp.dev/how-to">Set up slice</a>' in login
    assert 'href="https://sliceapp.dev/how-to" target="_blank" rel="noopener">Full setup, step by step</a>' in card
    for source in (app, login, card):
        assert "how-to.html" not in source


def test_a_long_figure_shrinks_and_never_breaks_over_two_lines():
    """At 1440 wide "$12.34" once split after the decimal point."""
    tile = (COMPONENTS / "KpiTile.vue").read_text(encoding="utf-8")
    budget = (COMPONENTS / "TeamBudgets.vue").read_text(encoding="utf-8")
    for source in (tile, budget):
        assert "container-type: inline-size;" in source
        assert "white-space: nowrap;" in source and "100cqi / (var(--chars)" in source
    figure, words = _render([
        {"component": "KpiTile.vue", "props": {"label": "Saved this month", "value": "$123.45"}},
        {"component": "KpiTile.vue", "props": {"label": "bill", "value": "Not connected", "words": True}},
    ])
    assert "--chars:7" in figure.replace(" ", "")
    assert "--chars" not in words


def test_dashboard_is_laid_out_for_phones_both_ways_up():
    sideways = "@media (max-height: 520px) and (min-aspect-ratio: 4/3)"
    for path in (APP, *(COMPONENTS / f"{n}.vue" for n in ("LoginScreen", "TeamBudgets", "PrivacyNote", "SetupScreen", "StatusCard"))):
        assert sideways in path.read_text(encoding="utf-8"), path.name
    assert "viewport-fit=cover" in (DASHBOARD / "index.html").read_text(encoding="utf-8")
    assert "env(safe-area-inset-left)" in (DASHBOARD / "src" / "styles.css").read_text(encoding="utf-8")
    note = (COMPONENTS / "PrivacyNote.vue").read_text(encoding="utf-8")
    foot = note[note.index('<div class="foot">'):note.index("</dialog>")]
    assert "Yes, I agree" in foot and ">No</button>" in foot



# --- The key under "Latest calls" ------------------------------------------------------

KEY_TEXTS = ("slice picked a cheaper model", "answered", "a repeat, free", "it failed, no charge")


def test_latest_calls_carries_a_key_to_its_marks():
    source = (COMPONENTS / "RecentCalls.vue").read_text(encoding="utf-8")
    assert '<ul v-if="rows && rows.length" class="key" aria-label="What the marks mean">' in source
    for line in (
        "<li><s>asked for</s> <b>used</b> slice picked a cheaper model</li>",
        '<li><span class="tag ok">OK</span> answered</li>',
        '<li><span class="tag cached">Cached</span> a repeat, free</li>',
        '<li><span class="tag bad">error</span> it failed, no charge</li>',
    ):
        assert line in source, line
    # An item never breaks inside: the first .key li rule (the phone one comes later) says so.
    key_li = re.search(r"\.key li \{([^}]*)\}", source).group(1)
    assert "white-space: nowrap;" in key_li and "display: inline-flex;" in key_li

    row = {"key": "db:1", "created_at": "2026-12-24T02:17:00Z", "team": None, "model": "claude-haiku-4-5",
           "routed_from": "claude-sonnet-5", "status": 200, "cost": 0.000092, "cached": False}
    shown, empty, loading, failed = _render([
        {"component": "RecentCalls.vue", "props": {"rows": [row], "month": "2026-12"}},
        {"component": "RecentCalls.vue", "props": {"rows": [], "month": "2026-12"}},
        {"component": "RecentCalls.vue", "props": {"rows": None, "month": "2026-12"}},
        {"component": "RecentCalls.vue", "props": {"rows": None, "month": "2026-12", "failed": True}},
    ])

    # With a row the key sits between the heading and the table, four items in order.
    assert shown.index("Latest calls") < shown.index('class="key"') < shown.index("<table")
    key = shown[shown.index('<ul class="key"'):shown.index("</ul>")]
    assert 'aria-label="What the marks mean"' in key and key.count("<li") == 4
    assert re.search(r"<s[^>]*>asked for</s>", key) and re.search(r"<b[^>]*>used</b>", key)
    for tag, word in (("tag ok", "OK"), ("tag cached", "Cached"), ("tag bad", "error")):
        assert re.search(rf'<span class="{tag}"[^>]*>{word}</span>', key), tag
    positions = [key.index(text) for text in KEY_TEXTS]
    assert positions == sorted(positions)

    # No table, no key: an empty list, a load still running, a load that failed.
    for html in (empty, loading, failed):
        assert 'class="key"' not in html and "<table" not in html
        for text in KEY_TEXTS:
            assert text not in html
    assert "No requests recorded yet." in empty and "Loading" in loading
