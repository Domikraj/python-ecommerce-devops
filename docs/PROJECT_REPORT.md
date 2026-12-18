# Python E-Commerce Application Using DevOps Tools

## Abstract
This project implements a simple online shopping application using a Python Flask backend, HTML/CSS/JavaScript frontend and MongoDB database. Git and GitHub are used for version control, Docker packages the application, Jenkins automates CI/CD, and Kubernetes deploys and manages the application containers.

## Objectives
1. Develop an online product catalogue and shopping cart.
2. Create Python REST APIs using Flask.
3. Store product and order information in MongoDB.
4. Manage source code using Git and GitHub.
5. Containerize the frontend and backend using Docker.
6. Automate image build, push and deployment using Jenkins.
7. Deploy and manage containers using Kubernetes.

## Modules
- Frontend: product display, cart and demo checkout.
- Backend: Flask health, products and orders APIs.
- Database: MongoDB product and order collections.
- Containerization: Dockerfiles and Docker Compose.
- CI/CD: Jenkins pipeline.
- Orchestration: Kubernetes Deployments, Services and persistent storage.

## Workflow
Developer commits source code to GitHub. Jenkins checks out the repository, builds frontend and backend Docker images, pushes them to Docker Hub, and updates Kubernetes Deployments. Kubernetes runs the frontend and backend pods while MongoDB stores application data.

## Testing
- Open the store and verify product cards.
- Add products and update cart quantities.
- Submit a demo order with valid customer details.
- Call `/api/health` and confirm MongoDB is connected.
- Verify pods and services using `kubectl get pods,svc -n ecommerce`.
- Inspect Jenkins console output for pipeline stages.

## Conclusion
The project demonstrates a basic DevOps lifecycle for a Python web application, including source control, containerization, CI/CD and orchestration. Additional security, tests, monitoring, backups, authentication and payment integration are required before production use.
