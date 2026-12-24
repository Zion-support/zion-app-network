"""Temporary read-only focus diagnostics for two reproduced CI subcases.

Remove this helper and its call sites after collecting diagnostic evidence.
Never use this instrumentation as a release gate or product focus workaround.
"""
from contextlib import contextmanager
import json

_PREFIX = "[zion-focus-diagnostic] "
_MAX_EVENTS = 240

# Event callbacks do not change focus, history, the DOM, or event defaults.
# Avoid layout-forcing rectangle reads until the final failure/pass snapshot.
_INIT = r"""
(() => {
  if (location.origin !== 'https://ziontechgroup.com' ||
      !location.pathname.startsWith('/zion-app-network/')) return;
  const describe = el => el instanceof Element ? {
    tag: el.tagName, id: el.id || null, href: el.getAttribute('href'),
    tabindex: el.getAttribute('tabindex')
  } : null;
  function record(event) {
    if (event && (event.type === 'keydown' || event.type === 'keyup') &&
        !['Tab', 'Enter'].includes(event.key)) return;
    const value = {
      event: event ? event.type : 'init',
      elapsedMs: Math.round(performance.now()), documentStart: performance.timeOrigin,
      path: location.pathname, hash: location.hash,
      ready: document.readyState, visibility: document.visibilityState,
      documentFocus: document.hasFocus(),
      active: describe(document.activeElement),
      target: describe(event?.target), related: describe(event?.relatedTarget),
      key: event?.key || null, shift: event?.shiftKey || false,
      persisted: typeof event?.persisted === 'boolean' ? event.persisted : null,
      trusted: event?.isTrusted ?? null,
      viewport: [innerWidth, innerHeight], scroll: [scrollX, scrollY]
    };
    console.debug('[zion-focus-diagnostic] ' + JSON.stringify(value));
  }
  const passive = {capture: true, passive: true};
  for (const kind of ['focusin', 'focusout', 'keydown', 'keyup', 'visibilitychange']) {
    document.addEventListener(kind, record, passive);
  }
  for (const kind of ['pageshow', 'pagehide', 'hashchange', 'load', 'focus', 'blur']) {
    window.addEventListener(kind, record, {passive: true});
  }
  record(null);
})();
"""

_SNAPSHOT = r"""
selectors => {
  function summarize(el) {
    if (!(el instanceof Element)) return null;
    const r = el.getBoundingClientRect(), style = getComputedStyle(el);
    return {tag: el.tagName, id: el.id || null, href: el.getAttribute('href'),
      tabindex: el.getAttribute('tabindex'),
      rect: [r.x, r.y, r.width, r.height],
      style: [style.display, style.visibility, style.outlineStyle]};
  }
  return {
    path: location.pathname, hash: location.hash, ready: document.readyState,
    visibility: document.visibilityState, documentFocus: document.hasFocus(),
    viewport: [innerWidth, innerHeight], visualViewport: window.visualViewport ?
      [window.visualViewport.width, window.visualViewport.height] : null,
    scroll: [scrollX, scrollY], active: summarize(document.activeElement),
    targets: selectors.map(selector => ({
      selector, matches: document.querySelectorAll(selector).length,
      element: summarize(document.querySelector(selector))
    }))
  };
}
"""


@contextmanager
def focus_trace(page, *, enabled, label, selectors):
    """Collect diagnostics for one case without altering its assertions or flow."""
    if not enabled:
        yield
        return

    records = []
    dropped = 0
    errors = []
    session = None
    identifier = None
    listener_installed = False
    outcome = "pass"

    def capture(message):
        nonlocal dropped
        if not message.text.startswith(_PREFIX):
            return
        try:
            item = json.loads(message.text[len(_PREFIX):])
        except (TypeError, ValueError):
            return
        if len(records) == _MAX_EVENTS:
            records.pop(0)
            dropped += 1
        records.append(item)

    try:
        page.on("console", capture)
        listener_installed = True
        # Add the passive observer only while this one Chromium case is active.
        # Unlike page.add_init_script, a CDP new-document script can be removed.
        session = page.context.new_cdp_session(page)
        identifier = session.send("Page.addScriptToEvaluateOnNewDocument",
                                  {"source": _INIT})["identifier"]
    except Exception as exc:
        errors.append(f"setup {type(exc).__name__}: {exc}")

    try:
        yield
    except BaseException:
        outcome = "error"
        raise
    finally:
        snapshot = None
        try:
            snapshot = page.evaluate(_SNAPSHOT, list(selectors))
        except Exception as exc:
            errors.append(f"snapshot {type(exc).__name__}: {exc}")

        if session is not None:
            try:
                if identifier is not None:
                    session.send("Page.removeScriptToEvaluateOnNewDocument",
                                 {"identifier": identifier})
            except Exception as exc:
                errors.append(f"remove script {type(exc).__name__}: {exc}")
            finally:
                try:
                    session.detach()
                except Exception as exc:
                    errors.append(f"detach {type(exc).__name__}: {exc}")
        if listener_installed:
            try:
                page.remove_listener("console", capture)
            except Exception as exc:
                errors.append(f"remove listener {type(exc).__name__}: {exc}")

        print("FOCUS_DIAGNOSTIC " + json.dumps({
            "case": label, "outcome": outcome, "dropped": dropped,
            "errors": errors, "events": records, "snapshot": snapshot
        }, ensure_ascii=False), flush=True)
