FROM python:3.13.7-slim-bookworm

COPY . /app

WORKDIR /app

RUN pip install --upgrade pip && \
    pip install supervisor && \
    pip install --no-cache-dir -r /app/requirements.txt

COPY supervisord.conf /etc/supervisord.conf

CMD ["supervisord", "-n", "-c", "/etc/supervisord.conf"]