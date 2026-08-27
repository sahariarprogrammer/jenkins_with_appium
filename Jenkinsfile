pipeline {
    agent {
        label 'appium-agent-2' // Or any generic label like 'appium-agent'
    }

    // DO NOT hardcode paths in environment {} block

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
                    echo JAVA_HOME=%JAVA_HOME%
                    python --version
                    adb version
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
                            if (!failed) return true
                            sleep(time: 2, unit: 'SECONDS')
                        }
                        return false
                    }

                    for (port in ports) {
                        bat """
                            start "Appium-${port}" cmd /k "appium --port ${port}"
                        """
                    }

                    def allReady = waitForAppium(ports)
                    if (!allReady) {
                        bat(script: 'taskkill /F /IM node.exe', returnStatus: true)
                        error 'Appium servers failed to start.'
                    }
                }
            }
        }

        stage('Run Appium Tests') {
            steps {
                bat '''
                    adb forward --remove-all
                    .venv\\Scripts\\python -m pytest -v -n 2 --junitxml=test-results.xml --alluredir=allure-results
                '''
            }
        }

        stage('Generate Allure Report') {
            steps {
                // Inherits JAVA_HOME dynamically from whichever agent executes this step
                allure(
                    includeProperties: false,
                    results: [[path: 'allure-results']]
                )
            }
        }
    }

    post {
        always {
            junit 'test-results.xml'
            archiveArtifacts(artifacts: 'allure-results/**', allowEmptyArchive: true)
            bat(script: 'taskkill /F /IM node.exe', returnStatus: true)
        }
    }
}