"""Mouse and context-menu hooks that make citations clickable.

Installed once per Writer frame by the protocol handler:

  * double-clicking inside a citation opens Edit Citation
  * right-clicking inside a citation adds "Edit Citation" to the top
    of the context menu

The edit itself is deferred to the main loop through AsyncCallback, so
the modal dialog never runs from inside a mouse or menu callback.
"""

import traceback

import unohelper
from com.sun.star.awt import XCallback, XMouseClickHandler
from com.sun.star.ui import XContextMenuInterceptor
from com.sun.star.ui.ContextMenuInterceptorAction import (
    IGNORED, EXECUTE_MODIFIED)

EDIT_COMMAND = "org.mendeley.lo:EditCitation"
_installed = []          # controllers already hooked (kept alive too)


def _citation_under_cursor(controller):
    from . import document
    try:
        doc = controller.getModel()
        if not doc.supportsService("com.sun.star.text.TextDocument"):
            return None
        return document.find_citation_at(doc, controller.getViewCursor())
    except Exception:
        return None


class _Later(unohelper.Base, XCallback):
    """Run fn on the main loop, outside the event that scheduled it."""

    def __init__(self, fn):
        self.fn = fn

    def notify(self, data):
        try:
            self.fn()
        except Exception:
            traceback.print_exc()


def _defer(ctx, fn):
    cb = ctx.getServiceManager().createInstanceWithContext(
        "com.sun.star.awt.AsyncCallback", ctx)
    cb.addCallback(_Later(fn), None)


class _DoubleClick(unohelper.Base, XMouseClickHandler):
    def __init__(self, ctx, frame, controller):
        self.ctx = ctx
        self.frame = frame
        self.controller = controller

    def mousePressed(self, event):
        return False

    def mouseReleased(self, event):
        try:
            if event.ClickCount != 2 or event.Buttons != 1:    # left only
                return False
            if _citation_under_cursor(self.controller) is None:
                return False
            ctx, frame = self.ctx, self.frame

            def edit():
                from . import actions
                actions.dispatch(ctx, frame, "EditCitation")
            _defer(self.ctx, edit)
        except Exception:
            traceback.print_exc()
        return False

    def disposing(self, event):
        pass


class _ContextMenu(unohelper.Base, XContextMenuInterceptor):
    def __init__(self, controller):
        self.controller = controller

    def notifyContextMenuExecute(self, event):
        try:
            if _citation_under_cursor(self.controller) is None:
                return IGNORED
            container = event.ActionTriggerContainer
            item = container.createInstance("com.sun.star.ui.ActionTrigger")
            item.Text = "Edit Citation (Mendeley)"
            item.CommandURL = EDIT_COMMAND
            sep = container.createInstance(
                "com.sun.star.ui.ActionTriggerSeparator")
            container.insertByIndex(0, item)
            container.insertByIndex(1, sep)
            return EXECUTE_MODIFIED
        except Exception:
            traceback.print_exc()
            return IGNORED


def install(ctx, frame):
    """Hook the frame's controller; a no-op if already done or not ready."""
    try:
        controller = frame.getController()
        model = controller.getModel() if controller else None
        if model is None or \
                not model.supportsService("com.sun.star.text.TextDocument"):
            return
        if any(c == controller for c, _, _ in _installed):
            return
        clicks = _DoubleClick(ctx, frame, controller)
        menu = _ContextMenu(controller)
        controller.addMouseClickHandler(clicks)
        controller.registerContextMenuInterceptor(menu)
        _installed.append((controller, clicks, menu))
    except Exception:
        traceback.print_exc()
