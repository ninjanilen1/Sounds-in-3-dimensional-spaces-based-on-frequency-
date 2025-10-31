#!/bin/bash

# Aktivér conda environment og kør visualiseringen
source /opt/homebrew/Caskroom/miniforge/base/etc/profile.d/conda.sh
conda activate mitmiljo
python bird_sound_3d_visualizer.py
