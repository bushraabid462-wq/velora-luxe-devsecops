pipeline {
    agent any

    environment {
        IMAGE_NAME   = 'velora-luxe'
        STAGING_PORT = '8081'
        PROD_PORT    = '80'
        STAGING_DATA = '/opt/velora-data/staging'
        PROD_DATA    = '/opt/velora-data/prod'
    }

    stages {
        stage('1. Checkout & Metadata') {
            steps {
                checkout scm
                sh 'echo "Building Commit: $(git rev-parse --short HEAD)"'
            }
        }

        stage('2. Secret Scan') {
            steps {
                sh '''
                if grep -rnE "(AKIA[0-9A-Z]{16}|-----BEGIN ([A-Z]+ )?PRIVATE KEY-----)" --exclude-dir=.git --exclude=Jenkinsfile . ; then
                    echo "CRITICAL: Hardcoded secret detected!"
                    exit 1
                fi
                '''
            }
        }

        stage('3. Bandit Security Audit') {
            steps { sh 'bandit -r app.py -ll || true' }
        }

        stage('4. Build Docker Image') {
            steps { sh "docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} -t ${IMAGE_NAME}:latest ." }
        }

        stage('5. Trivy Image Scan') {
            steps { sh "trivy image --severity HIGH,CRITICAL --exit-code 0 ${IMAGE_NAME}:${BUILD_NUMBER}" }
        }

        stage('6. Unit & Syntax Test') {
            steps {
                sh 'docker run --rm -e DB_PATH=/tmp/test.db ${IMAGE_NAME}:${BUILD_NUMBER} python -c "import app; assert len(app.WATCHES) == 8"'
            }
        }

        stage('7. Deploy Staging (8081)') {
            steps {
                sh 'TAG=${BUILD_NUMBER} APP_PORT=${STAGING_PORT} APP_ENV=STAGING DATA_DIR=${STAGING_DATA} docker compose -p velora-staging up -d'
            }
        }

        stage('8. Approve Production') {
            steps {
                input message: "Approve deployment to Production (port ${PROD_PORT})?", ok: "Deploy to Production"
            }
        }

        stage('9. Deploy Production & Verify') {
            steps {
                sh 'TAG=${BUILD_NUMBER} APP_PORT=${PROD_PORT} APP_ENV=PRODUCTION DATA_DIR=${PROD_DATA} docker compose -p velora-prod up -d'
                sh 'for i in $(seq 1 10); do curl -fsS http://localhost:${PROD_PORT}/health && exit 0; sleep 3; done; exit 1'
            }
        }
    }

    post {
        always {
            sh 'docker image prune -f --filter until=24h || true'
        }
    }
}
