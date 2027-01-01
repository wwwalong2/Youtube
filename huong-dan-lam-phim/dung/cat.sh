# cat.sh: cắt clip thành khung jpg 24 hình/giây
c(){ mkdir -p clip/$1; ffmpeg -v error -y -ss $3 -t $4 -i ../vid/$2.mp4 -vf "fps=24,scale=$5:-2" -q:v 3 -threads 1 clip/$1/%04d.jpg; }
export -f c
cat <<L | xargs -P 4 -L1 bash -c 'c $0 $1 $2 $3 $4'
hook mua-8_phan-3-tap-1 0.20 3.4 540
teaser mua-8_phan-3-tap-1 137.6 4.6 360
nhat mua-4_phan-1-tap-2 15.6 3.4 540
nhat4 mua-4_phan-1-tap-2 43.6 5 300
viet mua-5_phan-1-tap-1 19.5 4 540
baby mua-8_phan-1-tap-1 0.8 3.4 540
k1 mua-2_tap-03 0.8 5 300
k2 mua-7_phan-1-tap-2 3.2 5 300
k3 mua-6_phan-1-tap-4 21 5 300
house mua-8_phan-3-tap-1 50 5 540
hades mua-2_tap-06 1.4 5 400
am mua-1_tap-09 17.4 3 400
L
# tường 9 clip
mkdir -p clip/wall
ffmpeg -v error -y -ss 0.3 -t 6 -i ../vid/mua-8_phan-3-tap-1.mp4 -ss 15.6 -t 6 -i ../vid/mua-4_phan-1-tap-2.mp4 -ss 3.6 -t 6 -i ../vid/mua-8_phan-6-tap-2.mp4 -ss 0.8 -t 6 -i ../vid/mua-8_phan-1-tap-1.mp4 -ss 0.2 -t 6 -i ../vid/mua-1_tap-01.mp4 -ss 0.2 -t 6 -i ../vid/mua-8_phan-2-tap-1.mp4 -ss 20 -t 6 -i ../vid/mua-6_phan-1-tap-4.mp4 -ss 1 -t 6 -i ../vid/mua-3_phan-2-tap-3.mp4 -ss 19.5 -t 6 -i ../vid/mua-5_phan-1-tap-1.mp4 -filter_complex "$(for i in 0 1 2 3 4 5 6 7 8; do echo -n "[$i:v]fps=24,scale=360:640,setsar=1[v$i];"; done)$(for i in 0 1 2 3 4 5 6 7 8; do echo -n "[v$i]"; done)xstack=inputs=9:layout=0_0|360_0|720_0|0_640|360_640|720_640|0_1280|360_1280|720_1280,format=yuvj420p" -q:v 4 clip/wall/%04d.jpg
