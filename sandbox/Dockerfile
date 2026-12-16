FROM python:3.12-slim
RUN --mount=type=secret,id=ca,target=/tmp/ca.pem if [ -f /tmp/ca.pem ]; then export PIP_CERT=/tmp/ca.pem; fi; pip install --no-cache-dir pytest==9.2.0
ENV PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
USER 65534:65534
WORKDIR /tmp
ENTRYPOINT ["timeout","15s","python","-B","-c","import json,sys,pathlib,pytest; files=json.load(sys.stdin); [pathlib.Path(name).write_text(files[name]) for name in ('checkout.py','test_checkout.py','test_controls.py') if name in files]; sys.exit(pytest.main(['-q','--tb=short','--confcutdir=.',*sys.argv[1:]]))"]
