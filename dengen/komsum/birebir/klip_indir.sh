#!/bin/bash
B=https://d8j0ntlcm91z4.cloudfront.net/user_3KNlQhxySaQMl3Ldy7Cz4Ui1Tam/hf_20261201_
D=/home/user/Claude/dengen/komsum/birebir
while read n t; do j=$(awk -v n=$n '$1==n{print $2}' $D/klip_isleri.tsv); curl -s -o $D/klip/k$(printf %02d $n).mp4 "$B${t}_$j.mp4" & done; wait
