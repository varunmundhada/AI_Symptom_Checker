import json
import boto3
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('SymptomsDB')


def get_conditions(symptom: str) -> list[str]:
    """Query DynamoDB for conditions matching the given symptom."""
    response = table.get_item(Key={'symptom': symptom.lower().strip()})
    item = response.get('Item')
    if item:
        return item.get('conditions', [])
    return []


def build_lex_response(message: str, fulfillment_state: str = 'Fulfilled') -> dict:
    """Build a valid Lex V2 response."""
    return {
        'sessionState': {
            'dialogAction': {'type': 'Close'},
            'intent': {
                'name': 'CheckSymptomIntent',
                'state': fulfillment_state
            }
        },
        'messages': [
            {
                'contentType': 'PlainText',
                'content': message
            }
        ]
    }


def lambda_handler(event, context):
    print("Event received:", json.dumps(event))

    # Extract symptom slot from Lex V2 event
    try:
        slots = event['sessionState']['intent']['slots']
        symptom_slot = slots.get('Symptom')
        symptom = (
            symptom_slot['value']['interpretedValue']
            if symptom_slot and symptom_slot.get('value')
            else None
        )
    except (KeyError, TypeError):
        symptom = None

    if not symptom:
        return build_lex_response(
            "I didn't catch that symptom. Could you please describe what you're feeling?",
            fulfillment_state='Failed'
        )

    conditions = get_conditions(symptom)

    if conditions:
        conditions_list = ', '.join(conditions)
        message = (
            f"Based on the symptom '{symptom}', possible conditions include: "
            f"{conditions_list}. "
            f"Please consult a healthcare professional for an accurate diagnosis."
        )
    else:
        message = (
            f"I don't have information about '{symptom}' in my database. "
            f"Please consult a doctor for a proper evaluation."
        )

    return build_lex_response(message)
