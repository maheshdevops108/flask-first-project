# Student Registration System - Automated CI/CD Pipeline

End-to-end CI/CD pipeline built with **GitHub Actions**, **Docker**, **Amazon ECR**, **Amazon EC2**, and **MongoDB Atlas**. Every push to main automatically runs pytest, builds and tags a Docker image with the Git commit SHA, pushes it to ECR, deploys it to EC2, verifies MongoDB connectivity via /health, and sends a customized email report.

## 1. Pipeline Stages
1. Checkout: Pulls the latest source code on push to main.
2. Install: Installs Python dependencies from requirements.txt.
3. Test: Executes pytest -v (gates the pipeline - stops immediately if any test fails).
4. Build: Builds the Docker image tagged with the Git commit SHA.
5. Push to ECR: Authenticates with AWS and pushes the SHA-tagged image to Amazon ECR.
6. Deploy to EC2: Connects via SSH, pulls the new image, stops/removes the previous flask-student-app container, and starts the new container with --restart unless-stopped.
7. Verify: Polls http://localhost:5000/health (which pings MongoDB) as the deployment verification gate.
8. Notify: Sends a customized [SUCCESS] or [FAILURE] email with build metadata and the exact failed stage if an error occurred.

## 2. Prerequisites (AWS, IAM & MongoDB Setup)
- MongoDB Atlas: Free M0 cluster (ap-south-1), database user created, and 0.0.0.0/0 enabled under Network Access.
- Amazon ECR: Private repository flask-first-project in ap-south-1.
- IAM Role (EC2-ECR-Pull-Role): Attached to EC2 with AmazonEC2ContainerRegistryReadOnly so EC2 pulls images without hardcoded AWS keys.
- IAM User (github-actions-ecr-user): Programmatic access keys with AmazonEC2ContainerRegistryPowerUser stored in GitHub Secrets.
- Amazon EC2: Ubuntu 24.04 LTS instance (ap-south-1) with Docker and AWS CLI v2 installed.
- Security Group Rationale: Port 5000 is open (0.0.0.0/0) so users and evaluators can access the Flask API; port 22 is open so GitHub Actions runners can connect via SSH during deployment.

## 3. Required GitHub Secrets
Configured under Settings > Secrets and variables > Actions:
MONGO_URI, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION, ECR_REPOSITORY, EC2_HOST, EC2_USER, EC2_SSH_KEY, SMTP_USERNAME, SMTP_PASSWORD, NOTIFY_EMAIL.

## 4. EC2 Deployment Method & Rationale
The pipeline connects to EC2 over SSH (appleboy/ssh-action) using EC2_SSH_KEY. SSH provides direct execution of docker pull, container replacement, and curl health polling, while script_stop: true ensures any failure immediately stops the workflow and triggers the failure email alert.

## 5. Manual Deployment Reproduction
1. Run tests: pip install -r requirements.txt && pytest -v
2. Build & push image:
   aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.ap-south-1.amazonaws.com
   docker build -t <ACCOUNT_ID>about:sanitized:<TAG> .
   docker push <ACCOUNT_ID>about:sanitized:<TAG>
3. SSH into EC2 and run the container:
   docker pull <ACCOUNT_ID>about:sanitized:<TAG>
   docker stop flask-student-app || true && docker rm flask-student-app || true
   docker run -d --name flask-student-app --restart unless-stopped -p 5000:5000 -e MONGO_URI="<MONGO_URI>" <ACCOUNT_ID>about:sanitized:<TAG>
   curl http://localhost:5000/health
