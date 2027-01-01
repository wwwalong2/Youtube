cd /tmp/claude-0/s/125574030768/scratchpad/b
N=3932; A=${1:-0}; for i in 0 1 2 3; do node chup.js R $((A+(N-A)*i/4)) $((A+(N-A)*(i+1)/4)) & done; wait; ls f | wc -l; echo HETKHUNG
T=$(ls f | wc -l); mkdir -p ra
ffmpeg -v error -y -framerate 24 -i f/%05d.jpg -i am.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -maxrate 9M -bufsize 16M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709" -c:a aac -b:a 192k -shortest -movflags +faststart ra/huong-dan-lam-phim.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration:format=size -of compact ra/huong-dan-lam-phim.mp4; echo XONG
