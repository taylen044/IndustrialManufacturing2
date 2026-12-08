# Industrial Manufacturing V3
Extract the entire ZIP into one folder. Open a terminal in that folder and run:

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

For Streamlit Community Cloud, upload all files to a GitHub repository and select app.py as the entry point. No API key is required. Data is a saved snapshot, not live. The Backtesting Lab uses its own historical weights; current screener filters do not affect it. Original Colab comparisons are preserved separately. Custom runs use USD-listed stocks, previous trading day signals, adjusted closing prices and estimated transaction costs. Sharpe includes initial transaction cost, so may differ slightly from Colab. Out-of-sample mode is a retrospective split with independently initialized portfolios, not proof of prospective performance. See app limitations.
