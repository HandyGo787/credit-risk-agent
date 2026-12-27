# Credit Risk Agent

An AI assistant that helps a credit analyst. It decides whether to search the credit policy, predict default risk, or simply answer.

## How it works
1. `ingest.py` downloads and cleans the data.
2. `train.py` trains three models, logs them in MLflow and registers the best one.
3. `agent.py` lets the AI choose which tool to use.
4. `app.py` shows the web page.

## How to run
1. Copy `.env.example` to `.env` and fill in your settings.
2. Run `docker compose up --build`
3. Open http://localhost:8501

## Data
UCI Default of Credit Card Clients (I-Cheng Yeh), CC BY 4.0.
https://doi.org/10.24432/C55S3H

## Results
| Model | Validation PR-AUC | Validation ROC-AUC |
| --- | --- | --- |
| Random forest (champion) | 0.544 | 0.767 |
| Gradient boosting | 0.544 | 0.769 |
| Logistic regression | 0.518 | 0.717 |

Random forest on the test set: PR-AUC 0.535, ROC-AUC 0.773. Random guessing would give a PR-AUC of about 0.22.

The app uses Groq (`openai/gpt-oss-20b`). The AI's written explanations can contain mistakes, so a person should check them.

## Security
See `docs/security.md`.

## Limitations
The data is from Taiwan in 2005, so this is a learning project, not for real lending decisions.
