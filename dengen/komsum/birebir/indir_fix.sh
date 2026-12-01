#!/bin/bash
# kullanım: indir.sh < "n zaman" satırları ; iş id'si isler_fix.tsv'den
B=https://d8j0ntlcm91z4.cloudfront.net/user_3KNlQhxySaQMl3Ldy7Cz4Ui1Tam/hf_20261201_
D=/home/user/Claude/dengen/komsum/birebir
while read n t; do j=$(awk -v n=$n '$1==n{print $2}' $D/isler_fix.tsv); curl -s -o $D/plan/f$(printf %02d $n).png "$B${t}_$j.png" & done; wait
