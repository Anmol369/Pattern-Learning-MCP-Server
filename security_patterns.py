"""
Security Pattern Definitions
Pre-defined patterns and vulnerability detection
"""

from typing import Dict, List

# Known security patterns
SECURITY_PATTERNS = {
    'timing_attack': {
        'category': 'security',
        'vulnerability_type': 'timing_attack',
        'description': 'Use secrets.compare_digest() for password/token comparison to prevent timing attacks',
        'fix_code': 'secrets.compare_digest(input_value, stored_value)',
        'detection_regex': r'(password|token|hash)\s*==\s*',
        'confidence': 0.9
    },
    'sql_injection': {
        'category': 'security',
        'vulnerability_type': 'sql_injection',
        'description': 'Use parameterized queries to prevent SQL injection',
        'fix_code': 'cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))',
        'detection_regex': r'execute\(["\'].*%s.*["\']\s*%',
        'confidence': 0.9
    },
    'hardcoded_secrets': {
        'category': 'security',
        'vulnerability_type': 'hardcoded_secrets',
        'description': 'Use environment variables for secrets, not hardcoded values',
        'fix_code': 'os.environ.get("SECRET_KEY")',
        'detection_regex': r'(SECRET|PASSWORD|API_KEY)\s*=\s*["\'][^"\']+["\']',
        'confidence': 0.85
    },
    'insecure_random': {
        'category': 'security',
        'vulnerability_type': 'insecure_random',
        'description': 'Use secrets module for cryptographic randomness, not random module',
        'fix_code': 'secrets.token_hex(16)',
        'detection_regex': r'random\.(randint|choice|random)\(',
        'confidence': 0.8
    }
}

def detect_vulnerabilities(code: str) -> List[Dict]:
    """Detect known vulnerabilities in code"""
    import re

    vulnerabilities = []

    for pattern_name, pattern_data in SECURITY_PATTERNS.items():
        regex = pattern_data['detection_regex']
        if re.search(regex, code, re.IGNORECASE):
            vulnerabilities.append({
                'type': pattern_data['vulnerability_type'],
                'description': pattern_data['description'],
                'suggested_fix': pattern_data['fix_code'],
                'severity': 'HIGH'
            })

    return vulnerabilities

def get_security_recommendations(context: Dict) -> List[Dict]:
    """Get security recommendations based on context"""
    recommendations = []

    task_type = context.get('task_type', '').lower()
    language = context.get('language', '').lower()

    # Authentication-related tasks
    if any(keyword in task_type for keyword in ['auth', 'login', 'password', 'token']):
        recommendations.append({
            'pattern_id': 'timing_attack',
            'category': 'security',
            'description': 'For authentication, always use secrets.compare_digest() for comparisons',
            'code_example': '''
# ❌ VULNERABLE
if password == stored_password:
    return True

# ✅ SECURE
import secrets
if secrets.compare_digest(password, stored_password):
    return True
''',
            'confidence': 0.9
        })

    # Database-related tasks
    if any(keyword in task_type for keyword in ['database', 'query', 'sql']):
        recommendations.append({
            'pattern_id': 'sql_injection',
            'category': 'security',
            'description': 'Use parameterized queries to prevent SQL injection',
            'code_example': '''
# ❌ VULNERABLE
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")

# ✅ SECURE
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
''',
            'confidence': 0.9
        })

    return recommendations
