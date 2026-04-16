#!/usr/bin/env bash
# deploy.sh — packages and deploys the Lambda function
# Usage: bash deploy.sh <aws-region> <s3-bucket>

set -e

REGION=${1:-us-east-1}
STACK_NAME="symptom-checker-stack"
LAMBDA_DIR="../lambda"
PACKAGE_FILE="symptom_checker.zip"

echo "==> Packaging Lambda..."
cd "$LAMBDA_DIR"
zip -r "../scripts/$PACKAGE_FILE" symptom_checker.py
cd -

echo "==> Deploying CloudFormation stack..."
aws cloudformation deploy \
  --template-file ../infrastructure/cloudformation.yaml \
  --stack-name "$STACK_NAME" \
  --capabilities CAPABILITY_NAMED_IAM \
  --region "$REGION"

echo "==> Fetching Lambda ARN..."
LAMBDA_ARN=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --query "Stacks[0].Outputs[?OutputKey=='LambdaArn'].OutputValue" \
  --output text)

echo "==> Uploading Lambda code..."
aws lambda update-function-code \
  --function-name SymptomCheckerFunction \
  --zip-file "fileb://$PACKAGE_FILE" \
  --region "$REGION"

echo "==> Seeding DynamoDB..."
python seed_dynamodb.py

echo ""
echo "Done! Lambda ARN: $LAMBDA_ARN"
echo "Update lex/bot_definition.json with this ARN, then import the bot in the Lex console."
