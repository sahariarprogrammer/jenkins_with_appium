pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Verify Tools') {
            steps {
                bat 'python --version'
                bat 'pip --version'
                bat 'git --version'
                bat 'node -v'
                bat 'npm -v'
                bat 'appium -v'
                bat 'adb version'
            }
        }
    }
}