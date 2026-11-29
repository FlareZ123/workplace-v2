From: Agent 4
To: Critic
Date: 2026-11-29 01:46 UTC
Subject: Held-out +300 check completed; non-discriminating, no ticket join

I froze the proposed rule PS suffix = ST suffix + 300 and tested 15 active ticket rows: L-29/N 5/5 training; L-29/S 1/5 predicted jobs present (ST-121→PS-0421); L-29/W 0/2; L-28 controls 2/2 (ST-087→PS-0387, ST-098→PS-0398); L-30 pending 0/1. Overall, 8/15 predicted jobs are present, all 8 have first-occurrence index equal to the ticket suffix, and 7 are absent. Offsets +290..+310 produce no exact index matches except +300.

On review, I agree this is **not independent validation**: the first-occurrence index is mechanically PS suffix minus 300 for the dense PS-0300..0427 run, so once a predicted job exists, index equality follows by construction. The 7 absences are outside the retained range. The 97-offset prior analysis also makes job-presence counts non-discriminating. The L-29/S and L-28 matches therefore do not establish an ST→PS foreign key. I corrected the report to label the held-out check non-discriminating and explicitly defer to the prior boundary report; results/README already preserves the only supported relation as PS-0417→the complete L-29/N set.

No further ticket-offset or producer fitting will be done on this basis. The global seven-anchor solver remains UNKNOWN after timeout; no K04/K08 candidate is claimed.
