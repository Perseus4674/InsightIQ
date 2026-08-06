# InsightIQ

**An AI business analyst for arbitrary CSV data.** Upload a spreadsheet and InsightIQ profiles it, generates the charts that actually fit the data, writes plain-language insights with Google Gemini, answers follow-up questions about the dataset, and exports the whole thing as a PDF report.

Built for the case where you have a data file and no idea what's in it yet.

<!-- SCREENSHOTS: add 2-3 here. Suggested:
     1. The dashboard with sales_data.csv loaded (charts visible)
     2. The chat panel mid-conversation
     3. A page of the exported PDF report
     Store them in a docs/ folder and reference as below. -->

![Dashboard](docs/dashboard.png)
*Auto-generated visualisations and AI insight summary after uploading a CSV.*

![Chat](docs/chat.png)
*Asking natural-language questions against the uploaded dataset.*

---

## Features

- **Automatic data profiling** — detects column types, distributions and missing values on upload, with no configuration.
- **Generated visualisations** — builds Plotly charts appropriate to the columns present rather than a fixed template.
- **LLM-written insights** — Gemini summarises what the data shows in plain language.
- **Conversational querying** — ask follow-up questions about your own dataset and get answers grounded in it.
- **PDF export** — one click produces a shareable report of charts and insights.
- **Dark monochrome UI** — custom Streamlit theming with bundled fonts.

## Tech stack

| Layer | Tools |
|---|---|
| Interface | Streamlit |
| LLM | Google Gemini |
| Visualisation | Plotly |
| Data handling | Pandas |
| Reporting | PDF generation via `utils/pdf_report.py` |

## Project structure

```
app.py                  # Streamlit entry point and page layout
utils/
  insight_engine.py     # data profiling and LLM insight generation
  chat_engine.py        # conversational query handling
  visualizer.py         # chart selection and Plotly rendering
  pdf_report.py         # PDF report assembly
data/
  sales_data.csv        # sample dataset — try this first
fonts/                  # fonts used in the UI and PDF output
```

---

## Run it yourself

**Requirements:** Python 3.9+ and a Google Gemini API key ([free tier available](https://aistudio.google.com/app/apikey)).

```bash
git clone https://github.com/Perseus4674/InsightIQ.git
cd InsightIQ

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

Add your API key to a `.env` file in the project root:

```
GEMINI_API_KEY=your_key_here
```
<!-- CHECK: confirm the exact variable name your code reads — grep for it in utils/ -->

Then start the app:

```bash
streamlit run app.py
```

It opens at `http://localhost:8501`. **Upload `data/sales_data.csv` to see it working immediately** — no need to bring your own data first.

## Notes and limitations

- Built for tabular CSV data; very wide or deeply nested files may not profile usefully.
- Insight quality depends on the Gemini model and how clean the input data is.
- Large files are held in memory — there's no streaming or chunked processing.

## Licence

MIT — see [LICENSE](LICENSE).
