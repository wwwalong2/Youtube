# cat.sh: cắt clip thành khung jpg 24 hình/giây, bản KHÔNG có tên kênh
# ../sach = bản cũ chưa dán tên kênh; các tập chỉ có bản dán tên thì xoá bằng xoaten.py
c(){ mkdir -p clip/$1; ffmpeg -v error -y -ss $3 -t $4 -i ../$2.mp4 -vf "fps=24,scale=$5:-2" -q:v 3 -threads 1 clip/$1/%04d.jpg; }
x(){ ../venv/bin/python xoaten.py "$@"; }
export -f c x; mkdir -p clip
{ cat <<L
c nhat sach/mua-4_phan-1-tap-2 15.6 3.4 540
c nhat4 sach/mua-4_phan-1-tap-2 43.6 5 300
c viet sach/mua-5_phan-1-tap-1 19.5 4 540
c k1 sach/mua-2_tap-03 0.8 5 300
c hades sach/mua-2_tap-06 1.4 5 400
c am vid/mua-1_tap-09 17.4 3 400
x house mua-8_phan-3-tap-1 50 5 540
x baby mua-8_phan-1-tap-1 0.8 3.4 540
x k2 mua-7_phan-1-tap-2 3.2 5 300
x k3 mua-6_phan-1-tap-4 21 5 300
x w0 mua-8_phan-3-tap-1 0.3 6 360
c w1 sach/mua-4_phan-1-tap-2 15.6 6 360
x w2 mua-8_phan-6-tap-2 3.6 6 360
x w3 mua-8_phan-1-tap-1 0.8 6 360
c w4 vid/mua-1_tap-01 0.2 6 360
x w5 mua-8_phan-2-tap-1 0.2 6 360
x w6 mua-6_phan-1-tap-4 20 6 360
c w7 sach/mua-3_phan-2-tap-3 1 6 360
c w8 sach/mua-5_phan-1-tap-1 19.5 6 360
L
} | xargs -P 4 -L1 bash -c '$0 "$@"'
# tường 9 clip
mkdir -p clip/wall
ffmpeg -v error -y $(for i in 0 1 2 3 4 5 6 7 8; do echo "-framerate 24 -i clip/w$i/%04d.jpg"; done) -filter_complex "$(for i in 0 1 2 3 4 5 6 7 8; do echo -n "[$i:v]scale=360:640,setsar=1[v$i];"; done)$(for i in 0 1 2 3 4 5 6 7 8; do echo -n "[v$i]"; done)xstack=inputs=9:layout=0_0|360_0|720_0|0_640|360_640|720_640|0_1280|360_1280|720_1280,format=yuvj420p" -q:v 4 clip/wall/%04d.jpg
echo CATXONG
