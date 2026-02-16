FROM ubuntu:latest
LABEL authors="vks25"

ENTRYPOINT ["top", "-b"]