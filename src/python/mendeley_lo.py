"""UNO component: protocol handler for org.mendeley.lo:* menu commands."""

import unohelper

from com.sun.star.frame import XDispatch, XDispatchProvider
from com.sun.star.lang import XInitialization, XServiceInfo

IMPLEMENTATION_NAME = "org.mendeley.libreoffice.ProtocolHandler"
PROTOCOL = "org.mendeley.lo:"


class MendeleyProtocolHandler(unohelper.Base, XServiceInfo,
                              XDispatchProvider, XDispatch,
                              XInitialization):
    def __init__(self, ctx, *args):
        self.ctx = ctx
        self.frame = None
        self.hooked = False

    # XInitialization — the frame this handler serves is passed here.
    def initialize(self, args):
        if args:
            self.frame = args[0]
            self._hook()

    def _hook(self):
        """Make citations clickable (double-click / context menu).

        The menu bar queries our dispatches as soon as a Writer window
        opens, which is early enough to hook its controller; if the
        controller is not there yet, the next query or dispatch retries.
        """
        if self.hooked or self.frame is None:
            return
        try:
            from mlo import hooks
            if self.frame.getController() is not None:
                hooks.install(self.ctx, self.frame)
                self.hooked = True
        except Exception:
            pass

    # XDispatchProvider
    def queryDispatch(self, url, target_frame_name, search_flags):
        if url.Protocol == PROTOCOL:
            self._hook()
            return self
        return None

    def queryDispatches(self, requests):
        return [self.queryDispatch(r.FeatureURL, r.FrameName, r.SearchFlags)
                for r in requests]

    # XDispatch
    def dispatch(self, url, arguments):
        if url.Protocol != PROTOCOL:
            return
        self._hook()
        from mlo import actions
        actions.dispatch(self.ctx, self.frame, url.Path)

    def addStatusListener(self, listener, url):
        pass

    def removeStatusListener(self, listener, url):
        pass

    # XServiceInfo
    def getImplementationName(self):
        return IMPLEMENTATION_NAME

    def supportsService(self, name):
        return name == "com.sun.star.frame.ProtocolHandler"

    def getSupportedServiceNames(self):
        return ("com.sun.star.frame.ProtocolHandler",)


g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationHelper.addImplementation(
    MendeleyProtocolHandler,
    IMPLEMENTATION_NAME,
    ("com.sun.star.frame.ProtocolHandler",),
)
