pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        timeout(time: 30, unit: 'MINUTES')
    }

    environment {
        CI_PYTHON = '.venv-ci\\Scripts\\python.exe'
    }

    stages {
        stage('Setup') {
            steps {
                bat '''
                    if exist .venv-ci rmdir /s /q .venv-ci
                    if exist reports rmdir /s /q reports
                    py -3.12 -m venv .venv-ci || exit /b 1
                    %CI_PYTHON% -m pip install --quiet -r requirements-dev.txt || exit /b 1
                    %CI_PYTHON% -m pip install --quiet --no-deps -e . || exit /b 1
                '''
            }
        }

        stage('Automated Tests') {
            steps {
                bat '%CI_PYTHON% -m pytest --junitxml=reports/tests.xml'
            }
        }

    }
    post {
        always {
            junit allowEmptyResults: true, testResults: 'reports/tests.xml'
        }
    }
}