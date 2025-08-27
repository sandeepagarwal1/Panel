import panel as pn

pn.extension()


PAGE_DISPLAY_NAMES = {
    "home": "🏠 Home",
    "Smoothing_And_Anomaly_detection": "🧮 Smoothing & Anomaly Detection",
    "Forecasting2": "🔮 Forecasting",
    "Transformation_Projects": "🛠️ Transformation Projects",
    "Daily_Interval_Forecast": "🗓️ Daily Interval Forecast",
}

APP_PORTS = {
    "home": 5066,
    "Smoothing_And_Anomaly_detection": 5007,
    "Forecasting2": 5008,
    "Transformation_Projects": 5009,
    "Daily_Interval_Forecast": 5010,
}

def _proto_host():
    loc = pn.state.location
    proto = "https" if getattr(loc, "protocol", "") == "https" else "http"
    host = getattr(loc, "hostname", "") or "localhost"
    return proto, host

def page_url(slug: str) -> str:
    proto, host = _proto_host()
    return f"{proto}://{host}:{APP_PORTS[slug]}"

def current_slug() -> str:
    port = getattr(pn.state.location, "port", None)
    if port:
        for s, p in APP_PORTS.items():
            if str(p) == str(port):
                return s
    return "home"

from pathlib import Path


def slug_from_file(file_path: str) -> str:
    return Path(file_path).stem


def custom_sidebar_links(current_slug_str: str | None = None, open_in_new_tab: bool = True):
    cur = current_slug_str or current_slug()
    target = "_blank" if open_in_new_tab else "_self"

    sidebar = pn.Column(pn.pane.Markdown("## 🗂 Tabs"))
    for slug, label in PAGE_DISPLAY_NAMES.items():
        url = page_url(slug)
        if slug == cur:
            sidebar.append(pn.pane.Markdown(f"**{label}**"))
        else:
            sidebar.append(pn.pane.HTML(
                f'<a href="{url}" target="{target}" rel="noopener noreferrer">{label}</a>'
            ))

    reset_btn = pn.widgets.Button(name="🗑 Reset visited pages", button_type="danger")
    def reset_visited(event):
        pn.state.location.update_query(visited="") # reactive; only current page
    reset_btn.on_click(reset_visited)
    sidebar.append(reset_btn)
    return sidebar

def go_home(open_in_new_tab: bool = False):
    url = page_url("home")
    if not open_in_new_tab:
        pn.state.location.href = url # cross-port navigate in same tab
        return None
    btn = pn.widgets.Button(name="Open Home (new tab)", button_type="primary")
    btn.js_on_click(clicks=f"window.open('{url}', '_blank')")
    return btn

import os
import panel as pn

SAVE_PATH_FILE = "saved_folder_path.txt"
pn.extension()



# Save location input
def save_location(location=""):
    folder_input = pn.widgets.TextInput(name="Enter folder path to save file:", value=location, width=600)
    status = pn.pane.Markdown("")

    def save_path(event):
        path = folder_input.value
        pn.state.cache["saved_folder_path"] = path
        try:
            with open(SAVE_PATH_FILE, "w") as f:
                f.write(path)
            status.object = f"✅ Path saved: `{path}`"
        except Exception as e:
            status.object = f"❌ Failed to save path: {e}"

    save_button = pn.widgets.Button(name="💾 Save Path", button_type="primary")
    save_button.on_click(save_path)

    return pn.Column(*[folder_input, save_button, status])


# Retrieve saved location
def get_saved_location():
    if "saved_folder_path" in pn.state.cache:
        return pn.state.cache["saved_folder_path"]
    try:
        if os.path.exists(SAVE_PATH_FILE):
            with open(SAVE_PATH_FILE, "r") as f:
                return f.read().strip()
    except Exception as e:
        return f"❌ Failed to read saved path: {e}"
    return ""


# Get file owner (Windows only)
def get_file_owner(path):
    try:
        import win32security
        sd = win32security.GetFileSecurity(
            path, win32security.OWNER_SECURITY_INFORMATION)
        owner_sid = sd.GetSecurityDescriptorOwner()
        name, domain, _ = win32security.LookupAccountSid(None, owner_sid)
        return f"{domain}\\{name}"
    except Exception as e:
        return f"Error retrieving owner: {e}"

