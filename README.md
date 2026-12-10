# Bizavaliq

**AI-Powered Business Intelligence Platform**

Bizavaliq is a full-stack business intelligence application designed to help users understand financial performance, explore revenue forecasts, and access AI-powered business insights through an accessible dashboard.

## Features

- User registration and authentication
- CSV and Excel data imports
- Revenue, expense and profit analysis
- Product performance comparisons
- Business health indicators
- Interactive financial reports
- CSV export and printable reports
- Machine learning revenue forecasting
- Google Gemini-powered Business Assistant
- Light and dark themes

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Generative AI | Google Gemini API |
| Version Control | Git, GitHub |

## Machine Learning

The forecasting demonstration uses Linear Regression with chronological training and testing splits.

Model performance is evaluated using Mean Absolute Error (MAE) and Root Mean Squared Error (RMSE).

## AI Business Assistant

Google Gemini provides natural-language explanations of sample business performance. API requests are handled by the backend, and the API key is never exposed to frontend users.

## Privacy and Limitations

- Revenue forecasts currently use synthetic historical data.
- The AI Assistant currently uses predefined questions and sample business information.
- Imported financial records are not sent to Gemini.
- AI-generated responses may contain inaccuracies.
- This application is an educational and portfolio project, not a production financial advisory system.

## Local Development

Prepare the Python virtual environment and PostgreSQL database, then configure the required database credentials and GEMINI_API_KEY as environment variables.

Generate the demonstration dataset:

```bash
python -m backend.ml.prepare_sales_data
```

Start the backend:

```bash
python -m uvicorn backend.ml_api:app --reload
```

Start the frontend:

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1
```

Open http://127.0.0.1:5173

## Testing

```bash
python -m unittest backend.test_release -v
```

Frontend verification:

```bash
cd frontend
npm run lint
npm run build
```

## Author

**Mohamed Rizny**

B.Sc. (Hons.) in Management & Information Technology  
University of Kelaniya, Sri Lanka

GitHub: https://github.com/riznysm

Portfolio: https://riznysm.me