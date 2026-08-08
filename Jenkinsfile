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

        stage('Start Appium Server') {
            steps {
                powershell '''
                    Start-Process appium.cmd -ArgumentList "--port 4723"
                '''

                script {
                    def ready = false

                    for (int i = 1; i <= 30; i++) {

                        def result = bat(
                            script: 'curl http://127.0.0.1:4723/status',
                            returnStatus: true
                        )

                        if (result == 0) {
                            echo 'Appium server is ready'
                            ready = true
                            break
                        }

                        echo "Waiting for Appium... attempt ${i}/30"
                        sleep(time: 2, unit: 'SECONDS')
                    }

                    if (!ready) {
                        error 'Appium server did not become ready.'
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

            echo 'Cleaning up Appium server...'

            powershell '''
                $connection = Get-NetTCPConnection `
                    -LocalPort 4723 `
                    -State Listen `
                    -ErrorAction SilentlyContinue

                if ($connection) {

                    $appiumPid = $connection[0].OwningProcess

                    Write-Host "Stopping Appium process: $appiumPid"

                    Stop-Process -Id $appiumPid -Force
                }
                else {
                    Write-Host "Appium server is not running."
                }
            '''
        }
    }
}