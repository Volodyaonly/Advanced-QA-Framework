#!/usr/bin/env python3
"""
Скрипт для быстрого запуска тестов с различными опциями
"""
import argparse
import subprocess
import sys
import os
from pathlib import Path
from typing import List, Optional


class TestRunner:
    """Запускатель тестов"""
    
    def __init__(self):
        self.project_path = Path.cwd()
        self.colors = {
            'red': '\033[91m',
            'green': '\033[92m',
            'yellow': '\033[93m',
            'blue': '\033[94m',
            'reset': '\033[0m'
        }
    
    def print_header(self, text: str):
        """Печать заголовка"""
        print(f"\n{self.colors['blue']}{'='*60}{self.colors['reset']}")
        print(f"{self.colors['blue']}{text.center(60)}{self.colors['reset']}")
        print(f"{self.colors['blue']}{'='*60}{self.colors['reset']}\n")
    
    def print_success(self, message: str):
        """Печать успешного сообщения"""
        print(f"{self.colors['green']}✓ {message}{self.colors['reset']}")
    
    def print_error(self, message: str):
        """Печать ошибки"""
        print(f"{self.colors['red']}✗ {message}{self.colors['reset']}")
    
    def run_command(self, command: List[str], check: bool = True) -> bool:
        """Выполнение команды"""
        try:
            result = subprocess.run(
                command,
                cwd=self.project_path,
                capture_output=True,
                text=True,
                check=check
            )
            
            if result.stdout:
                print(result.stdout)
            
            if result.returncode != 0 and result.stderr:
                print(f"{self.colors['yellow']}Stderr:{self.colors['reset']}")
                print(result.stderr)
            
            return result.returncode == 0
            
        except subprocess.CalledProcessError as e:
            self.print_error(f"Command failed: {' '.join(command)}")
            if e.stderr:
                print(e.stderr)
            return False
    
    def run_pytest(self, args: List[str]) -> bool:
        """Запуск pytest с указанными аргументами"""
        cmd = [sys.executable, '-m', 'pytest'] + args
        return self.run_command(cmd, check=False)
    
    def run_all_tests(self, args):
        """Запуск всех тестов"""
        self.print_header("RUNNING ALL TESTS")
        
        pytest_args = [
            'tests/', '-v',
            '--alluredir=allure-results',
            '--html=reports/html/full-report.html',
            '--self-contained-html',
            '--junitxml=reports/junit/full-tests.xml',
            '--cov=src',
            '--cov-report=html:reports/coverage',
            '--cov-report=xml:reports/coverage.xml'
        ]
        
        if args.parallel:
            pytest_args.extend(['-n', 'auto'])
        
        if args.failed_first:
            pytest_args.append('--failed-first')
        
        if args.verbose:
            pytest_args.append('--tb=long')
        
        return self.run_pytest(pytest_args)
    
    def run_api_tests(self, args):
        """Запуск API тестов"""
        self.print_header("RUNNING API TESTS")
        
        pytest_args = [
            'tests/api/', '-v', '-m', 'api',
            '--alluredir=allure-results/api',
            '--html=reports/html/api-report.html',
            '--junitxml=reports/junit/api-tests.xml',
            '--cov=src/api',
            '--cov-report=html:reports/coverage-api'
        ]
        
        if args.parallel:
            pytest_args.extend(['-n', 'auto'])
        
        return self.run_pytest(pytest_args)
    
    def run_ui_tests(self, args):
        """Запуск UI тестов"""
        self.print_header("RUNNING UI TESTS")
        
        # Устанавливаем переменные окружения для UI тестов
        env = os.environ.copy()
        env['BROWSER'] = args.browser
        env['HEADLESS'] = 'true' if args.headless else 'false'
        
        pytest_args = [
            'tests/ui/', '-v', '-m', 'ui',
            '--alluredir=allure-results/ui',
            '--html=reports/html/ui-report.html',
            '--junitxml=reports/junit/ui-tests.xml'
        ]
        
        if args.record_video:
            pytest_args.append('--video=on')
        
        if args.slow_motion:
            pytest_args.extend(['--slowmo', '1000'])
        
        # Запускаем с переменными окружения
        cmd = [sys.executable, '-m', 'pytest'] + pytest_args
        return self.run_command(cmd, check=False)
    
    def run_smoke_tests(self, args):
        """Запуск smoke тестов"""
        self.print_header("RUNNING SMOKE TESTS")
        
        pytest_args = [
            'tests/', '-v', '-m', 'smoke',
            '--alluredir=allure-results/smoke',
            '--html=reports/html/smoke-report.html'
        ]
        
        return self.run_pytest(pytest_args)
    
    def run_regression_tests(self, args):
        """Запуск regression тестов"""
        self.print_header("RUNNING REGRESSION TESTS")
        
        pytest_args = [
            'tests/', '-v', '-m', 'regression',
            '--alluredir=allure-results/regression',
            '--html=reports/html/regression-report.html'
        ]
        
        if args.parallel:
            pytest_args.extend(['-n', 'auto'])
        
        return self.run_pytest(pytest_args)
    
    def run_performance_tests(self, args):
        """Запуск performance тестов"""
        self.print_header("RUNNING PERFORMANCE TESTS")
        
        # Запуск Locust
        locust_args = [
            'locust', '-f', 'locust/locustfile.py',
            '--headless',
            '--users', str(args.users),
            '--spawn-rate', str(args.spawn_rate),
            '--run-time', args.run_time,
            '--html', 'reports/locust-report.html'
        ]
        
        if args.host:
            locust_args.extend(['--host', args.host])
        
        return self.run_command(locust_args)
    
    def generate_allure_report(self, args):
        """Генерация Allure отчета"""
        self.print_header("GENERATING ALLURE REPORT")
        
        # Объединяем результаты из всех директорий
        allure_results = self.project_path / 'allure-results'
        allure_report = self.project_path / 'allure-report'
        
        # Создаем команду для генерации отчета
        cmd = ['allure', 'generate', str(allure_results), '-o', str(allure_report), '--clean']
        
        if self.run_command(cmd):
            self.print_success(f"Allure report generated: {allure_report}")
            
            if args.open:
                open_cmd = ['allure', 'open', str(allure_report)]
                return self.run_command(open_cmd)
            
            return True
        
        return False
    
    def clean_reports(self, args):
        """Очистка отчетов"""
        self.print_header("CLEANING REPORTS")
        
        directories = [
            'allure-results',
            'allure-report',
            'reports',
            'screenshots',
            'videos',
            'logs'
        ]
        
        for dir_name in directories:
            dir_path = self.project_path / dir_name
            if dir_path.exists():
                import shutil
                shutil.rmtree(dir_path)
                self.print_success(f"Cleaned: {dir_name}")
        
        # Очистка кэша pytest
        cache_dir = self.project_path / '.pytest_cache'
        if cache_dir.exists():
            import shutil
            shutil.rmtree(cache_dir)
            self.print_success("Cleaned: .pytest_cache")
        
        return True


