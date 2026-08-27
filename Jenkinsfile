pipeline {
    agent {
        label 'appium-agent-2'
    }

    environment {
        // Forward slashes prevent escaping issues and accidental trailing whitespace
        ANDROID_HOME = 'C:/Users/user/AppData/Local/Android/Sdk'
        ANDROID_SDK_ROOT = 'C:/Users/user/AppData/Local/Android/Sdk'
        PATH = "${env.ANDROID_HOME}/platform-tools;${env.PATH}"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Check Environment') {
            steps {
                bat '''
                    echo ANDROID_HOME=%ANDROID_HOME%
                    echo ANDROID_SDK_ROOT=%ANDROID_SDK_ROOT%
                    python --version
                    python -m pip --version
                    adb version
                    adb devices
                    appium --version
                '''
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

        stage('Start Appium Servers') {
            steps {
                script {
                    def ports = [4723, 4724]

                    def waitForAppium = { serverports ->
                        for (int attempt = 1; attempt <= 30; attempt++) {
                            def failed = false
                            for (port in serverports) {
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
                                return true
                            }
                            echo "Waiting for Appium... attempt ${attempt}/30"
                            sleep(time: 2, unit: 'SECONDS')
                        }
                        return false
                    }

                    // FIXED: Used quotes around SET statements so trailing space is not captured
                    for (port in ports) {
                        bat """
                            start "Appium-${port}" cmd /k "set \\"ANDROID_HOME=%ANDROID_HOME%\\"&& set \\"ANDROID_SDK_ROOT=%ANDROID_SDK_ROOT%\\"&& appium --port ${port}"
                        """
                    }

                    def allReady = waitForAppium(ports)

                    if (!allReady) {
                        echo 'Appium startup failed. Restarting both servers.'

                        bat(
                            script: 'taskkill /F /IM node.exe',
                            returnStatus: true
                        )

                        for (port in ports) {
                            bat """
                                start "Appium-${port}" cmd /k "set \\"ANDROID_HOME=%ANDROID_HOME%\\"&& set \\"ANDROID_SDK_ROOT=%ANDROID_SDK_ROOT%\\"&& appium --port ${port}"
                            """
                        }

                        allReady = waitForAppium(ports)

                        if (!allReady) {
                            error 'Appium servers failed to start after retry.'
                        }
                    }

                    echo 'Both Appium servers are ready.'
                }
            }
        }

        stage('Run Appium Tests') {
            steps {
                bat '''
                    .venv\\Scripts\\python -m pytest -v -n 2 --junitxml=test-results.xml --alluredir=allure-results
                '''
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
                allowEmptyArchive: true,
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