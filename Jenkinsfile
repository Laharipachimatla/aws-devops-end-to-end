pipeline {
    agent none

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        skipStagesAfterUnstable()
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    environment {
        APP_NAME = 'aws-devops-app'
        APP_ENV = 'development'
        REGISTRY_URL = 'localhost:5001'
        DEPLOY_ENV = 'staging'
    }

    stages {

        stage('Continuous Integration') {

            agent {
                label 'linux-python'
            }

            stages {

                stage('Checkout') {
                    steps {
                        deleteDir()
                        checkout scm

                        script {
                            env.GIT_SHORT_SHA = sh(
                                script: 'git rev-parse --short HEAD',
                                returnStdout: true
                            ).trim()

                            env.IMAGE_TAG =
                                "${env.BUILD_NUMBER}-${env.GIT_SHORT_SHA}"

                            env.IMAGE_NAME =
                                "${env.APP_NAME}:${env.IMAGE_TAG}"
                        }

                        sh 'git log -1 --oneline'
                        echo "Image: ${env.IMAGE_NAME}"
                    }
                }

                stage('Environment Verification') {
                    steps {
                        sh '''
                            echo "Node: $NODE_NAME"
                            echo "Workspace: $WORKSPACE"
                            whoami
                            python3 --version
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
                            test -f application/requirements-dev.txt
                            test -f application/test_app.py
                            test -f application/Dockerfile
                            test -f application/.dockerignore
                            test -f compose.yaml

                            echo "Project validation successful"
                        '''
                    }
                }

                stage('Install Dependencies') {
                    steps {
                        dir('application') {
                            sh '''
                                python3 -m venv .venv

                                .venv/bin/python -m pip install \
                                    -r requirements-dev.txt
                            '''
                        }
                    }
                }

                stage('Unit Testing') {
                    steps {
                        dir('application') {
                            sh '''
                                mkdir -p reports

                                .venv/bin/python -m pytest test_app.py \
                                    -v --junitxml=reports/test-results.xml
                            '''
                        }
                    }

                    post {
                        always {
                            junit 'application/reports/test-results.xml'
                        }
                    }
                }

                stage('Quality Gate') {
                    steps {
                        echo 'All required unit tests passed'
                        echo 'Application approved for Docker build'
                    }
                }

                stage('Stash Application Source') {
                    steps {
                        stash name: 'application-source',
                            includes: 'application/app.py,application/requirements.txt,application/Dockerfile,application/.dockerignore,compose.yaml'
                    }
                }
            }
        }

        stage('Docker Build and Validation') {

            agent {
                label 'windows-docker'
            }

            stages {

                stage('Restore Application Source') {
                    steps {
                        deleteDir()
                        unstash 'application-source'

                        bat 'dir application'
                    }
                }

                stage('Verify Docker Engine') {
                    steps {
                        bat 'docker version'
                    }
                }

                stage('Build Docker Image') {
                    steps {
                        bat '''
                            docker build -t %IMAGE_NAME% application
                        '''
                    }
                }

                stage('Verify Docker Image') {
                    steps {
                        bat '''
                            docker image inspect %IMAGE_NAME% --format "{{.Id}}"

                            docker images %APP_NAME%
                        '''
                    }
                }

                stage('Container Smoke Test') {
                    steps {
                        script {
                            env.TEST_CONTAINER =
                                "aws-devops-smoke-${env.BUILD_NUMBER}"
                        }

                        bat '''
                            docker run -d --name %TEST_CONTAINER% -e APP_ENV=testing %IMAGE_NAME%
                        '''

                        timeout(time: 2, unit: 'MINUTES') {
                            waitUntil {
                                script {
                                    def status = bat(
                                        script: '@docker inspect --format "{{.State.Health.Status}}" %TEST_CONTAINER%',
                                        returnStdout: true
                                    ).trim()

                                    echo "Container health: ${status}"

                                    if (status == 'unhealthy') {
                                        error('Container is unhealthy')
                                    }

                                    return status == 'healthy'
                                }
                            }
                        }

                        bat '''
                            docker exec %TEST_CONTAINER% python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:5000/health').read().decode())"
                        '''
                    }

                    post {
                        always {
                            script {
                                if (env.TEST_CONTAINER) {
                                    bat returnStatus: true,
                                        script: 'docker logs %TEST_CONTAINER%'

                                    bat returnStatus: true,
                                        script: 'docker rm -f %TEST_CONTAINER%'
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    post {
        success {
            echo 'CI and Docker build completed successfully'
            echo "Docker Image: ${env.IMAGE_NAME}"
        }

        failure {
            echo 'Pipeline failed. Review console output.'
        }

        always {
            echo "Build Number: ${env.BUILD_NUMBER}"
            echo "Build URL: ${env.BUILD_URL}"
        }
    }
}