pipeline {
    agent any

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Check Python') {
            steps {
                bat 'python --version'
            }
        }

        stage('Check pip') {
            steps {
                bat 'python -m pip --version'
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

        stage('Check ADB') {
            steps {
                bat 'adb version'
            }
        }

        stage('Check Device') {
            steps {
                bat 'adb devices'
            }
        }

        stage('Start Appium Servers') {
            steps {
                script {

                    def ports = [4723, 4724]

                    // Start both Appium servers
                    for (port in ports) {
                        bat "start \"Appium-${port}\" appium --port ${port}"
                    }

                    def allReady = false

                    // Check both servers
                    for (int attempt = 1; attempt <= 30; attempt++) {

                        def failed = false

                        for (port in ports) {

                            def result = bat(
                                script: "curl -s http://127.0.0.1:${port}/status > nul",
                                returnStatus: true
                            )

                            if (result != 0) {
                                failed = true
                                echo "Appium ${port} is not ready."
                            }
                        }

                        if (!failed) {
                            allReady = true
                            echo 'Both Appium servers are ready.'
                            break
                        }

                        echo "Waiting for Appium... attempt ${attempt}/30"
                        sleep(time: 2, unit: 'SECONDS')
                    }

                    // Retry both servers once
                    if (!allReady) {

                        echo 'Appium startup failed. Restarting both servers.'

                        // Stop all Node.js processes
                        bat(
                            script: 'taskkill /F /IM node.exe',
                            returnStatus: true
                        )

                        // Start both servers again
                        for (port in ports) {
                            bat "start \"Appium-${port}\" appium --port ${port}"
                        }

                        allReady = false

                        // Check both again
                        for (int attempt = 1; attempt <= 30; attempt++) {

                            def failed = false

                            for (port in ports) {

                                def result = bat(
                                    script: "curl -s http://127.0.0.1:${port}/status > nul",
                                    returnStatus: true
                                )

                                if (result != 0) {
                                    failed = true
                                }
                            }

                            if (!failed) {
                                allReady = true
                                echo 'Both Appium servers are ready after retry.'
                                break
                            }

                            echo "Waiting for retry... attempt ${attempt}/30"
                            sleep(time: 2, unit: 'SECONDS')
                        }

                        if (!allReady) {
                            error 'Appium servers failed to start after retry.'
                        }
                    }
                }
            }
        }

        stage('Run Appium Test') {
            steps {
                bat '.venv\\Scripts\\python -m pytest -v --junitxml=test-results.xml --alluredir=allure-results'
            }
        }

        stage('Generate Allure Report') {
            steps {
                allure(
                    includeProperties: false,
                    jdk: 'JDK21',
                    results: [[path: 'allure-results']]
                )
            }
        }
    }

    post {
        always {

            junit 'test-results.xml'

            archiveArtifacts(
                artifacts: 'allure-results/**',
                fingerprint: true
            )

            echo 'Stopping Appium servers...'

            bat(
                script: 'taskkill /F /IM node.exe',
                returnStatus: true
            )
        }
    }
}