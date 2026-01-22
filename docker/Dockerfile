FROM pytorch/pytorch:1.9.0-cuda10.2-cudnn7-devel

# Update nvidia GPG key
RUN \
    rm /etc/apt/sources.list.d/cuda.list && \
    rm /etc/apt/sources.list.d/nvidia-ml.list && \
    apt-key del 7fa2af80 && \
    apt-get update && apt-get install -y --no-install-recommends wget && \
    wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu1804/x86_64/cuda-keyring_1.0-1_all.deb && \
    dpkg -i cuda-keyring_1.0-1_all.deb && \
    apt-get update

RUN apt-get update \
  && apt-get install -y ffmpeg libsm6 libxext6 wget libgtk2.0-dev vim

ARG USER_ID
ARG GROUP_ID

RUN addgroup --gid $GROUP_ID user
RUN adduser --disabled-password --gecos '' --uid $USER_ID --gid $GROUP_ID user
USER user

ENV PATH="/home/user/.local/bin:${PATH}"

WORKDIR /code

COPY docker/requirements.txt requirements.txt
RUN pip install -r requirements.txt

RUN pip install pykalman
RUN pip install geopandas
RUN pip install PyQt5

USER root
RUN apt-get update \
    && apt-get install -y libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-randr0 libxcb-render-util0 libxcb-xinerama0 libxcb-xtest0 libxcb-shape0 libxcb-xkb1 libxkbcommon-x11-0 \
    && rm -rf /var/lib/apt/lists/*
USER user

USER root
RUN apt-get update \
    && apt-get install -y strace \
    && rm -rf /var/lib/apt/lists/*
USER user

RUN pip install reloadium vaex multipledispatch
RUN pip install pyqt5
RUN pip uninstall -y opencv-python
RUN pip install opencv-contrib-python
RUN pip install kornia

USER root
RUN apt-get update \
    && apt-get install -y gdb libgsl-dev \
    && rm -rf /var/lib/apt/lists/*
USER user

RUN pip install Cython onnx onnxruntime-gpu==1.6
RUN pip install pickle5

