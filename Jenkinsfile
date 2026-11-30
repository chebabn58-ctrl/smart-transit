// Jenkinsfile - Smart Transit and QR Ticketing System
// Adjust the values marked CHANGE ME to match your team's repo.

pipeline {
    agent any

    triggers {
        githubPush()   // triggered by the GitHub webhook on push/merge
    }

    environment {
        REGISTRY_USER    = 'CHANGE_ME_DOCKERHUB_USER'
        BOOKING_IMAGE    = "${REGISTRY_USER}/transit-booking"
        VALIDATION_IMAGE = "${REGISTRY_USER}/transit-validation"
        K8S_NAMESPACE    = 'transit'          // CHANGE ME (ask Maroua)
    }

    stages {

        stage('1. Checkout') {
            steps {
                checkout scm
            }
        }

        stage('2. Build') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r booking-api/requirements.txt
                    pip install -r validation-service/requirements.txt
                    pip install pytest httpx
                '''
            }
        }

        stage('3. Test') {
            steps {
                // Each service is tested from its own folder (both have a main.py)
                sh '''
                    . venv/bin/activate
                    cd booking-api && python -m pytest -v --junitxml=../booking-results.xml
                    cd ../validation-service && python -m pytest -v --junitxml=../validation-results.xml
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: '*-results.xml'
                }
            }
        }

        stage('4. Build Docker Images') {
            steps {
                sh '''
                    docker build -t transit-booking:build    ./booking-api
                    docker build -t transit-validation:build ./validation-service
                '''
            }
        }

        stage('5. Tag Images') {
            steps {
                script {
                    env.IMAGE_TAG = "${env.BUILD_NUMBER}-" + sh(
                        script: 'git rev-parse --short HEAD',
                        returnStdout: true
                    ).trim()
                }
                sh '''
                    docker tag transit-booking:build    ${BOOKING_IMAGE}:${IMAGE_TAG}
                    docker tag transit-validation:build ${VALIDATION_IMAGE}:${IMAGE_TAG}
                '''
            }
        }

        stage('6. Push Images') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DH_USER',
                    passwordVariable: 'DH_PASS')]) {
                    sh '''
                        echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                        docker push ${BOOKING_IMAGE}:${IMAGE_TAG}
                        docker push ${VALIDATION_IMAGE}:${IMAGE_TAG}
                    '''
                }
            }
        }

        stage('7. Deploy to Kubernetes') {
            steps {
                withCredentials([file(credentialsId: 'kubeconfig', variable: 'KUBECONFIG')]) {
                    sh '''
                        kubectl apply -f k8s/ -n ${K8S_NAMESPACE}

                        # CHANGE ME: deployment/container names must match Maroua's manifests
                        kubectl set image deployment/booking-service \
                            booking-service=${BOOKING_IMAGE}:${IMAGE_TAG} -n ${K8S_NAMESPACE}
                        kubectl set image deployment/validation-service \
                            validation-service=${VALIDATION_IMAGE}:${IMAGE_TAG} -n ${K8S_NAMESPACE}

                        kubectl rollout status deployment/booking-service    -n ${K8S_NAMESPACE} --timeout=120s
                        kubectl rollout status deployment/validation-service -n ${K8S_NAMESPACE} --timeout=120s
                    '''
                }
            }
        }
    }

    post {
        success { echo "Deployed version ${env.IMAGE_TAG}" }
        failure { echo 'Pipeline failed - nothing was deployed after the failing stage.' }
        always  { sh 'docker logout || true' }
    }
}