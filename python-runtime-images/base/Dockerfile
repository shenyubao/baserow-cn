FROM python:3.14.0-slim@sha256:0aecac02dc3d4c5dbb024b753af084cafe41f5416e02193f1ce345d671ec966e AS builder
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir --target /packages -r /requirements.txt

FROM python:3.14.0-slim@sha256:0aecac02dc3d4c5dbb024b753af084cafe41f5416e02193f1ce345d671ec966e
COPY --from=builder /packages /usr/local/lib/python3.14/site-packages
RUN rm -rf /usr/local/lib/python3.14/site-packages/pip* /usr/local/bin/pip*
USER 65532:65532
