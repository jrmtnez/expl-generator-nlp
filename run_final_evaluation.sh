#!/bin/bash

clear
source /home/juanri/venvs/llms/bin/activate
python -m evaluation.s03_evaluate_final_explanations
deactivate
