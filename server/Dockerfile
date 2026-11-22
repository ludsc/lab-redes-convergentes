FROM debian:bookworm

WORKDIR /usr/src/server

RUN apt update && apt install -y asterisk 

COPY ./server/*.conf /etc/asterisk/extensions.conf

RUN mkdir -p /usr/src/server/data 

VOLUME ["/usr/src/server/data"]

# EXPOSE 1883

CMD ["/usr/sbin/asterisk", "-c", "/etc/asterisk/extensions.conf"]
