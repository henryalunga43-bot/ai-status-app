# ai-status-app









## Deployment (AWS — Amazon ECR + ECS Fargate)

This application was containerized and deployed on **Amazon ECS (Fargate)** in `us-east-2` using **Amazon ECR** to host the container image. (AWS App Runner was initially evaluated as the serverless equivalent, and the deployment was pivoted to ECS Fargate after hitting an AWS Organizations SCP restriction on App Runner `iam:PassRole`.)

### Architecture
- **Container Registry:** Amazon ECR (`224391044407.dkr.ecr.us-east-2.amazonaws.com/ai-status-app`)
- **Compute:** Amazon ECS on Fargate (`0.25 vCPU`, `0.5 GB RAM`, port `8000`)
- **Identity & Access:** Dedicated `ecsTaskExecutionRole` with `AmazonECSTaskExecutionRolePolicy` for ECR image pulls
- **Networking:** Default VPC with a security group allowing inbound TCP port `8000` and a public IP assigned to the task

### Build, Push & Deploy Commands
```bash
export AWS_REGION="us-east-2"
export ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# 1. Create ECR repository
aws ecr create-repository --repository-name ai-status-app --region $AWS_REGION

# 2. Build (linux/amd64) and push image to ECR
aws ecr get-login-password --region $AWS_REGION | \
  docker login --username AWS --password-stdin $ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

docker build --platform linux/amd64 -t ai-status-app .
docker tag ai-status-app:latest $ACCOUNT_ID.dkr.ecr.$AWS_[REGION.amazonaws.com/ai-status-app:latest](https://REGION.amazonaws.com/ai-status-app:latest)
docker push $ACCOUNT_ID.dkr.ecr.$AWS_[REGION.amazonaws.com/ai-status-app:latest](https://REGION.amazonaws.com/ai-status-app:latest)

# 3. Create ECS cluster, register Fargate task definition, and run task
aws ecs create-cluster --cluster-name ai-status-cluster --region $AWS_REGION
aws ecs register-task-definition --cli-input-json file://task-def.json --region $AWS_REGION
aws ecs run-task \
  --cluster ai-status-cluster \
  --launch-type FARGATE \
  --task-definition ai-status-app \
  --network-configuration "awsvpcConfiguration={subnets=[$SUBNET_ID],securityGroups=[$SG_ID],assignPublicIp=ENABLED}" \
  --region $AWS_REGION