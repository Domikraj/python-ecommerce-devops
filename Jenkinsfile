pipeline {
  agent any

  environment {
    DOCKERHUB_USER = 'YOUR_DOCKERHUB_USERNAME'
    BACKEND_IMAGE = "${DOCKERHUB_USER}/python-ecommerce-backend"
    FRONTEND_IMAGE = "${DOCKERHUB_USER}/python-ecommerce-frontend"
    K8S_NAMESPACE = 'ecommerce'
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
        script {
          env.IMAGE_TAG = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
        }
      }
    }

    stage('Build images') {
      steps {
        sh '''
          docker build -t "$BACKEND_IMAGE:$IMAGE_TAG" ./backend
          docker build -t "$FRONTEND_IMAGE:$IMAGE_TAG" ./frontend
        '''
      }
    }

    stage('Push images') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
          sh '''
            echo "$DH_TOKEN" | docker login -u "$DH_USER" --password-stdin
            docker push "$BACKEND_IMAGE:$IMAGE_TAG"
            docker push "$FRONTEND_IMAGE:$IMAGE_TAG"
            docker logout
          '''
        }
      }
    }

    stage('Deploy to Kubernetes') {
      steps {
        withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG_FILE')]) {
          sh '''
            export KUBECONFIG="$KUBECONFIG_FILE"
            kubectl -n "$K8S_NAMESPACE" set image deployment/backend backend="$BACKEND_IMAGE:$IMAGE_TAG"
            kubectl -n "$K8S_NAMESPACE" set image deployment/frontend frontend="$FRONTEND_IMAGE:$IMAGE_TAG"
            kubectl -n "$K8S_NAMESPACE" rollout status deployment/backend --timeout=180s
            kubectl -n "$K8S_NAMESPACE" rollout status deployment/frontend --timeout=180s
          '''
        }
      }
    }
  }

  post {
    success { echo 'Images pushed and Kubernetes rollout completed.' }
    failure { echo 'Pipeline failed. Check the console output and Kubernetes events.' }
  }
}
