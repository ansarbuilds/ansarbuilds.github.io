# film/finish.sh OUT : all six scenes, graded, with their sound, as the two files the site plays
set -e; cd $LAB; out=${1:a}; mkdir -p $out out/final; list=out/final/list.txt; : > $list; : > out/final/snd.txt
for x in "s1958 300" "s1997 204" "s2012 204" "s2016 216" "s2022 276" "s2026 432"; do a=(${(s: :)x})
  for ((f=0; f<$a[2]; f++)); do p=$PWD/out/$a[1]-1280/$(printf %04d $f).jpg; [ -s $p ] || { echo "missing $p"; exit 1; }; print "file '$p'\nduration 0.0416667" >> $list; done
  ffmpeg -v error -y -i sound/$a[1].wav -af "apad,atrim=0:$(( ($a[2] + ($a[2] == 432 ? 24 : 0)) / 24. )),aresample=48000" -ac 2 out/final/$a[1].wav; print "file '$PWD/out/final/$a[1].wav'" >> out/final/snd.txt; done
ffmpeg -v error -y -f concat -safe 0 -i out/final/snd.txt -c copy out/final/sound.wav
look="[0]setpts=N/24/TB,fps=24,tpad=stop_mode=clone:stop_duration=1,format=gbrp,split[a][b];[b]lutrgb=r='max(0,val-150)*2':g='max(0,val-150)*2':b='max(0,val-150)*2',gblur=sigma=16[g];[a][g]blend=all_mode=screen:all_opacity=.5,colorbalance=rs=-.05:bs=.06:rh=.05:bh=-.05,eq=contrast=1.06:saturation=1.08:gamma=1.08,vignette=PI/5.5,format=yuv420p[v]"
ffmpeg -v error -y -r 24 -f concat -safe 0 -i $list -filter_complex "$look" -map "[v]" -c:v libx264 -preset veryfast -crf 8 out/final/master.mkv
common=(-c:v libx264 -profile:v high -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset slow -g 96 -c:a aac -movflags +faststart -shortest)
ffmpeg -v error -y -i out/final/master.mkv -i out/final/sound.wav -vf "scale=out_range=tv,noise=alls=3:allf=t" -crf 22 -maxrate 1800k -bufsize 5000k $common -b:a 160k $out/film.mp4
ffmpeg -v error -y -i out/final/master.mkv -i out/final/sound.wav -vf "crop=802:582,scale=882:640:out_range=tv" -crf 26 -maxrate 740k -bufsize 2000k $common -b:a 112k $out/film-small.mp4
ls -l $out; ffprobe -v error -show_entries format=duration -of csv=p=0 $out/film.mp4
