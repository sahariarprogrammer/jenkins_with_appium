pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Create Virtual Environment') {
            steps {
                bat 'python -m venv .venv'
            }
        }

        stage('Install Dependencies') {
            steps {
                bat '.venv\\Scripts\\python -m pip install --upgrade pip'
                bat '.venv\\Scripts\\python -m pip install -r requirements.txt'
            }
        }

        stage('Check Device') {
            steps {
                bat 'adb devices'
            }
        }

        stage('Start Appium Server') {
            steps {
                bat 'start /B appium'
                sleep(time: 10, unit: 'SECONDS')
            }
        }

        stage('Run Appium Test') {
            steps {
                bat '.venv\\Scripts\\python -m pytest -v --junitxml=test-results.xml --alluredir=allure-results'
            }
        }

        stage('Check Java') {
            steps {
                bat 'echo %JAVA_HOME%'
                bat 'java -version'
            }
        }

        stage('Generate Allure Report') {
            steps {
                allure([
                    includeProperties: false,
                    jdk: 'JDK21',
                    results: [[path: 'allure-results']]
                ])
            }
        }

    }

    post {
        always {
            junit 'test-results.xml'
            archiveArtifacts artifacts: 'allure-results/**', fingerprint: true
            echo 'Cleaning up Appium server...'
            bat 'taskkill /IM node.exe /F'
        }
    }
}

