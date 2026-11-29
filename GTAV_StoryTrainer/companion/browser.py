"""The phone's real web browser (Safari app): a Chromium (Qt WebEngine) window that sits exactly over the in-game
phone's screen, on top of the game. Every site renders; you scroll, click and type in it directly; logins are kept.
iOS-Safari-style toolbar at the bottom: back, forward, address/search, reload, share, done. Share (or right-click an
image) sends the link or the picture to a friend from your in-game phone.

Run by companion.py. It talks over stdin/stdout, one JSON object per line:
  in : {"cmd":"show","x":..,"y":..,"w":..,"h":..,"radius":..,"url":"...","friends":[{"id":"3","name":"Hector"}],"gta":"0x7600003"}
       {"cmd":"hide"}  {"cmd":"quit"}
  out: {"ev":"ready"}  {"ev":"closed"}  {"ev":"share","to":"3","url":"...","title":"...","kind":"link"|"image","alt":"..."}
"""
from __future__ import annotations

import json
import os
import sys
import threading
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "xcb")      # X11 (XWayland): the same coordinates as the game window
os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
os.environ["QT_SCALE_FACTOR"] = "1"
os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu-sandbox --autoplay-policy=no-user-gesture-required")

from PyQt6.QtCore import QObject, QRectF, Qt, QUrl, pyqtSignal
from PyQt6.QtGui import QAction, QKeySequence, QPainterPath, QRegion, QShortcut
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import QApplication, QHBoxLayout, QLineEdit, QMenu, QToolButton, QVBoxLayout, QWidget

HERE = Path(__file__).resolve().parent
MOBILE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
             "Version/18.0 Mobile/15E148 Safari/604.1")
HOME = "https://duckduckgo.com/"

STYLE = """
QWidget#bar { background: #1c1c1e; }
QToolButton { color: #0a84ff; background: transparent; border: none; font-size: 22px; padding: 2px 8px; }
QToolButton:disabled { color: #48484a; }
QToolButton#done { font-size: 16px; font-weight: 600; }
QLineEdit { background: #2c2c2e; color: #ffffff; border: none; border-radius: 10px; padding: 7px 10px;
            font-size: 15px; selection-background-color: #0a84ff; }
QMenu { background: #2c2c2e; color: white; border: 1px solid #3a3a3c; padding: 6px; font-size: 14px; }
QMenu::item { padding: 7px 18px; border-radius: 6px; }
QMenu::item:selected { background: #0a84ff; }
"""


