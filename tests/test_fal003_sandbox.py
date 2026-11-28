from fal003.environments.sandbox import run_python


def test_basic_execution():

    result = run_python("print(2 + 3)")

    assert result["returncode"] == 0
    assert result["stdout"].strip() == "5"


def test_execution_failure():

    result = run_python(
        "raise ValueError('expected failure')"
    )

    assert result["returncode"] != 0
    assert "ValueError" in result["stderr"]


def test_timeout():

    result = run_python(
        "while True: pass",
        timeout=5
    )

    assert result["timed_out"]


def test_read_only_filesystem():

    result = run_python("""
from pathlib import Path
Path('/fal_test_file').write_text('test')
""")

    assert result["returncode"] != 0


def test_temporary_directory():

    result = run_python("""
from pathlib import Path
p = Path('/tmp/fal_test.txt')
p.write_text('temporary')
print(p.read_text())
""")

    assert result["returncode"] == 0
    assert result["stdout"].strip() == "temporary"


def test_non_root_execution():

    result = run_python("""
import os
print(os.getuid())
""")

    assert result["returncode"] == 0
    assert int(result["stdout"].strip()) != 0


def test_no_api_credentials():

    result = run_python("""
import os
print('OPENAI_API_KEY' in os.environ)
""")

    assert result["returncode"] == 0
    assert result["stdout"].strip() == "False"


def test_network_restriction():

    result = run_python("""
import socket

try:
    socket.create_connection(
        ('192.0.2.1', 443),
        timeout=1
    )
except OSError:
    print('NETWORK_BLOCKED')
else:
    raise RuntimeError('Unexpected connection')
""")

    assert result["returncode"] == 0
    assert "NETWORK_BLOCKED" in result["stdout"]
