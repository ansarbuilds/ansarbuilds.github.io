#!/bin/zsh
# film/cut.sh FRAMES OUT : the rendered frames, with the lens put in
# (glow, a streak off the brightest lights, soft corners, grain), and the score.
# FRAMES holds ride/, one JPEG a frame, and score.wav. Writes OUT/film.mp4 and
# OUT/film-small.mp4, for phones.
set -e
frames=$1; out=$2; mkdir -p $out
list=$frames/list.txt; : > $list
# The new armour fades in: frames 1178-1191 in both looks, one over the other.
mkdir -p $frames/fade
for i in {1178..1191}; do ffmpeg -v error -y -i $frames/ride/$i.jpg -i $frames/new/ride/$i.jpg -filter_complex "blend=all_expr='A+(B-A)*$(( (i - 1177) / 15. ))'" -q:v 1 $frames/fade/$i.jpg; done
for f in $frames/ride/[0-9][0-9][0-9][0-9].jpg; do [ -e $frames/fade/${f:t} ] && f=$frames/fade/${f:t}; print "file '$f'\nduration 0.0416667" >> $list; done
# Out of the tunnel the city's windows streak past fast enough to flicker. The
# picture starts dim there, and comes up as the train slows.
w="min(clip((n-636)/20\,0\,1)\,clip((750-n)/45\,0\,1))"
dim="eq=eval=frame:contrast='1-.32*$w':brightness='-.16*$w'"
lens="[0:v]setpts=N/24/TB,format=gbrp,split=4[a][b][c][d];
[b]lutrgb=r='max(0,val-105)*1.7':g='max(0,val-105)*1.7':b='max(0,val-105)*1.7',scale=800:450,gblur=sigma=11,scale=1600:900[near];
[c]lutrgb=r='max(0,val-125)*1.9':g='max(0,val-125)*1.9':b='max(0,val-125)*1.9',scale=400:226,gblur=sigma=16,scale=1600:900[wide];
[d]lutrgb=r='max(0,val-215)*2.2':g='max(0,val-215)*3':b='max(0,val-215)*5',scale=400:226,gblur=sigma=34:sigmaV=0.6,scale=1600:900[streak];
[a][near]blend=all_mode=screen:all_opacity=0.62[1];[1][wide]blend=all_mode=screen:all_opacity=0.52[2];[2][streak]blend=all_mode=screen:all_opacity=0.35[3];
[3]eq=gamma=1.07,$dim,vignette=PI/6,fps=24"
master=$frames/master.mkv
ffmpeg -v error -stats -y -r 24 -f concat -safe 0 -i $list -filter_complex "$lens,format=yuv420p[v]" -map "[v]" -c:v libx264 -preset veryfast -crf 8 $master
common=(-af "acompressor=threshold=-22dB:ratio=3:attack=6:release=180:makeup=2.4,alimiter=limit=0.89" -c:v libx264 -profile:v high -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset slow -g 96 -c:a aac -movflags +faststart -shortest)
ffmpeg -v error -y -i $master -i $frames/score.wav -vf "scale=out_range=tv,noise=alls=3:allf=t" -crf 25 -maxrate 1560k -bufsize 5000k $common -b:a 160k $out/film.mp4 &
ffmpeg -v error -y -i $master -i $frames/score.wav -vf "crop=1240:900,scale=882:640:out_range=tv" -crf 26 -maxrate 660k -bufsize 2000k $common -b:a 112k $out/film-small.mp4 &
wait; ls -l $out
