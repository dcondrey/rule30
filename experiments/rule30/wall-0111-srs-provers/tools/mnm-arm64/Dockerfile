# Native aarch64 environment for MultumNonMulta 3.25.0: the amd64 competition image stalls under
# Rosetta with its HiGHS subprocesses blocked. The jar is copied unchanged from that image.
FROM ubuntu:26.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends highs glpk-utils ca-certificates curl && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL -o /tmp/jdk.tgz "https://api.adoptium.net/v3/binary/latest/26/ga/linux/aarch64/jdk/hotspot/normal/eclipse" \
 && mkdir -p /opt/jdk && tar xzf /tmp/jdk.tgz -C /opt/jdk --strip-components=1 && rm /tmp/jdk.tgz
ENV PATH=/opt/jdk/bin:$PATH
COPY MnM-3.25.0.jar /bin/MnM-3.25.0.jar
