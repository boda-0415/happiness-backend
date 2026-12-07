
FROM python:3.12-slim

WORKDIR /usr/app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY setup.cfg pyproject.toml README.md ./

COPY src/ src/

RUN python -m pip install --no-cache-dir --no-deps .

EXPOSE 8000

ENTRYPOINT ["happiness"]