def emit(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


class Stdin(QObject):
    line = pyqtSignal(str)

    def start(self):
        def run():
            for raw in sys.stdin:
                self.line.emit(raw.strip())
            self.line.emit('{"cmd":"quit"}')
        threading.Thread(target=run, daemon=True).start()


def activate_x11_window(win_id: str) -> None:
    """Give the keyboard and mouse back to the game."""
    try:
        from Xlib import X, display, protocol
        d = display.Display()
        root = d.screen().root
        wid = int(win_id, 16) if isinstance(win_id, str) else int(win_id)
        w = d.create_resource_object("window", wid)
        ev = protocol.event.ClientMessage(window=w, client_type=d.intern_atom("_NET_ACTIVE_WINDOW"),
                                          data=(32, [1, X.CurrentTime, 0, 0, 0]))
        root.send_event(ev, event_mask=X.SubstructureRedirectMask | X.SubstructureNotifyMask)
        w.set_input_focus(X.RevertToParent, X.CurrentTime)
        d.flush()
        d.close()
    except Exception as e:  # not fatal: clicking the game gives it focus too
        sys.stderr.write(f"activate failed: {e}\n")


class Browser(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setStyleSheet(STYLE)
        self.friends: list[dict] = []
        self.gta = ""
        self.radius = 30
        self.profile = QWebEngineProfile("leonida-phone", self)
        store = HERE / "browser_profile"
        self.profile.setPersistentStoragePath(str(store))
        self.profile.setCachePath(str(store / "cache"))
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
        self.profile.setHttpUserAgent(MOBILE_UA)
        self.view = QWebEngineView(self)
        self.view.setPage(QWebEnginePage(self.profile, self.view))
        self.view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.view.customContextMenuRequested.connect(self.context_menu)
        self.view.urlChanged.connect(lambda u: (self.address.setText(u.toString()), self.update_nav()))
        self.view.loadFinished.connect(lambda _: self.update_nav())

        bar = QWidget(self)
        bar.setObjectName("bar")
        h = QHBoxLayout(bar)
        h.setContentsMargins(8, 6, 8, 10)
        h.setSpacing(2)
        self.back = self.button("‹", self.view.back)
        self.fwd = self.button("›", self.view.forward)
        self.address = QLineEdit()
        self.address.setPlaceholderText("Search or enter website")
        self.address.returnPressed.connect(self.go)
        reload_ = self.button("⟳", self.view.reload)
        share = self.button("⇪", self.share_menu)
        done = self.button("Done", self.close_browser)
        done.setObjectName("done")
        for w in (self.back, self.fwd):
            h.addWidget(w)
        h.addWidget(self.address, 1)
        for w in (reload_, share, done):
            h.addWidget(w)

        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        v.addWidget(self.view, 1)
        v.addWidget(bar)
        QShortcut(QKeySequence("Escape"), self, activated=self.close_browser)
        QShortcut(QKeySequence("Ctrl+L"), self, activated=lambda: (self.address.setFocus(), self.address.selectAll()))
        self.view.setUrl(QUrl(HOME))

    def button(self, text, fn):
        b = QToolButton()
        b.setText(text)
        b.clicked.connect(fn)
        return b

    def update_nav(self):
        hist = self.view.history()
        self.back.setEnabled(hist.canGoBack())
        self.fwd.setEnabled(hist.canGoForward())

    def go(self):
        t = self.address.text().strip()
        if not t:
            return
        if " " not in t and "." in t:
            url = t if "://" in t else "https://" + t
        else:
            url = "https://duckduckgo.com/?q=" + QUrl.toPercentEncoding(t).data().decode()
        self.view.setUrl(QUrl(url))
        self.view.setFocus()

    # --- sharing ---
    def share_to(self, friend: dict, url: str, title: str, kind: str, alt: str = ""):
        emit({"ev": "share", "to": friend["id"], "url": url, "title": title, "kind": kind, "alt": alt})

    def friends_menu(self, parent: QMenu, label: str, url: str, title: str, kind: str, alt: str = ""):
        sub = parent.addMenu(label)
        if not self.friends:
            a = sub.addAction("No friends yet (add some on VibeLine)")
            a.setEnabled(False)
        for f in self.friends:
            sub.addAction(f["name"], lambda f=f: self.share_to(f, url, title, kind, alt))

    def share_menu(self):
        m = QMenu(self)
        self.friends_menu(m, "Send link to...", self.view.url().toString(), self.view.title(), "link")
        m.addAction("Copy link", lambda: QApplication.clipboard().setText(self.view.url().toString()))
        m.exec(self.mapToGlobal(self.rect().bottomRight()) - m.sizeHint().bottomRight())

    def context_menu(self, pos):
        req = self.view.lastContextMenuRequest()
        m = QMenu(self)
        m.addAction("Back", self.view.back).setEnabled(self.view.history().canGoBack())
        m.addAction("Reload", self.view.reload)
        if req is not None:
            media = req.mediaUrl().toString()
            link = req.linkUrl().toString()
            if media and req.mediaType() == req.MediaType.MediaTypeImage:
                m.addSeparator()
                self.friends_menu(m, "Send this image to...", media, self.view.title(), "image", req.linkText() or "")
            if link:
                m.addSeparator()
                m.addAction("Open link", lambda: self.view.setUrl(QUrl(link)))
                self.friends_menu(m, "Send this link to...", link, req.linkText() or link, "link")
        m.addSeparator()
        self.friends_menu(m, "Send this page to...", self.view.url().toString(), self.view.title(), "link")
        m.exec(self.view.mapToGlobal(pos))

    # --- showing ---
    def show_at(self, cmd: dict):
        self.friends = cmd.get("friends", [])
        self.gta = cmd.get("gta", "")
        self.radius = int(cmd.get("radius", 30))
        self.setGeometry(int(cmd["x"]), int(cmd["y"]), max(200, int(cmd["w"])), max(300, int(cmd["h"])))
        if cmd.get("url"):
            self.view.setUrl(QUrl(cmd["url"]))
        self.show()
        self.raise_()
        self.activateWindow()
        self.view.setFocus()

    def resizeEvent(self, e):
        path = QPainterPath()
        r = float(self.radius)
        # square top (it meets the phone's status bar), rounded bottom like the phone screen
        path.addRoundedRect(QRectF(0, -r, self.width(), self.height() + r), r, r)
        self.setMask(QRegion(path.toFillPolygon().toPolygon()))
        super().resizeEvent(e)

    def close_browser(self):
        self.hide()
        emit({"ev": "closed"})
        if self.gta:
            activate_x11_window(self.gta)


class PhoneWindow(QWidget):
    """The iFruit phone: a transparent window with the phone page (HTML) and, for Eyefind, a real web view placed
    exactly in the phone's screen. Sized from the 430x900 design, scaled to the height the game asks for."""
    DESIGN_W, DESIGN_H = 430, 900
    WEB = (20, 20 + 54, 390, 860 - 54 - 120)  # x, y, w, h of the browsing area inside the design

    def __init__(self, browser: "Browser"):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.gta = ""
        self.zoom = 1.0
        self.ui = QWebEngineView(self)
        self.ui.page().setBackgroundColor(Qt.GlobalColor.transparent)
        self.ui.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        # the real web, sharing the browser's profile (logins, cookies)
        self.web = QWebEngineView(self)
        self.web.setPage(QWebEnginePage(browser.profile, self.web))
        self.web.hide()
        self.web.urlChanged.connect(lambda _: self.push_web())
        self.web.titleChanged.connect(lambda _: self.push_web())
        self.web.loadFinished.connect(lambda _: self.push_web())
        self.web.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.web.customContextMenuRequested.connect(self.web_menu)
        self.loaded_url = ""
        QShortcut(QKeySequence("Escape"), self, activated=self.close_phone)

    def show_at(self, cmd: dict):
        self.gta = cmd.get("gta", "")
        h = max(400.0, float(cmd["h"]))
        self.zoom = h / self.DESIGN_H
        w = self.DESIGN_W * self.zoom
        self.setGeometry(int(cmd["x"]), int(cmd["y"]), int(w), int(h))
        self.ui.setGeometry(0, 0, int(w), int(h))
        self.ui.setZoomFactor(self.zoom)
        x, y, ww, hh = self.WEB
        self.web.setGeometry(int(x * self.zoom), int(y * self.zoom), int(ww * self.zoom), int(hh * self.zoom))
        url = cmd.get("url", "")
        if url and url != self.loaded_url:
            self.loaded_url = url
            self.ui.setUrl(QUrl(url))
        else:
            self.ui.page().runJavaScript("window.phoneShown && phoneShown()")
        self.show()
        self.raise_()
        self.activateWindow()
        self.ui.setFocus()

    def close_phone(self):
        self.web.hide()
        self.hide()
        emit({"ev": "phone_closed"})
        if self.gta:
            activate_x11_window(self.gta)

    def push_web(self):
        h = self.web.history()
        state = {"url": self.web.url().toString(), "title": self.web.title(), "back": h.canGoBack(), "fwd": h.canGoForward()}
        self.ui.page().runJavaScript(f"window.onWeb && onWeb({json.dumps(state)})")

    def web_cmd(self, op: str, url: str):
        if op == "open":
            self.web.setUrl(QUrl(url or "https://duckduckgo.com/"))
            self.web.show()
            self.web.raise_()
            self.web.setFocus()
        elif op == "back":
            self.web.back()
        elif op == "forward":
            self.web.forward()
        elif op == "reload":
            self.web.reload()
        elif op == "close":
            self.web.hide()
            self.ui.setFocus()
        elif op == "hide":      # a sheet is open on top of the page
            self.web.hide()
        elif op == "unhide" and self.web.url().toString():
            self.web.show()

    def web_menu(self, pos):
        req = self.web.lastContextMenuRequest()
        m = QMenu(self)
        m.setStyleSheet(STYLE)
        m.addAction("Back", self.web.back)
        m.addAction("Reload", self.web.reload)
        if req is not None:
            media = req.mediaUrl().toString()
            if media and req.mediaType() == req.MediaType.MediaTypeImage:
                m.addSeparator()
                m.addAction("Send this image...", lambda: self.ui.page().runJavaScript(
                    f"shareSheet({json.dumps(media)}, {json.dumps(self.web.title())}, 'image')"))
            link = req.linkUrl().toString()
            if link:
                m.addAction("Send this link...", lambda: self.ui.page().runJavaScript(
                    f"shareSheet({json.dumps(link)}, {json.dumps(req.linkText() or link)}, 'link')"))
        m.exec(self.web.mapToGlobal(pos))


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Leonida Phone")
    app.setQuitOnLastWindowClosed(False)
    b = Browser()
    phone = PhoneWindow(b)
    reader = Stdin()

    def on_line(line: str):
        try:
            cmd = json.loads(line)
        except json.JSONDecodeError:
            return
        c = cmd.get("cmd")
        if c == "show":
            b.show_at(cmd)
        elif c == "hide":
            b.hide()
        elif c == "phone_show":
            phone.show_at(cmd)
        elif c == "phone_hide":
            phone.web.hide()
            phone.hide()
            if phone.gta:
                activate_x11_window(phone.gta)
        elif c == "web":
            phone.web_cmd(str(cmd.get("op", "")), str(cmd.get("url", "")))
        elif c == "quit":
            app.quit()

    reader.line.connect(on_line)
    reader.start()
    emit({"ev": "ready"})
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
