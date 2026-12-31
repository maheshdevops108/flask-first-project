# Student Registration System — Automated CI/CD Pipeline

An end-to-end CI/CD pipeline built with **GitHub Actions** that automatically tests a Python Flask + MongoDB application, builds and tags a Docker image with the Git commit SHA, pushes it to **Amazon ECR**, deploys it to an **AWS EC2** instance, verifies deployment health via `/health`, and sends customized email notifications on both success and failure.

---

## Architecture & Pipeline Flow

1. **Trigger**: Automatically runs on every `push` to the `main` branch.
2. **Checkout & Install**: Pulls the latest source code and installs dependencies from `requirements.txt`.
3. **Test (`pytest`)**: Runs the automated test suite. Halts the pipeline immediately if any test fails.
4. **Build (`Docker`)**: Packages the Flask app into a Docker image tagged with the exact `GITHUB_SHA`.
5. **Push (`Amazon ECR`)**: Authenticates with AWS and pushes the SHA-tagged image to ECR (`ap-south-1`).
6. **Deploy (`Amazon EC2`)**: Connects to EC2 via SSH, pulls the new image, stops/removes the existing container, and starts the updated container with `--restart unless-stopped`.
7. **Verify (`/health`)**: Queries the `/health` endpoint (which checks MongoDB connectivity) to confirm the container is healthy before marking the deployment successful.
8. **Notify (`Email`)**: Sends an HTML/text email detailing the outcome, commit SHA, branch, ECR image tag, EC2 target, pipeline run URL, and the exact failed stage if an error occurred.

---

## 1. AWS Prerequisites

Before running the pipeline, the following AWS resources were provisioned manually:

* **Amazon ECR Repository**: Private repository `flask-first-project` created in `ap-south-1`.
* **Amazon EC2 Instance**:
  * **OS**: Ubuntu / Amazon Linux 2023
  * **Software**: Docker installed, enabled, and running (`sudo systemctl enable --now docker`), with the default user added to the `docker` group.
  * **IAM Instance Role**: Attached an IAM role with the **`AmazonEC2ContainerRegistryReadOnly`** managed policy so the EC2 instance can pull images from ECR without storing static AWS keys on the server.
  * **Security Group Rules**:
    * **Port 22 (SSH)**: Allowed for GitHub Actions runner deployment access.
    * **Port 5000 (Custom TCP)**: Allowed so users and the deploy-verification step can reach the Flask application and `/health` endpoint.

---

## 2. GitHub Secrets Configuration

All sensitive credentials and environment variables are stored in **Settings → Secrets and variables → Actions** (never committed to the repository):

| Secret Name | Description |
| :--- | :--- |
| `AWS_ACCESS_KEY_ID` | IAM user access key with permissions to push images to ECR |
| `AWS_SECRET_ACCESS_KEY` | IAM user secret key |
| `AWS_REGION` | AWS region (`ap-south-1`) |
| `ECR_REPOSITORY` | Name of the ECR repository (`flask-first-project`) |
| `EC2_HOST` | Public IP address or DNS of the target EC2 instance |
| `EC2_USER` | SSH username (`ubuntu` or `ec2-user`) |
| `EC2_SSH_KEY` | Private `.pem` key used to SSH into the EC2 instance |
| `MONGO_URI` | MongoDB connection string injected into the container at runtime |
| `SMTP_SERVER` | SMTP host for email notifications (e.g., `https://gmail.com`) |
| `SMTP_PORT` | SMTP port (e.g., `587` or `465`) |
| `SMTP_USERNAME` | Email account username |
| `SMTP_PASSWORD` | Email app password |
| `ALERT_EMAIL_TO` | Recipient email address for build alerts |

---

## 3. EC2 Connection Method (SSH vs. SSM)

This pipeline connects to the EC2 instance using **SSH** (`appleboy/ssh-action`).

* **Why SSH was chosen**: SSH allows direct, transparent execution of Docker login, pull, stop/remove, and run commands inside a single workflow step without requiring AWS Systems Manager (SSM) Agent setup, SSM-specific IAM instance policies (`AmazonSSMManagedInstanceCore`), or asynchronous command-status polling scripts.

---

## 4. Manual Deployment Guide (Fallback)

If GitHub Actions is unavailable, you can manually deploy a specific commit image from ECR by SSHing into the EC2 instance and running:

```bash
# 1. Authenticate Docker to Amazon ECR
aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin 641094029622.dkr.ecr.ap-south-1.amazonaws.com

# 2. Pull the target image by its commit SHA tag
docker pull 641094029622.dkr.ecr.ap-south-1.amazonaws.com/flask-first-project:<COMMIT_SHA>

# 3. Stop and remove the currently running container (if any)
docker stop flask-app || true
docker rm flask-app || true

# 4. Run the new container with auto-restart enabled
docker run -d \
  --name flask-app \
  --restart unless-stopped \
  -p 5000:5000 \
  -e MONGO_URI="<YOUR_MONGO_URI>" \
  641094029622.dkr.ecr.ap-south-1.amazonaws.com/flask-first-project:<COMMIT_SHA>

# 5. Verify the application and MongoDB connection are healthy
curl -f http://localhost:5000/health
```
