```groovy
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

        stage('System Check') {
            steps {
                sh '''
                    set -e

                    echo "=========================================="
                    echo "AGENT 2 - LINUX ENVIRONMENT"
                    echo "=========================================="

                    echo "[1] User"
                    whoami

                    echo "[2] Host"
                    hostname

                    echo "[3] Git"
                    git --version

                    echo "[4] Python"
                    python3 --version

                    echo "[5] pip"
                    python3 -m pip --version

                    echo "[6] Node"
                    node --version

                    echo "[7] npm"
                    npm --version

                    echo "[8] Appium"
                    appium --version

                    echo "[9] ADB"
                    adb version
                '''
            }
        }

        stage('Check ADB Device') {
            steps {
                sh '''
                    set -e

                    echo "=========================================="
                    echo "ADB DEVICES"
                    echo "=========================================="

                    adb devices
                '''
            }
        }

        stage('Create Virtual Environment') {
            steps {
                sh '''
                    set -e

                    echo "Creating Python virtual environment..."

                    if [ ! -d ".venv" ]; then
                        python3 -m venv .venv
                    else
                        echo ".venv already exists"
                    fi

                    .venv/bin/python --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    set -e

                    echo "Upgrading pip..."
                    .venv/bin/python -m pip install --upgrade pip

                    echo "Installing project dependencies..."
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Verify Appium Driver') {
            steps {
                sh '''
                    set -e

                    echo "=========================================="
                    echo "APPIUM DRIVERS"
                    echo "=========================================="

                    appium driver list --installed

                    echo "Checking UiAutomator2..."

                    if appium driver list --installed | grep -qi uiautomator2
                    then
                        echo "UiAutomator2 driver is installed."
                    else
                        echo "ERROR: UiAutomator2 driver is not installed."
                        exit 1
                    fi
                '''
            }
        }

        stage('Start Appium Servers') {
            steps {
                sh '''
                    set -e

                    echo "=========================================="
                    echo "STARTING APPIUM SERVERS"
                    echo "=========================================="

                    APPIUM_PORTS="4723 4725"

                    mkdir -p ci/logs

                    for PORT in $APPIUM_PORTS
                    do
                        echo "Starting Appium on port $PORT"

                        nohup appium --port "$PORT" \
                            > "ci/logs/appium-$PORT.log" 2>&1 &

                        APPIUM_PID=$!

                        echo "$APPIUM_PID" > "appium-$PORT.pid"

                        echo "Appium PID for port $PORT: $APPIUM_PID"

                        STARTED=false

                        for ATTEMPT in $(seq 1 15)
                        do
                            if (echo > /dev/tcp/127.0.0.1/$PORT) >/dev/null 2>&1
                            then
                                echo "Appium server is ready on port $PORT"
                                STARTED=true
                                break
                            fi

                            sleep 1
                        done

                        if [ "$STARTED" != "true" ]
                        then
                            echo "ERROR: Appium failed to start on port $PORT"

                            echo "========== Appium log =========="
                            cat "ci/logs/appium-$PORT.log" || true

                            if kill -0 "$APPIUM_PID" 2>/dev/null
                            then
                                kill "$APPIUM_PID" || true
                            fi

                            exit 1
                        fi
                    done

                    echo "All Appium servers started successfully."
                '''
            }
        }

        stage('Run Appium Test') {
            steps {
                sh '''
                    set -e

                    echo "=========================================="
                    echo "RUNNING APPIUM TESTS"
                    echo "=========================================="

                    .venv/bin/python -m pytest \
                        -v \
                        --junitxml=test-results.xml \
                        --alluredir=allure-results
                '''
            }
        }
    }

    post {

        always {

            echo '=========================================='
            echo 'APPIUM CLEANUP'
            echo '=========================================='

            sh '''
                echo "Stopping Appium servers..."

                APPIUM_PORTS="4723 4725"

                for PORT in $APPIUM_PORTS
                do
                    if [ -f "appium-$PORT.pid" ]
                    then
                        APPIUM_PID=$(cat "appium-$PORT.pid")

                        echo "Port $PORT -> PID $APPIUM_PID"

                        if kill -0 "$APPIUM_PID" 2>/dev/null
                        then
                            echo "Stopping Appium PID $APPIUM_PID"

                            kill "$APPIUM_PID" || true

                            sleep 2

                            if kill -0 "$APPIUM_PID" 2>/dev/null
                            then
                                echo "Process still running; forcing termination"

                                kill -9 "$APPIUM_PID" || true
                            fi
                        else
                            echo "Appium PID $APPIUM_PID is not running."
                        fi

                        rm -f "appium-$PORT.pid"
                    else
                        echo "No PID file found for port $PORT"
                    fi
                done

                echo "Appium cleanup completed."
            '''

            junit(
                allowEmptyResults: true,
                testResults: 'test-results.xml'
            )

            archiveArtifacts(
                artifacts: 'allure-results/**,ci/logs/appium-*.log',
                allowEmptyArchive: true,
                fingerprint: true
            )

            allure(
                includeProperties: false,
                jdk: 'JDK21',
                results: [[path: 'allure-results']]
            )
        }
    }
}
```
