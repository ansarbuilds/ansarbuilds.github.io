# film/finish.sh OUT : every scene, graded, with the score, as the two files the site plays. A scene is taken at 1600 if it was finished at 1600, otherwise at 1280. Scenes already graded are kept.
set -e; here=${0:a:h}; source $here/scenes.sh; out=${1:a}; cd $LAB; only=$2; mkdir -p $out out/final; : > out/final/list.txt
look="setsar=1,format=gbrp,split[a][b];[b]lutrgb=r='max(0,val-165)*2':g='max(0,val-165)*2':b='max(0,val-165)*2',gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=.34,colorbalance=rs=-.05:bs=.06:rh=.05:bh=-.05,eq=contrast=1.06:saturation=1.08:gamma=1.08,unsharp=5:5:.55:5:5:0,vignette=PI/6.5,format=yuv420p"
for x in $SCENES; do a=(${(s: :)x}); W=1600; [ $(have $a[1] 1600) -ge $a[4] ] || W=1280; seg=out/final/$a[1].mkv; print "file '$PWD/$seg'" >> out/final/list.txt
  [ -n "$only" ] && [ "$only" != $a[1] ] && continue; [ -s $seg ] && [ -z "$only" ] && continue
  for ((f=0; f<$a[4]; f++)); do [ -s out/$a[1]-$W/$(printf %04d $f).jpg ] || { echo "missing $a[1] $f"; exit 1; }; done
  hold=""; [ $a[1] = s2026c ] && hold="tpad=stop_mode=clone:stop_duration=1,"
  ffmpeg -v error -y -framerate 24 -start_number 0 -i out/$a[1]-$W/%04d.jpg -frames:v $((a[4] + (${#hold} ? 24 : 0))) -filter_complex "[0]${hold}scale=1600:728:flags=lanczos,${look}[v]" -map "[v]" -c:v libx264 -preset veryfast -crf 8 -r 24 $seg; echo "$a[1] from $W: $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $seg) frames"
done; [ -n "$only" ] && exit 0
common=(-c:v libx264 -profile:v high -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset slow -g 96 -r 24 -c:a aac -movflags +faststart -shortest)
ffmpeg -v error -y -f concat -safe 0 -i out/final/list.txt -i sound/v2/film.wav -vf "scale=out_range=tv,noise=alls=2:allf=t" -crf 21 -maxrate 1900k -bufsize 6000k $common -b:a 160k $out/film.mp4
ffmpeg -v error -y -f concat -safe 0 -i out/final/list.txt -i sound/v2/film.wav -vf "crop=1002:728,scale=882:640:out_range=tv" -crf 25 -maxrate 760k -bufsize 2200k $common -b:a 112k $out/film-small.mp4
ls -l $out; ffprobe -v error -show_entries format=duration -of csv=p=0 $out/film.mp4
