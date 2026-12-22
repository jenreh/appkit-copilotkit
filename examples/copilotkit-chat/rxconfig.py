import reflex as rx

# Reflex reads this file before the app. appkit-user needs its settings when it is
# imported, so they are loaded here.
import chat_app.configuration  # noqa: F401

config = rx.Config(
    app_name="chat_app",
    # With a fixed port Reflex stops if the port is taken. On another port the login
    # would refuse the chats, because it knows only `server_port` from config.yaml.
    frontend_port=3000,
    backend_port=8010,
    telemetry_enabled=False,
    show_built_with_reflex=False,
    plugins=[rx.plugins.RadixThemesPlugin()],
    # All pages need a login, so there is nothing for search engines.
    disable_plugins=[rx.plugins.SitemapPlugin],
)
