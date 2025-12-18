#!/usr/bin/env python3
"""
Скрипт инициализации проекта AQA-фреймворка
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path
from typing import Optional


class ProjectInitializer:
    """Инициализатор проекта"""
    
    def __init__(self, project_path: Optional[str] = None):
        self.project_path = Path(project_path or os.getcwd())
        self.colors = {
            'red': '\033[91m',
            'green': '\033[92m',
            'yellow': '\033[93m',
            'blue': '\033[94m',
            'reset': '\033[0m'
        }
    
    def print_header(self):
        """Печать заголовка"""
        header = f"""
{self.colors['blue']}
╔══════════════════════════════════════════════════════════╗
║          Advanced QA Framework Initialization            ║
║                     Version 2.0                          ║
╚══════════════════════════════════════════════════════════╝
{self.colors['reset']}
"""
        print(header)
    
    def print_success(self, message: str):
        """Печать успешного сообщения"""
        print(f"{self.colors['green']}✓ {message}{self.colors['reset']}")
    
    def print_warning(self, message: str):
        """Печать предупреждения"""
        print(f"{self.colors['yellow']}⚠ {message}{self.colors['reset']}")
    
    def print_error(self, message: str):
        """Печать ошибки"""
        print(f"{self.colors['red']}✗ {message}{self.colors['reset']}")
    
    def check_prerequisites(self) -> bool:
        """Проверка предварительных условий"""
        print(f"{self.colors['blue']}Checking prerequisites...{self.colors['reset']}")
        
        # Проверка Python
        try:
            python_version = subprocess.check_output(
                [sys.executable, '--version'], 
                stderr=subprocess.STDOUT
            ).decode().strip()
            self.print_success(f"Python: {python_version}")
        except:
            self.print_error("Python not found or not accessible")
            return False
        
        # Проверка pip
        try:
            pip_version = subprocess.check_output(
                ['pip', '--version'],
                stderr=subprocess.STDOUT
            ).decode().strip().split()[1]
            self.print_success(f"pip: {pip_version}")
        except:
            self.print_error("pip not found or not accessible")
            return False
        
        # Проверка Git
        try:
            git_version = subprocess.check_output(
                ['git', '--version'],
                stderr=subprocess.STDOUT
            ).decode().strip()
            self.print_success(f"Git: {git_version}")
        except:
            self.print_warning("Git not found (optional)")
        
        # Проверка Docker
        try:
            docker_version = subprocess.check_output(
                ['docker', '--version'],
                stderr=subprocess.STDOUT
            ).decode().strip()
            self.print_success(f"Docker: {docker_version}")
        except:
            self.print_warning("Docker not found (optional)")
        
        return True
    
    def setup_virtual_environment(self) -> bool:
        """Настройка виртуального окружения"""
        print(f"\n{self.colors['blue']}Setting up virtual environment...{self.colors['reset']}")
        
        venv_path = self.project_path / 'venv'
        
        if venv_path.exists():
            self.print_warning(f"Virtual environment already exists at {venv_path}")
            response = input("Recreate? (y/N): ").lower()
            if response == 'y':
                shutil.rmtree(venv_path)
            else:
                return True
        
        try:
            subprocess.run(
                [sys.executable, '-m', 'venv', str(venv_path)],
                check=True
            )
            self.print_success(f"Virtual environment created at {venv_path}")
            return True
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to create virtual environment: {e}")
            return False
    
    def install_dependencies(self) -> bool:
        """Установка зависимостей"""
        print(f"\n{self.colors['blue']}Installing dependencies...{self.colors['reset']}")
        
        requirements_file = self.project_path / 'requirements.txt'
        if not requirements_file.exists():
            self.print_error(f"requirements.txt not found at {requirements_file}")
            return False
        
        # Определяем команду pip в зависимости от платформы
        if os.name == 'nt':  # Windows
            pip_cmd = str(self.project_path / 'venv' / 'Scripts' / 'pip')
        else:  # Unix/Linux/Mac
            pip_cmd = str(self.project_path / 'venv' / 'bin' / 'pip')
        
        try:
            # Установка основных зависимостей
            subprocess.run(
                [pip_cmd, 'install', '-r', 'requirements.txt'],
                cwd=self.project_path,
                check=True
            )
            self.print_success("Main dependencies installed")
            
            # Установка Playwright браузеров
            playwright_cmd = pip_cmd.replace('pip', 'playwright')
            subprocess.run(
                [playwright_cmd, 'install', '--with-deps', 'chromium', 'firefox'],
                cwd=self.project_path,
                check=True
            )
            self.print_success("Playwright browsers installed")
            
            # Установка dev зависимостей
            dev_deps = ['black', 'flake8', 'mypy', 'isort', 'pylint', 'bandit', 'safety', 'pre-commit']
            subprocess.run(
                [pip_cmd, 'install'] + dev_deps,
                cwd=self.project_path,
                check=True
            )
            self.print_success("Development dependencies installed")
            
            # Установка pre-commit хуков
            subprocess.run(
                ['pre-commit', 'install'],
                cwd=self.project_path,
                check=True
            )
            self.print_success("pre-commit hooks installed")
            
            return True
            
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to install dependencies: {e}")
            return False
    
    def setup_environment_file(self) -> bool:
        """Настройка файла окружения"""
        print(f"\n{self.colors['blue']}Setting up environment configuration...{self.colors['reset']}")
        
        env_example = self.project_path / '.env.example'
        env_file = self.project_path / '.env'
        
        if not env_example.exists():
            self.print_error(f".env.example not found at {env_example}")
            return False
        
        if env_file.exists():
            self.print_warning(f".env file already exists at {env_file}")
            response = input("Overwrite? (y/N): ").lower()
            if response != 'y':
                return True
        
        try:
            shutil.copy2(env_example, env_file)
            self.print_success(f"Created .env file from .env.example")
            self.print_warning("Please edit .env file with your configuration")
            return True
        except Exception as e:
            self.print_error(f"Failed to create .env file: {e}")
            return False
    
    def create_project_structure(self) -> bool:
        """Создание структуры проекта"""
        print(f"\n{self.colors['blue']}Creating project structure...{self.colors['reset']}")
        
        directories = [
            'allure-results',
            'reports/html',
            'reports/allure',
            'reports/junit',
            'screenshots',
            'videos',
            'logs',
            'data/test_data',
            'data/schemas'
        ]
        
        for directory in directories:
            dir_path = self.project_path / directory
            try:
                dir_path.mkdir(parents=True, exist_ok=True)
                self.print_success(f"Created directory: {directory}")
            except Exception as e:
                self.print_error(f"Failed to create directory {directory}: {e}")
                return False
        
        return True
    
    def run_initial_tests(self) -> bool:
        """Запуск начальных тестов"""
        print(f"\n{self.colors['blue']}Running initial tests...{self.colors['reset']}")
        
        # Определяем команду pytest в зависимости от платформы
        if os.name == 'nt':  # Windows
            pytest_cmd = str(self.project_path / 'venv' / 'Scripts' / 'pytest')
        else:  # Unix/Linux/Mac
            pytest_cmd = str(self.project_path / 'venv' / 'bin' / 'pytest')
        
        try:
            # Запуск smoke тестов
            result = subprocess.run(
                [pytest_cmd, 'tests/api/test_users_v2.py', '-v', '--tb=short'],
                cwd=self.project_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.print_success("Initial tests passed successfully!")
                print("\nTest Output:")
                print(result.stdout)
            else:
                self.print_warning("Some tests failed (this might be expected)")
                print("\nTest Output:")
                print(result.stdout)
                if result.stderr:
                    print("Errors:")
                    print(result.stderr)
            
            return True
            
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to run tests: {e}")
            return False
    
    def print_summary(self):
        """Печать итоговой информации"""
        summary = f"""
{self.colors['green']}
╔══════════════════════════════════════════════════════════╗
║               Initialization Complete!                   ║
╚══════════════════════════════════════════════════════════╝
{self.colors['reset']}

