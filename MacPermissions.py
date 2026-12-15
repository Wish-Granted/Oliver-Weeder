import sys, logging

def ensure_mac_permissions():
    if sys.platform != "darwin":
        return
    import Quartz
    from ApplicationServices import AXIsProcessTrustedWithOptions, kAXTrustedCheckOptionPrompt

    listen = Quartz.CGPreflightListenEventAccess()
    ax = AXIsProcessTrustedWithOptions({kAXTrustedCheckOptionPrompt: False})
    logging.info("Input Monitoring: %s, Accessibility: %s", listen, ax)

    if not listen:
        Quartz.CGRequestListenEventAccess()   # adds app to Input Monitoring list
    if not ax:
        AXIsProcessTrustedWithOptions({kAXTrustedCheckOptionPrompt: True})