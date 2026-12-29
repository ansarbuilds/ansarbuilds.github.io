#!/bin/zsh
# film/render.sh                    every frame of the film, in $LAB/out
# film/render.sh SCENE 40,90        a look at some frames of one scene (PART=apps for s2026's parts)
# LAB is a folder with assets/ (from fetch.py), mh/ (MakeHuman's parts) and bl/ (Blender's settings, with
# the MPFB add-on). W and N are width and samples. Blender's memory grows, so a scene is done in fresh starts
# of 80 frames. Finished frames are skipped, so it is safe to stop and start again.
here=${0:a:h}; export LAB BLENDER_USER_RESOURCES=$LAB/bl; W=${W:-1280}; N=${N:-16}; source $here/scenes.sh
run() { caffeinate -i blender -b --python-exit-code 1 --python $here/$1.py -- $W $N ${@:2} 2>&1 | grep --line-buffered -E "FRAME|missing|Traceback|Error|line [0-9]+, in"; }
if [[ -n $1 ]]; then run $1 still $2; exit; fi
for x in $SCENES; do a=(${(s: :)x}); export PART=$a[3]
  for ((f=0; f<$a[4]; f+=80)); do b=$((f+80)); ((b>$a[4])) && b=$a[4]; todo=0
    for ((i=f; i<b; i++)); do [[ -s $LAB/out/$a[1]-$W/$(printf %04d $i).jpg ]] || todo=1; done; ((todo)) && run $a[2] film $f $b 1; done; done; true
