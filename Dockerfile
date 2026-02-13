FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py .

ENV OPENCLAW_GATEWAY_URL=http://host.docker.internal:18789
ENV OPENCLAW_GATEWAY_TOKEN=d3985ffa748c62cc2f5dbda597158830c7b1d01cdc990ca7

EXPOSE 8095

CMD ["python", "server.py"]
