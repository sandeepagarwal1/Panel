import panel as pn
import subprocess, sys, socket
from pathlib import Path

# ---- Panel Extensions (init only once) ----
pn.extension('katex', raw_css=[ """
.card-content {
    font-size: 18px !important;
    line-height: 1.3 !important;
    margin: 0 !important;
    padding: 4px !important;
}
.card-title {
    font-size: 14px !important;
    font-weight: bold !important;
}
""" ])

# 🔹 Inject custom CSS for smaller card headers


ROOT = Path(__file__).parent.resolve()
APPS = {
    "Smoothing_And_Anomaly_detection": ("pages/Smoothing_And_Anomaly_detection.py", 5007),
    "Forecasting2": ("pages/Forecasting2.py", 5008),
    "Transformation_Projects": ("pages/Transformation_Projects.py", 5009),
    "Daily_Interval_Forecast": ("pages/Daily_Interval_Forecast.py", 5010),
}

def _is_port_open(port, host="127.0.0.1") -> bool:
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex((host, port)) == 0

# ---- Sidebar ----
from utils import custom_sidebar_links
sidebar = custom_sidebar_links(open_in_new_tab=True)

# ---- Home Content ----
title = pn.pane.Markdown("### Welcome to the Forecasting Tool\nUse the sidebar to navigate between pages")

about_html = """
<div class="intro-box">
  <h4>🧰 About This Tool</h4>
  <p>
    This <strong>state-of-the-art forecasting tool</strong> is designed to be <strong>user-friendly</strong>,
    highly <strong>customizable</strong>, and capable of handling a wide range of forecasting needs across business domains.
  </p>
  <h5>🔑 Key Features:</h5>
  <ul>
    <li>Multiple forecasting models</li>
    <li>Forecasting at <strong>interval level</strong> for granular insights</li>
    <li>Modular design with dedicated pages</li>
  </ul>
  <p>
    Whether you’re a data analyst, business planner, or operations manager, this tool empowers you to detect anomalies,
    forecast demand with precision, and make data-driven decisions with confidence.
  </p>
</div>
"""
about_section = pn.pane.HTML(about_html, sizing_mode="stretch_width")

# ---- Model Cards ----
# ---- Model Cards ----
triple_exp = pn.Card(
pn.pane.Markdown(
    """
    **Level Equation:**  
    <span>l<sub>t</sub></span>= αYt + (1 − α)( <span>l<sub>t−1</sub> + b<sub>t−1</sub></span>)

    **Trend Equation:**    
    <span>b<sub>t</sub></span>= &beta;(<span>l<sub>t</sub></span> - <span>l<sub>t−1</sub>) + (1- &beta;)b<sub>t−1</sub></span>

    **Seasonality Equation:**  
    $S_t = γ(Y_t − L_t) + (1 − γ)S_{t-s}$  

    **Forecast Equation:**  
    $\hat{Y}_{t+h} = L_t + hT_t + S_{t-s+h}$  

    **Use Cases:** peak hours, seasonal spikes, staffing forecasts  
    **Benefits:** Captures level + trend + seasonality
    """, styles={"font-size": "16px"}   # font size for content
    ),
    title="Triple Exponential Smoothing", margin =5#collapsed=False, #width=450
)



prophet = pn.Card(pn.pane.Markdown(
    """
    **Equation:**  
    $y(t) = g(t) + s(t) + h(t) + ε_t$  

    - g(t): Trend (piecewise linear/logistic growth)  
    - s(t): Seasonality (Fourier series)  
    - h(t): Holiday effects  
    - εₜ: Error term  

    **Use Cases:** business forecasting, holidays, irregular trends  
    **Benefits:** Handles trend + seasonality + holidays automatically
    """,styles={"font-size": "16px"} ),
    title="Prophet",margin =5 #collapsed=False, #width=450
)

xgboost = pn.Card(pn.pane.Markdown(
    """
    **Objective Function:**  
    $L(ϕ) = \sum l(yᵢ, ŷᵢ) + \sum Ω(fₖ)$  

    - l: loss function  
    - Ω(fₖ): regularization term  

    **Use Cases:** high-dimensional data, feature-rich forecasting  
    **Benefits:** Handles nonlinear patterns, robust, fast
    """,styles={"font-size": "16px"} ),
    title="XGBoost",margin =5 #collapsed=False, #width=450
)

random_forest = pn.Card(pn.pane.Markdown(
    """
    **Equation:**  
    $\hat{y} = \dfrac{1}{N} \sum fᵢ(x)$  

    - Each fᵢ(x) is a decision tree  
    - Final output = average of predictions  

    **Use Cases:** tabular forecasting, categorical + numerical mix  
    **Benefits:** Handles nonlinearity, reduces overfitting
    """,styles={"font-size": "16px"} ),
    title="Random Forest", margin =5 #collapsed=False, #width=450,
)

# ---- Grid Layout ----
models_tab = pn.Column(
    "## 🧠 Power of 9 Models: A complete suite for Forecasting",
    pn.GridBox(
        triple_exp, prophet, xgboost, random_forest,
        ncols=3,                  # 2 cards per row
        sizing_mode="scale_width",
        margin=0,  styles={"gap": "16px","font-size": "20px"}
    )
)

# ---- Template ----
template = pn.template.FastListTemplate(
    title="Forecasting Dashboard",
    sidebar=[sidebar],
    main=[models_tab]
)

# ---- Serve ----
template.servable()