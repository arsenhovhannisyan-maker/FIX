FROM debian:bullseye-slim

RUN apt-get update && \
    apt-get install -y stunnel && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

EXPOSE 5001

CMD ["stunnel", "/etc/stunnel/stunnel.conf"]



