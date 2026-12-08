pipeline {
    agent any
    triggers { githubPush() }
    options { disableConcurrentBuilds() }
    environment {
        RECIPIENT = 'aaminahehe0fficial@gmail.com'   // CHANGE THIS
    }
    stages {
        stage('Code Linting') {
            steps {
                sh 'rm -rf reports .venv && mkdir -p reports'
                checkout scm
                script {
                    docker.image('python:3.12-slim').inside {
                        withEnv(["HOME=${env.WORKSPACE}"]) {
                            sh '''
                                python -m venv .venv
                                .venv/bin/pip install flake8==7.3.0
                                .venv/bin/flake8 --max-line-length=100 --exclude=.venv,.local,.cache \
                                    --tee --output-file=reports/flake8.txt .
                            '''
                        }
                    }
                }
            }
            post {
                always {
                    archiveArtifacts artifacts: 'reports/flake8.txt', allowEmptyArchive: true
                    recordIssues tools: [flake8(pattern: 'reports/flake8.txt')]
                }
            }
        }
        stage('Code Build') {
            steps {
                script {
                    docker.image('python:3.12-slim').inside {
                        withEnv(["HOME=${env.WORKSPACE}"]) {
                            sh '''
                                .venv/bin/pip install -r requirements.txt
                                .venv/bin/python -m compileall -q app.py tests
                                .venv/bin/python -c "import app"
                            '''
                        }
                    }
                }
            }
        }
        stage('Containerized Deployment') {
            steps {
                script { docker.build("todo-web:${env.BUILD_NUMBER}") }
                withCredentials([string(credentialsId: 'db-password', variable: 'DB_PASSWORD')]) {
                    sh '''
                        docker network inspect todo-net >/dev/null 2>&1 || docker network create todo-net
                        docker rm -f todo-app todo-db 2>/dev/null || true
                        docker run -d --name todo-db --network todo-net --restart unless-stopped \
                            -e POSTGRES_DB=todo -e POSTGRES_USER=todo \
                            -e POSTGRES_PASSWORD="$DB_PASSWORD" \
                            -v todo-data:/var/lib/postgresql/data postgres:16-alpine
                        docker run -d --name todo-app --network todo-net --restart unless-stopped \
                            -p 5000:5000 -e DB_HOST=todo-db -e DB_PASSWORD="$DB_PASSWORD" \
                            todo-web:$BUILD_NUMBER
                    '''
                }
                sh 'curl --fail --retry 15 --retry-delay 3 --retry-all-errors http://localhost:5000/health'
            }
        }
        stage('Selenium Testing') {
            steps {
                script {
                    docker.build("todo-tests:${env.BUILD_NUMBER}", './tests')
                    sh 'docker rm -f todo-tests 2>/dev/null || true'
                    int status = sh(returnStatus: true, script:
                        'docker run --name todo-tests --network todo-net todo-tests:$BUILD_NUMBER')
                    sh 'docker cp todo-tests:/tests/reports/report.xml reports/report.xml'
                    sh 'docker rm todo-tests'
                    if (status != 0) {
                        error 'Selenium tests failed'
                    }
                }
            }
            post {
                always { junit testResults: 'reports/report.xml', allowEmptyResults: true }
            }
        }
    }
    post {
        always {
            // If an earlier stage failed, say so in report.xml so the email still has one.
            sh '''
                mkdir -p reports
                [ -f reports/report.xml ] || cat > reports/report.xml <<XML
<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="selenium" tests="1" errors="1" failures="0">
  <testcase name="selenium_tests_not_run">
    <error message="Pipeline failed before Selenium tests produced a report"/>
  </testcase>
</testsuite>
XML
            '''
            archiveArtifacts artifacts: 'reports/report.xml'
            emailext(
                to: env.RECIPIENT,
                recipientProviders: [developers()],
                subject: "${env.JOB_NAME} #${env.BUILD_NUMBER}: ${currentBuild.currentResult}",
                body: """Build number: ${env.BUILD_NUMBER}
Status: ${currentBuild.currentResult}
Build URL: ${env.BUILD_URL}""",
                attachmentsPattern: 'reports/report.xml'
            )
        }
    }
}
