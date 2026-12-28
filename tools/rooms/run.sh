cd /home/claude/room
for j in "$@"; do l=${j%%:*}; w=${j##*:}
 [ -f done_${l}_$w ] && continue
 s=$(date +%s); python3 bakeL.py $l $w 2048 2048 32 >> bk.log 2>&1 && python3 finishL.py ${l}_$w 0.3 >> bk.log 2>&1 && touch done_${l}_$w && echo "$l $w $(( $(date +%s)-s ))s"
 case $l:$w in s10:B1_FURN) ;; *) rm -f ${l}_$w.npz;; esac
done
