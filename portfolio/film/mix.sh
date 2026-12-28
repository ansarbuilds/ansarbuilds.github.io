# mix.sh SCENE : narrator over the scene's own sound
here=${0:a:h}; O=$LAB/sound; mkdir -p $O # a Python with kokoro-onnx in $LAB/voice, its model and voices in $LAB/sound
$LAB/voice/bin/python $here/sound/$1.py $O && ffmpeg -v error -y -i $O/voice.wav -i $O/bed.wav -filter_complex "[0]highpass=60,bass=g=4:f=120,acompressor=threshold=-20dB:ratio=3:makeup=2,aecho=.8:.5:60|110:.14|.08,asplit[v][k];[1]aecho=.8:.6:90|170:.25|.15[b];[b][k]sidechaincompress=threshold=.03:ratio=4:release=350[d];[v][d]amix=2:normalize=0,loudnorm=I=-15:TP=-1.5,aresample=48000" $O/$1.wav
