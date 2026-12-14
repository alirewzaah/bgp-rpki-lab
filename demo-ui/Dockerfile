FROM python:3.12-alpine
RUN apk add --no-cache docker-cli
WORKDIR /app
COPY app.py index.html ./
EXPOSE 8088
CMD ["python", "app.py"]
