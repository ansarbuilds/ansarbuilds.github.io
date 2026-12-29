#!/bin/zsh
# film/score.sh : the narrator, the music and the effects, as $LAB/sound/v2/film.wav, and cues.json with when each line falls
# Needs a Python with kokoro-onnx in $LAB/voice, its model and voices in $LAB/sound, and the VSCO 2 Community Edition samples in $LAB/samples.
set -e; here=${0:a:h}; export LAB; mkdir -p $LAB/sound/v2; for f in say band film; do $LAB/voice/bin/python $here/sound/$f.py $([[ $f == film ]] && echo $LAB/sound/v2/film.wav); done
