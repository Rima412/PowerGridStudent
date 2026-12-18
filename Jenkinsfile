pipeline {
    agent any

    // Vérifie le dépôt GitHub toutes les 5 minutes environ :
    // le pipeline ne se lance que s'il y a de nouveaux commits
    triggers {
        pollSCM('H/5 * * * *')
    }

    stages {
        stage('Build') {
            steps{
                sh 'python3 -m venv venv'
                sh './venv/bin/python -m pip install -r requirements.txt'
            }
        }
        stage('Test') {
            steps {
                sh 'rm -rf test-reports/'
                sh './venv/bin/python -m xmlrunner -o test-reports/'
            }
            post {
                always {
                    junit '**/test-reports/*.xml'
                }
            }
        }
        stage('Qualité du code (PyLint)') {
            steps {
                // "|| true" : les remarques de PyLint ne font pas échouer le build,
                // le rapport est archivé pour être consulté dans Jenkins
                sh './venv/bin/python -m pylint *.py test/*.py --output=pylint-report.txt || true'
                sh 'cat pylint-report.txt'
            }
            post {
                always {
                    archiveArtifacts artifacts: 'pylint-report.txt', allowEmptyArchive: true
                }
            }
        }
        stage('Démonstration') {
            steps {
                // Exécute la démo et archive les rendus graphiques HTML
                sh './venv/bin/python PowerGrid.py terrains/t1.txt'
                sh './venv/bin/python PowerGrid.py terrains/t2.txt'
            }
            post {
                success {
                    archiveArtifacts artifacts: 'resultat_*.html', allowEmptyArchive: true
                }
            }
        }
    }
}
