# Python E-Commerce Application with DevOps

A learning project: HTML/CSS/JavaScript frontend, Python Flask REST API, MongoDB, Docker, Jenkins, Git/GitHub and Kubernetes.

## Features
- Product catalogue (seeded automatically on first request)
- Shopping cart in the browser
- Demo order submission
- MongoDB persistence for products and orders
- Health endpoint
- Docker Compose local deployment
- Kubernetes manifests
- Jenkins CI/CD pipeline

> Educational demo only. It does not include login, real payment processing, stock reservation, tax/shipping, production secrets management, or full security controls. Do not use it for real customer/payment data.

## Requirements
- Git
- Docker Engine and Docker Compose plugin
- For Kubernetes: a running cluster and `kubectl` configured
- For Jenkins: a Jenkins agent with Docker CLI/daemon and `kubectl` access

## A. Run locally with Docker Compose

From this directory:

```bash
docker compose up --build -d
docker compose ps
```

Open:
- Store: http://localhost:8080
- API health: http://localhost:5000/api/health

Stop:
```bash
docker compose down
```

Delete the local database volume as well (permanent data deletion):
```bash
docker compose down -v
```

## B. Git and GitHub

Create an empty GitHub repository, then run:

```bash
git init
git add .
git commit -m "Initial Python e-commerce application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/python-ecommerce-devops.git
git push -u origin main
```

## C. Build and push Docker images

Replace `YOUR_DOCKERHUB_USERNAME`:

```bash
docker build -t YOUR_DOCKERHUB_USERNAME/python-ecommerce-backend:latest ./backend
docker build -t YOUR_DOCKERHUB_USERNAME/python-ecommerce-frontend:latest ./frontend
docker login
docker push YOUR_DOCKERHUB_USERNAME/python-ecommerce-backend:latest
docker push YOUR_DOCKERHUB_USERNAME/python-ecommerce-frontend:latest
```

## D. Kubernetes deployment

1. Edit `k8s/backend.yaml` and `k8s/frontend.yaml`, replacing `YOUR_DOCKERHUB_USERNAME`.
2. Make sure `kubectl` points to your cluster.
3. Create namespace and database credentials:

```bash
kubectl apply -f k8s/namespace.yaml
kubectl -n ecommerce create secret generic mongo-secret \
  --from-literal=MONGO_ROOT_USERNAME=admin \
  --from-literal=MONGO_ROOT_PASSWORD='ReplaceWithAStrongPassword'
```

4. Deploy the database, API and frontend:

```bash
kubectl apply -f k8s/mongodb.yaml
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/frontend.yaml
```

5. Verify:

```bash
kubectl -n ecommerce get pods,svc,pvc
kubectl -n ecommerce rollout status deployment/mongodb
kubectl -n ecommerce rollout status deployment/backend
kubectl -n ecommerce rollout status deployment/frontend
```

6. Access from your workstation using port-forward:

```bash
kubectl -n ecommerce port-forward svc/frontend 8080:80
```

Then open http://localhost:8080. Keep the port-forward terminal running.

For internet-facing deployment, configure a cloud LoadBalancer or Ingress, DNS and TLS. The sample frontend Service is ClusterIP for safe lab access.

## E. Jenkins CI/CD

The repository includes `Jenkinsfile`. Configure a Jenkins Pipeline job using "Pipeline script from SCM", pointing to this Git repository and branch `main`.

Create Jenkins credentials:
- `dockerhub-creds`: Username with password; use a Docker Hub access token as the password.
- `kubeconfig`: Secret file containing a kubeconfig for the target Kubernetes cluster.

Edit `DOCKERHUB_USER` at the top of `Jenkinsfile`. The Jenkins agent needs Docker daemon access, `kubectl`, network access to Docker Hub and Kubernetes API, and permission to deploy in the `ecommerce` namespace.

First create the namespace, MongoDB Secret, MongoDB PVC and initial deployments with the manual Kubernetes steps. The pipeline then builds and pushes commit-tagged images and updates the frontend/backend Deployments.

A GitHub webhook can trigger the Jenkins job on push; otherwise run the pipeline manually.

## API endpoints

- `GET /api/health` — API and MongoDB status
- `GET /api/products` — list products; seeds sample catalogue if empty
- `POST /api/orders` — create a demo order

Example:
```json
{
  "customer": {"name": "Demo Customer", "email": "demo@example.com"},
  "items": [{"product_id": "PRODUCT_ID_FROM_API", "quantity": 2}]
}
```

## Useful commands

```bash
# Docker
docker ps
docker images
docker compose logs -f
docker compose down

# Kubernetes
kubectl get nodes
kubectl -n ecommerce get all
kubectl -n ecommerce describe pod POD_NAME
kubectl -n ecommerce logs deployment/backend
kubectl -n ecommerce rollout undo deployment/backend
kubectl -n ecommerce scale deployment/frontend --replicas=3
```

## Troubleshooting
- Product list unavailable: inspect backend logs and MongoDB readiness.
- `ImagePullBackOff`: check image name, tag, Docker Hub visibility and registry credentials.
- Pods pending: inspect `kubectl describe pod` and PVC/storage class status.
- Jenkins cannot run Docker: configure a trusted agent with Docker access; avoid exposing an unauthenticated Docker socket to untrusted jobs.
- MongoDB authentication failure: verify the Kubernetes Secret matches the MongoDB initialization credentials. Existing MongoDB data directories are not reinitialized when changing credentials.
