pipeline {
     agent {
        label 'agent2'
     }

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
                powershell '''
                    $ports = @(4723, 4725)

                    foreach ($port in $ports) {

                        $started = $false

                        for ($attempt = 1; $attempt -le 3; $attempt++) {

                            Write-Host "Starting Appium on port $port - Attempt $attempt"

                            Start-Process appium.cmd -ArgumentList "--port $port"

                            # Give Appium up to 15 seconds to start
                            for ($wait = 1; $wait -le 15; $wait++) {

                                Start-Sleep -Seconds 1

                                $connection = Get-NetTCPConnection `
                                    -LocalPort $port `
                                    -State Listen `
                                    -ErrorAction SilentlyContinue

                                if ($connection) {
                                    Write-Host "Appium server is ready on port $port"
                                    $started = $true
                                    break
                                }
                            }

                            if ($started) {
                                break
                            }

                            Write-Host "Appium failed to start on port $port"

                            # Stop only the process using this Appium port
                            $connection = Get-NetTCPConnection `
                                -LocalPort $port `
                                -State Listen `
                                -ErrorAction SilentlyContinue

                            if ($connection) {
                                $appiumPid = $connection[0].OwningProcess

                                Write-Host "Stopping failed Appium process: $appiumPid"

                                Stop-Process -Id $appiumPid -Force
                            }

                            Start-Sleep -Seconds 2
                        }

                        if (-not $started) {
                            throw "Appium failed after 3 attempts on port $port."
                        }
                    }
                '''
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

            echo 'Cleaning up Appium servers...'

            powershell '''
                $ports = @(4723, 4725)

                foreach ($port in $ports) {

                    $connection = Get-NetTCPConnection `
                        -LocalPort $port `
                        -State Listen `
                        -ErrorAction SilentlyContinue

                    if ($connection) {

                        $appiumPid = $connection[0].OwningProcess

                        Write-Host "Stopping Appium process on port ${port}: $appiumPid"

                        Stop-Process -Id $appiumPid -Force
                    }
                    else {
                        Write-Host "Appium server on port ${port} is not running."
                    }
                }

                Write-Host "Appium cleanup completed."
            '''
        }
    }
}
