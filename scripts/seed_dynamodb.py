"""
Seed script — populates SymptomsDB with sample symptom-condition mappings.
Run: python seed_dynamodb.py
Requires: AWS credentials configured (aws configure or env vars)
"""

import boto3
import os

# Use AWS_DEFAULT_REGION env var or default to us-east-1
region = os.environ.get('AWS_DEFAULT_REGION', 'us-east-1')
dynamodb = boto3.resource('dynamodb', region_name=region)
table = dynamodb.Table('SymptomsDB')

SYMPTOMS = [
    {"symptom": "headache",       "conditions": ["Migraine", "Tension headache", "Hypertension", "Dehydration"]},
    {"symptom": "fever",          "conditions": ["Influenza", "COVID-19", "Malaria", "Bacterial infection"]},
    {"symptom": "cough",          "conditions": ["Common cold", "Bronchitis", "Asthma", "COVID-19", "Pneumonia"]},
    {"symptom": "chest pain",     "conditions": ["Angina", "Heart attack", "GERD", "Costochondritis", "Anxiety"]},
    {"symptom": "fatigue",        "conditions": ["Anemia", "Hypothyroidism", "Diabetes", "Depression", "Sleep apnea"]},
    {"symptom": "nausea",         "conditions": ["Gastroenteritis", "Food poisoning", "Pregnancy", "Migraine"]},
    {"symptom": "shortness of breath", "conditions": ["Asthma", "COPD", "Heart failure", "Anemia", "Anxiety"]},
    {"symptom": "sore throat",    "conditions": ["Strep throat", "Tonsillitis", "Common cold", "Mononucleosis"]},
    {"symptom": "back pain",      "conditions": ["Muscle strain", "Herniated disc", "Kidney stones", "Sciatica"]},
    {"symptom": "dizziness",      "conditions": ["Vertigo", "Low blood pressure", "Anemia", "Inner ear infection"]},
    {"symptom": "rash",           "conditions": ["Eczema", "Psoriasis", "Allergic reaction", "Chickenpox", "Lupus"]},
    {"symptom": "abdominal pain", "conditions": ["Appendicitis", "IBS", "Gastritis", "Kidney stones", "Hernia"]},
]


def seed():
    with table.batch_writer() as batch:
        for item in SYMPTOMS:
            batch.put_item(Item=item)
    print(f"Seeded {len(SYMPTOMS)} symptoms into SymptomsDB.")


if __name__ == '__main__':
    seed()