{self.colors['blue']}🎉 Congratulations! Your QA Framework is ready!{self.colors['reset']}

{self.colors['yellow']}📁 Project Location:{self.colors['reset']}
  {self.project_path}

{self.colors['yellow']}🚀 Next Steps:{self.colors['reset']}
  1. Edit configuration:
     {self.colors['blue']}nano .env{self.colors['reset']} (or use your favorite editor)
  
  2. Activate virtual environment:
     {self.colors['blue']}Windows:{self.colors['reset']}   venv\\Scripts\\activate
     {self.colors['blue']}Mac/Linux:{self.colors['reset']} source venv/bin/activate
  
  3. Run tests:
     {self.colors['blue']}make test{self.colors['reset']}           - Run all tests
     {self.colors['blue']}make api-tests{self.colors['reset']}      - Run API tests only
     {self.colors['blue']}make ui-tests{self.colors['reset']}       - Run UI tests only
  
  4. Generate reports:
     {self.colors['blue']}make allure-report{self.colors['reset']}  - Generate Allure report
  
  5. Code quality:
     {self.colors['blue']}make lint{self.colors['reset']}           - Run linters
     {self.colors['blue']}make format{self.colors['reset']}         - Format code

{self.colors['yellow']}📚 Useful Commands:{self.colors['reset']}
  {self.colors['blue']}make help{self.colors['reset']}              - Show all available commands
  {self.colors['blue']}make docker-run{self.colors['reset']}        - Run tests in Docker
  {self.colors['blue']}make clean{self.colors['reset']}             - Clean generated files

{self.colors['yellow']}🔗 Useful Links:{self.colors['reset']}
  • Framework documentation: docs/README.md
  • API documentation: docs/api/
  • Test reports: reports/html/index.html

{self.colors['green']}Happy testing! 🧪{self.colors['reset']}
"""
        print(summary)
    
    def initialize(self) -> bool:
        """Основной метод инициализации"""
        self.print_header()
        
        steps = [
            ("Checking prerequisites", self.check_prerequisites),
            ("Setting up virtual environment", self.setup_virtual_environment),
            ("Creating project structure", self.create_project_structure),
            ("Installing dependencies", self.install_dependencies),
            ("Setting up environment", self.setup_environment_file),
            ("Running initial tests", self.run_initial_tests)
        ]
        
        for step_name, step_func in steps:
            print(f"\n{self.colors['blue']}Step: {step_name}{self.colors['reset']}")
            if not step_func():
                self.print_error(f"Failed at step: {step_name}")
                return False
        
        self.print_summary()
        return True


def main():
    """Основная функция"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Initialize Advanced QA Framework')
    parser.add_argument(
        '--path',
        type=str,
        default=os.getcwd(),
        help='Path to project directory (default: current directory)'
    )
    
    args = parser.parse_args()
    
    initializer = ProjectInitializer(args.path)
    success = initializer.initialize()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
