#!/bin/zsh
# film/render.sh SCENE still 40,90        a look at some frames, in $LAB/out/SCENE
# film/render.sh SCENE film 0 217 [STEP]  every frame of a stretch, in $LAB/out/SCENE-1280
# LAB is a folder with assets/ (from fetch.py), mh/ (MakeHuman's parts) and
# bl/ (Blender's settings, with the MPFB add-on). W and N are width and samples.
# Blender's memory grows, so a long stretch is done in fresh starts of 40 frames.
# Finished frames are skipped, so it is safe to stop and start again.
here=${0:a:h}; export LAB BLENDER_USER_RESOURCES=$LAB/bl; W=${W:-1280}; N=${N:-48}
run() { caffeinate -i blender -b --python-exit-code 1 --python $here/$1.py -- $W $N ${@:2} 2>&1 | grep --line-buffered -E "FRAME|missing|Traceback|Error|line [0-9]+, in"; }
if [[ $2 == still ]]; then run $1 still $3; exit; fi
s=${5:-1}; for ((a=$3; a<$4; a+=40*s)); do b=$((a+40*s)); ((b>$4)) && b=$4; run $1 film $a $b $s; done
