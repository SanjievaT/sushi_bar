FROM python:3.11
WORKDIR /Sushi_Bar_app
COPY requirements.txt .
RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/ && \
    pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["gunicorn", "sushi_bar_site.wsgi:application", "--bind", "0.0.0.0:8000"]
