pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        timeout(time: 10, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    environment {
        APP_NAME = 'aws-devops-app'
        APP_ENV = 'development'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm

                sh '''
                    echo "GitHub checkout successful"
                    git log -1 --oneline
                '''
            }
        }

        stage('Environment Verification') {
            steps {
                sh '''
                    echo "Application: $APP_NAME"
                    echo "Environment: $APP_ENV"
                    echo "Build Number: $BUILD_NUMBER"
                    echo "Workspace: $WORKSPACE"

                    whoami
                    git --version
                    java -version
                '''
            }
        }

        stage('Validate Project Files') {
            steps {
                sh '''
                    test -f application/app.py
                    test -f application/requirements.txt
                    test -f application/Dockerfile
                    test -f compose.yaml

                    echo "All required files are available"
                '''
            }
        }

        stage('Build Preparation') {
            steps {
                sh '''
                    cat application/requirements.txt
                    ls -la application/
                    echo "Ready for Docker build"
                '''
            }
        }
    }

    post {
        success {
            echo 'Pipeline completed successfully'
        }

        failure {
            echo 'Pipeline failed. Check console logs.'
        }

        always {
            echo "Build Number: ${env.BUILD_NUMBER}"
        }
    }
}