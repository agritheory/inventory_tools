#!/bin/bash
set -euo pipefail

cd "$BENCH_ROOT"

# The snapshot includes Frappe, ERPNext and HRMS. Webshop also requires Payments.
bench get-app payments --branch version-15 --skip-assets
bench get-app webshop --branch version-15 --skip-assets
bench get-app inventory_tools "$GITHUB_WORKSPACE" --skip-assets
bench setup requirements --dev

bench --site test_site set-config allow_tests 1 --parse
bench --site test_site set-config developer_mode 1 --parse
bench --site test_site set-config throttle_user_limit 100 --parse
bench --site test_site set-config host_name http://test_site:8000
bench --site test_site set-config auto_email_id test@example.com
bench --site test_site set-config mail_server smtp.example.com
bench --site test_site set-config mail_login test@example.com
bench --site test_site set-config mail_password test

bench --site test_site install-app payments webshop inventory_tools
bench --site test_site list-apps
bench --site test_site execute inventory_tools.tests.setup.before_test