def main():
    """Основная функция"""
    parser = argparse.ArgumentParser(
        description='Advanced Test Runner for QA Framework',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s all                    # Run all tests
  %(prog)s api                    # Run API tests only
  %(prog)s ui --browser=firefox   # Run UI tests with Firefox
  %(prog)s smoke                  # Run smoke tests
  %(prog)s perf --users=100       # Run performance tests with 100 users
  %(prog)s report --open          # Generate and open Allure report
  %(prog)s clean                  # Clean all reports
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Парсер для всех тестов
    all_parser = subparsers.add_parser('all', help='Run all tests')
    all_parser.add_argument('--parallel', action='store_true', help='Run tests in parallel')
    all_parser.add_argument('--failed-first', action='store_true', help='Run failed tests first')
    all_parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    # Парсер для API тестов
    api_parser = subparsers.add_parser('api', help='Run API tests')
    api_parser.add_argument('--parallel', action='store_true', help='Run tests in parallel')
    
    # Парсер для UI тестов
    ui_parser = subparsers.add_parser('ui', help='Run UI tests')
    ui_parser.add_argument('--browser', default='chrome', 
                          choices=['chrome', 'firefox', 'edge', 'webkit'],
                          help='Browser to use for UI tests')
    ui_parser.add_argument('--headless', action='store_true', default=True,
                          help='Run browser in headless mode')
    ui_parser.add_argument('--record-video', action='store_true',
                          help='Record video of tests')
    ui_parser.add_argument('--slow-motion', action='store_true',
                          help='Run tests in slow motion (for debugging)')
    
    # Парсер для smoke тестов
    smoke_parser = subparsers.add_parser('smoke', help='Run smoke tests')
    
    # Парсер для regression тестов
    regression_parser = subparsers.add_parser('regression', help='Run regression tests')
    regression_parser.add_argument('--parallel', action='store_true', 
                                  help='Run tests in parallel')
    
    # Парсер для performance тестов
    perf_parser = subparsers.add_parser('perf', help='Run performance tests')
    perf_parser.add_argument('--users', type=int, default=100,
                            help='Number of concurrent users')
    perf_parser.add_argument('--spawn-rate', type=int, default=10,
                            help='Users spawn rate per second')
    perf_parser.add_argument('--run-time', default='1m',
                            help='Test run time (e.g., 1m, 30s, 5m)')
    perf_parser.add_argument('--host', help='Target host URL')
    
    # Парсер для генерации отчетов
    report_parser = subparsers.add_parser('report', help='Generate Allure report')
    report_parser.add_argument('--open', action='store_true',
                              help='Open report after generation')
    
    # Парсер для очистки
    clean_parser = subparsers.add_parser('clean', help='Clean reports and artifacts')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    runner = TestRunner()
    
    # Выполнение команды
    commands = {
        'all': runner.run_all_tests,
        'api': runner.run_api_tests,
        'ui': runner.run_ui_tests,
        'smoke': runner.run_smoke_tests,
        'regression': runner.run_regression_tests,
        'perf': runner.run_performance_tests,
        'report': runner.generate_allure_report,
        'clean': runner.clean_reports
    }
    
    if args.command in commands:
        success = commands[args.command](args)
        return 0 if success else 1
    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
