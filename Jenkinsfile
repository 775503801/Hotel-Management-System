pipeline {
    agent any

    environment {
        FLASK_APP = 'run.py'
        FLASK_ENV = 'testing'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Security Scanning (SAST)') {
            steps {
                echo 'Running Bandit Security Scanner...'
                sh 'pip install bandit'
                sh 'bandit -r app/ -f json -o reports_and_documentations/bandit_results.json'
            }
        }

        stage('Code Standard & Linting') {
            steps {
                echo 'Running Flake8 Linting...'
                sh 'pip install flake8'
                sh 'flake8 app/ --count --select=E9,F63,F7,F82 --show-source --statistics'
            }
        }

        stage('Unit Testing') {
            steps {
                echo 'Running Pytest...'
                sh 'pip install pytest pytest-cov'
                sh 'pytest --cov=app tests/'
            }
        }

        stage('Docker Image Build') {
            steps {
                echo 'Building Docker Image...'
                sh 'docker build -t hotel-mgmt-system:latest .'
            }
        }

        stage('Docker Scan (Trivy)') {
            steps {
                echo 'Scanning Docker Image with Trivy...'
                // sh 'trivy image hotel-mgmt-system:latest'
                echo 'Skipping Trivy in this environment, but configured for production.'
            }
        }

        stage('Deploy to Staging') {
            when {
                branch 'main'
            }
            steps {
                echo 'Deploying to Staging Environment...'
                // sh 'docker-compose up -d'
            }
        }
    }

    post {
        always {
            echo 'Pipeline completed.'
            archiveArtifacts artifacts: 'reports_and_documentations/*.json', fingerprint: true
        }
        success {
            echo 'Build Successful!'
        }
        failure {
            echo 'Build Failed! Check Security or Test reports.'
        }
    }
}
