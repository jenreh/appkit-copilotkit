import reflex as rx

config = rx.Config(
    app_name="playground",
    # The chat example uses port 8010, so both can run at the same time.
    backend_port=8020,
    telemetry_enabled=False,
    show_built_with_reflex=False,
    plugins=[rx.plugins.RadixThemesPlugin()],
    # An example app needs no entries for search engines.
    disable_plugins=[rx.plugins.SitemapPlugin],
)
