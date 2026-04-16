# deploy.ps1 — PowerShell deployment script for Windows
# Usage: .\deploy.ps1 -Region ap-south-1

param(
    [string]$Region = "us-east-1"
)

$ErrorActionPreference = "Stop"
$StackName = "symptom-checker-stack"

Write-Host "==> Packaging Lambda..." -ForegroundColor Green
Set-Location ..\lambda
Compress-Archive -Path symptom_checker.py -DestinationPath ..\scripts\symptom_checker.zip -Force
Set-Location ..\scripts

Write-Host "==> Deploying CloudFormation stack..." -ForegroundColor Green
aws cloudformation deploy `
  --template-file ..\infrastructure\cloudformation.yaml `
  --stack-name $StackName `
  --capabilities CAPABILITY_NAMED_IAM `
  --region $Region

Write-Host "==> Fetching Lambda ARN..." -ForegroundColor Green
$LambdaArn = aws cloudformation describe-stacks `
  --stack-name $StackName `
  --region $Region `
  --query "Stacks[0].Outputs[?OutputKey=='LambdaArn'].OutputValue" `
  --output text

Write-Host "==> Uploading Lambda code..." -ForegroundColor Green
aws lambda update-function-code `
  --function-name SymptomCheckerFunction `
  --zip-file fileb://symptom_checker.zip `
  --region $Region

Write-Host "==> Seeding DynamoDB..." -ForegroundColor Green
python seed_dynamodb.py

Write-Host ""
Write-Host "Done! Lambda ARN: $LambdaArn" -ForegroundColor Cyan
Write-Host "Update lex/bot_definition.json with this ARN, then import the bot in the Lex console." -ForegroundColor Yellow
