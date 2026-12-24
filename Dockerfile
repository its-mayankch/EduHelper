FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY eduhelper ./eduhelper
RUN useradd --create-home --uid 10001 appuser && mkdir /app/data && chown appuser /app/data
USER appuser
EXPOSE 8000
CMD ["uvicorn","eduhelper.main:app","--host","0.0.0.0","--port","8000"]
