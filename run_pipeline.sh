#!/bin/bash

clear
source /home/juanri/venvs/llms/bin/activate
python -m pipeline.pipeline_loop
deactivate
