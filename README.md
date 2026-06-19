# 🛍️ E-commerce Funnel Drop-off Analyzer

An interactive data analytics dashboard that analyzes where users drop off across a 5-stage e-commerce purchase funnel. Segments drop-off by device, acquisition channel, product category, and time period — with PM-style recommendations built in.

> **Why this project:** Funnel and cohort analysis is the most common case study asked in product analyst and PM interviews. This project demonstrates exactly that skillset — not just building charts, but drawing actionable product insights from the data.

---

## 📊 Funnel stages analyzed

```
Homepage → Product View → Add to Cart → Checkout → Purchase
```

---

## 💡 Key findings

- **Homepage → Product View** is the steepest drop-off point — over 45% of users leave without viewing a single product, indicating a relevance or discovery problem
- **Mobile devices** convert at significantly lower rates than Desktop — a classic UX friction problem (slow load times, small tap targets, complex checkout)
- **Email Campaign** is the highest-converting acquisition channel — users arriving with intent convert better than cold traffic
- **Books** has the highest funnel conversion rate across all categories — low price point reduces purchase hesitation
- **Electronics** drives the highest average order value despite lower conversion — high-intent, high-consideration buyers
- **Cart abandonment rate** sits above 75% — industry average is 70%, suggesting room for improvement via retargeting or checkout simplification

---

## 🛠️ Tech stack

| Layer | Tools |
|---|---|
| Data generation | Python, NumPy, Pandas |
| Analysis | Pandas, NumPy |
| Visualization | Plotly |
| Dashboard | Streamlit |

---

## 🚀 How to run

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/ecommerce-funnel-analyzer.git
cd ecommerce-funnel-analyzer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate the dataset
python data/generate_data.py

# 4. Launch the dashboard
streamlit run dashboard.py
```

Opens at `http://localhost:8501`

---

## 📁 Project structure

```
ecommerce_funnel/
├── dashboard.py           # Streamlit dashboard
├── data/
│   ├── generate_data.py   # Dataset generator
│   └── sessions.csv       # Generated dataset (5,000 sessions)
├── requirements.txt
└── README.md
```

---

## 👩‍💻 Author

**Ananya Sinha** 