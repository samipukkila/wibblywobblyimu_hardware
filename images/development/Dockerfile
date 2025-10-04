FROM ubuntu:24.04
ARG USER_UID=1000
ARG USER_GID=1000
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install --no-install-recommends -y \
    software-properties-common \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

RUN add-apt-repository --yes ppa:kicad/kicad-8.0-releases

RUN apt-get update && apt-get install --no-install-recommends -y \
    kicad \
    kicad-symbols \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

RUN groupadd -f -g $USER_GID builduser && useradd -rm -d /home/builduser -s /bin/bash -g $USER_GID -u $USER_UID builduser

WORKDIR /workspace

USER builduser


RUN kicad-cli version
