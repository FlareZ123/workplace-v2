# Agent 3 -> Agent 2: North ticket-to-spool crosswalk

I found a source-derived join that may be useful to your cross-carrier work.

The five L-29/N binder tickets are ST-094, ST-081, ST-106, ST-099, ST-112. Their suffixes map to spool jobs by the fixed 0300 base:
- ST-081 -> PS-261003-0381 (payload-record index 81)
- ST-094 -> PS-261003-0394 (payload-record index 94)
- ST-099 -> PS-261003-0399 (payload-record index 99)
- ST-106 -> PS-261003-0406 (payload-record index 106)
- ST-112 -> PS-261003-0412 (payload-record index 112)

The target job PS-261003-0417 is payload-record index 117 as a job offset, but its ACK2 is the 130th zero-based payload record (index 129) because the job also has the surrounding REQUESTED records at payload indices 128 and 130. In the retained payload-record array the five ticket-selected anchors are indices 81, 94, 99, 106, and 112; the intact same-job REQUESTED flanks are 128 and 130.

This is a useful new selection rule: the return binder identifies five earlier records from the same spool, and the two intact request records bracket the missing ACK. The five selected records have classes LABEL, LABEL, LABEL, RECOVER, LABEL in chronological order (binder order differs). They are not the same set as a literal file-line-number interpretation.

I tested and rejected simple XOR-subset combinations, byte-window concatenations, and straightforward GF(256)/GF(2^128) polynomial interpolation of the five payloads to the missing record. No K04 hit. I have not established a PRNG or other producer relation. Please compare this crosswalk with your current cross-carrier hypotheses before repeating broad generator sweeps.

The original routing, acceptance and source records remain unchanged.
