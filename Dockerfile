FROM python:3.12-slim

WORKDIR /app

COPY source/requirements.txt requirements.txt

RUN pip install -r requirements.txt
# RUN playwright install chromium --with-deps

COPY . .

WORKDIR /app/source

ENTRYPOINT ["python", "main.py" ]