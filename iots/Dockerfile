FROM debian:bookworm

WORKDIR /usr/src/iot

RUN apt update && apt install -y mosquitto mosquitto-clients 

COPY ./iots/*.conf /etc/mosquitto/mosquitto.conf

RUN mkdir -p /usr/src/iot/data 

VOLUME ["/usr/src/iot/data"]

# EXPOSE 1883

#CMD ["/usr/sbin/mosquitto", "-c", "/etc/mosquitto/mosquitto.conf"]
