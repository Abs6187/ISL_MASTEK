"""Native Streamlit header helper and theme tokens for iframe widgets."""
import streamlit as st


def page_header(title: str, subtitle: str | None = None) -> None:
    """Render a clean native page header."""
    st.title(title)
    if subtitle:
        st.caption(subtitle)


header = page_header


def theme_tokens() -> dict[str, str]:
    """Return neutral light or dark tokens matching .streamlit/config.toml."""
    try:
        is_dark = getattr(getattr(st.context, "theme", None), "type", "light") == "dark"
    except Exception:
        is_dark = False

    if is_dark:
        return {
            "bg": "#1A1D21",
            "surface": "#111315",
            "text": "#F1F3F5",
            "muted": "#9CA3AF",
            "border": "#2C313A",
            "accent": "#0F766E",
            "accent_hover": "#115E59",
            "accent_text": "#FFFFFF",
            "success_bg": "#14532D",
            "success_text": "#BBF7D0",
            "error_bg": "#7F1D1D",
            "error_text": "#FECACA",
            "info_bg": "#1E293B",
            "info_text": "#CBD5E1",
        }

    return {
        "bg": "#F6F7F8",
        "surface": "#FFFFFF",
        "text": "#18181B",
        "muted": "#52525B",
        "border": "#E4E4E7",
        "accent": "#0F766E",
        "accent_hover": "#115E59",
        "accent_text": "#FFFFFF",
        "success_bg": "#DCFCE7",
        "success_text": "#166534",
        "error_bg": "#FEE2E2",
        "error_text": "#991B1B",
        "info_bg": "#F1F5F9",
        "info_text": "#334155",
    }
