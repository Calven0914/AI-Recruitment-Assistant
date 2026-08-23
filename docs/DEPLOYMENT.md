# Deployment

Local development uses `docker compose up --build`. In AWS, publish the image to ECR and run stateless API replicas on EKS; use RDS PostgreSQL, S3 for uploads, CloudWatch for logs, and IAM roles for service access. Kubernetes manifests should inject `DATABASE_URL` and `OPENAI_API_KEY` through Secrets and expose `/health` for readiness/liveness probes.
