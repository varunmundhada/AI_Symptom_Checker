# AI Symptom Checker Chatbot

Serverless chatbot built on AWS — Amazon Lex + Lambda (Python) + DynamoDB.

## Architecture

```
User (text or voice)
        │
        ▼
  Amazon Lex V2  ──── voice via Amazon Polly (built-in)
        │
        ▼
  AWS Lambda (Python 3.12)
        │
        ▼
  Amazon DynamoDB (SymptomsDB)
```

## Project Structure

```
symptom-checker/
├── lambda/
│   └── symptom_checker.py       # Lambda handler
├── lex/
│   └── bot_definition.json      # Lex bot config reference
├── infrastructure/
│   └── cloudformation.yaml      # IaC — DynamoDB + Lambda + IAM
└── scripts/
    ├── seed_dynamodb.py          # Populates SymptomsDB with sample data
    └── deploy.sh                 # One-shot deploy script
```

## DynamoDB Schema

Table: `SymptomsDB`

| Attribute    | Type           | Role          |
|-------------|----------------|---------------|
| `symptom`   | String         | Partition key |
| `conditions`| List\<String\> | Attribute     |

Example item:
```json
{
  "symptom": "headache",
  "conditions": ["Migraine", "Tension headache", "Hypertension", "Dehydration"]
}
```

## Setup & Deployment

### Prerequisites
- AWS CLI configured (`aws configure`)
- Python 3.x + boto3 (`pip install boto3`)

### 1. Deploy infrastructure
```bash
cd scripts
bash deploy.sh us-east-1
```
This will:
- Create the CloudFormation stack (DynamoDB table + Lambda + IAM role)
- Upload the Lambda zip
- Seed DynamoDB with sample symptoms

### 2. Create the Lex bot (console)
1. Open **Amazon Lex V2** in the AWS Console
2. Create a new bot named `SymptomCheckerBot`
3. Add intent `CheckSymptomIntent` with the utterances from `lex/bot_definition.json`
4. Add slot `Symptom` (type: `AMAZON.FreeFormInput`)
5. Set fulfillment to the deployed Lambda ARN
6. Enable **voice** — Lex uses Amazon Polly automatically; select voice `Joanna`
7. Build and test

### 3. Voice input
Lex V2 natively supports voice via the browser/SDK. No extra configuration needed — Lex handles speech-to-text (Amazon Transcribe under the hood) and text-to-speech (Polly) automatically when you use the Lex streaming API or the Lex web UI widget.

## Free Tier Notes

| Service    | Free Tier                              |
|-----------|----------------------------------------|
| Lex V2    | 10,000 text + 5,000 voice requests/mo  |
| Lambda    | 1M requests + 400,000 GB-s/mo          |
| DynamoDB  | 25 GB storage + 25 WCU/RCU             |

All resources are sized to stay within free tier for typical dev/demo usage.

## Disclaimer

This chatbot is for informational purposes only and does not constitute medical advice. Always consult a qualified healthcare professional.
