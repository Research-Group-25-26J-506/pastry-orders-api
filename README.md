# pastry-orders-api

Demo service deployed via the **AWS Self-Service Platform** (PaaStry-mini).

Onboarding is declared in [`.platform/service.yaml`](.platform/service.yaml): the platform
builds this Dockerfile, pushes to ECR, and runs it as an ECS Fargate service attached to the
shared ALB on `/orders/*`, with logs in CloudWatch and forwarded to S3.

Endpoints: `GET /health` · `GET /orders` · `POST /orders` (JSON body).
