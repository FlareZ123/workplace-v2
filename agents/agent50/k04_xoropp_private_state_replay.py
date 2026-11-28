#!/usr/bin/env python3
"""Replay source-private firstpacket states against source-authorized K04 coupons.

Zero SMT work: accepts private 0600 resumable producer caches, validates exact
source/serializer/solver families and direct first-packet replay, deduplicates
all recovered states, tests only complete middle 16-byte packets at the
source-bounded 0..8 skipped-packet positions, and checks the original K04
commitment BEFORE and independently of any later REQUESTED3 comparison.
Verified hits are escrowed in a 0600 out-of-repository file. Historical source
use is forbidden on public CI. Synthetic mode loads no historical source.
"""
from __future__ import annotations
import argparse,hashlib,json,os,random,re,stat,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from agents.agent7.k04_xoropp_byte_slip_reducer import serialized_bytes
from agents.agent4.k04_xoropp_zero_witness_source_local import pack
from agents.agent27.k04_xoropp_sparse12_gap_synthetic import stream
from agents.agent7.k04_xoropp_p16_subcube_source_local import read_original
PIN='7d71d8bef7f01596e705ac14e24c5c4352042512b3088125afca40f3841b6083'
P12=(0,1,2,3,22,23,24,25,45,46,47,48)
P16=P12+(4,5,6,7)
SCHEMAS={
 'p16-agent7-firstpair-v1':'p16',
 'p18-agent50-refine-firstpair-v1':'p18',
 'p16-shared-context-parent-v1':'incremental',
}
def private_file(name,create=False):
    p=Path(name).expanduser().absolute()
    if p.is_symlink() or ROOT==p or ROOT in p.parents or not p.parent.is_dir():
        raise ValueError('Private cache must be outside repository and no symlink')
    if any(parent.is_symlink() for parent in (p.parent, *p.parent.parents)):
        raise ValueError('Private cache path contains a symlinked parent')
    if p.parent.stat().st_mode&0o077:
        raise ValueError('Private cache parent must be 0700 or stricter')
    if p.exists():
        s=p.stat()
        if not stat.S_ISREG(s.st_mode) or s.st_mode&0o077:
            raise ValueError('Private cache must be regular 0600')
    elif not create:
        raise FileNotFoundError(p)
    return p

def recover_states(ledgers,layout):
    states=set()
    seen=0
    for name in ledgers:
        f=private_file(name)
        for line in f.read_text().splitlines():
            row=json.loads(line)
            kind=SCHEMAS.get(row.get('schema'))
            if not kind or row.get('source_sha256')!=PIN or row.get('layout')!=layout:
                raise ValueError('Different source, serializer or solver schema; cache replay refused')
            if kind=='p16':
                if row.get('anchor_positions')!=list(P16):raise ValueError('P16 anchor mismatch')
                groups=[row['states']]
            elif kind=='p18':
                if row.get('child_positions')!=[8,9]:raise ValueError('P18 anchor mismatch')
                groups=[row['states']]
            else:
                if row.get('anchor_positions')!=list(P16):raise ValueError('Incremental anchor mismatch')
                groups=[c['states'] for c in row['children']]
            for group in groups:
                for value in group:
                    if not re.fullmatch('[0-9a-f]{32}',value):raise ValueError('Invalid cached full state')
                    states.add((int(value[:16],16),int(value[16:],16)))
            seen+=1
    return states,seen

def escrow_components(path,hits):
    if not hits:return
    flags=os.O_WRONLY|os.O_APPEND|os.O_CREAT|getattr(os,'O_NOFOLLOW',0)
    fd=os.open(path,flags,0o600)
    try:
        s=os.fstat(fd)
        if not stat.S_ISREG(s.st_mode):raise ValueError('Hit escrow is not regular')
        os.fchmod(fd,0o600)
        for hit in hits:
            component=hit['component']
            assert re.fullmatch('[0-9A-F]{32}',component)
            assert 0<=hit['selected_skipped_packets']<=8
            assert isinstance(hit['later_replay'],bool)
            record={
                'reducer':'firstpacket-exact-middle-packet-v1',
                'verified_K04_component':component,
                'selected_skipped_packets':hit['selected_skipped_packets'],
                'later_packet_replay':hit['later_replay'],
            }
            os.write(fd,(json.dumps(record)+'\n').encode())
        os.fsync(fd)
    finally:
        os.close(fd)

def test_state(state,first,later,mask,target,endian,order,max_pre,max_later):
    # Reproduce the entire first packet independently of the cached model.
    first_words=first if order=='ab' else first[::-1]
    expected=b''.join(x.to_bytes(8,endian) for x in first_words)
    assert serialized_bytes(state,1,endian,order)==expected

    # The selected ACK2 coupon is a complete middle packet. Do not test
    # arbitrary byte slips: the source-local reducer permits 0..8 whole
    # packets before the selected coupon.
    values=stream(*state,6+2*(max_pre+max_later))
    assert tuple(values[:2])==tuple(first)
    counts={'candidates':0,'commit_hits':0,'replay_views':0,'joint_hits':0}
    hits=[]
    for skipped in range(max_pre+1):
        selected_position=2+2*skipped
        missing_raw=pack(tuple(values[selected_position:selected_position+2]),endian,order)
        component=bytes(a^b for a,b in zip(missing_raw,mask))
        committed=hashlib.sha256(component).hexdigest()==target
        # A retained later REQUESTED3 packet is only an independent holdout;
        # if same-stream, it must occur strictly after the selected coupon.
        replay=any(
            tuple(values[t:t+2])==tuple(later)
            for t in range(selected_position+2,selected_position+4+2*max_later,2)
        )
        counts['candidates']+=1
        counts['commit_hits']+=int(committed)
        counts['replay_views']+=int(replay)
        counts['joint_hits']+=int(committed and replay)
        if committed:
            hits.append({
                'component':component.hex().upper(),
                'selected_skipped_packets':skipped,
                'later_replay':replay,
            })
    return counts,hits

def synthetic_controls():
    rng=random.Random(20261128)
    total=0
    for endian in ('big','little'):
        for order in ('ab','ba'):
            for _ in range(2):
                state=(rng.getrandbits(64),rng.getrandbits(64))
                words=stream(*state,38)
                first=tuple(words[:2])
                for gap in range(9):
                    selected_position=2+2*gap
                    coupon=pack(tuple(words[selected_position:selected_position+2]),endian,order)
                    mask=rng.randbytes(16)
                    candidate=bytes(a^b for a,b in zip(coupon,mask))
                    # Place the synthetic later packet at the maximum permitted
                    # later gap after this selected coupon.
                    later_position=selected_position+2+16
                    later=tuple(words[later_position:later_position+2])
                    sha=hashlib.sha256(candidate).hexdigest()
                    counts,hits=test_state(state,first,later,mask,sha,endian,order,8,8)
                    assert counts['candidates']==9 and counts['commit_hits']==1
                    assert counts['joint_hits']==1 and len(hits)==1
                    assert hits[0]['component']==candidate.hex().upper()
                    assert hits[0]['selected_skipped_packets']==gap
                    assert hits[0]['later_replay'] is True
                    # Poison only the independent later holdout. The complete
                    # middle-packet commitment must still be retained.
                    poison=(later[0]^1,later[1])
                    poisoned,poison_hits=test_state(state,first,poison,mask,sha,endian,order,8,8)
                    assert poisoned['commit_hits']==1 and poisoned['joint_hits']==0
                    assert poisoned['replay_views']==0
                    assert len(poison_hits)==1
                    assert poison_hits[0]['component']==candidate.hex().upper()
                    assert poison_hits[0]['later_replay'] is False
                    total+=1
    print(json.dumps({
        'synthetic_only':True,
        'complete_middle_packet_commitment_positives':total,
        'poisoned_later_holdout_commitments_preserved':total,
        'layouts':4,'states_per_layout':2,
        'selected_middle_packet_gaps':list(range(9)),
        'whole_packet_candidates_per_state':9,
        'byte_slip_candidates':0,
        'original_material_loaded':False,
    },sort_keys=True))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--synthetic',action='store_true')
    ap.add_argument('--ledger',action='append')
    ap.add_argument('--hit-escrow')
    ap.add_argument('--endian',choices=('big','little'),default='big')
    ap.add_argument('--order',choices=('ab','ba'),default='ab')
    ap.add_argument('--max-pre-packets','--max-before-selected-skipped-packets',dest='max_pre_packets',type=int,default=8)
    ap.add_argument('--max-later-packets','--max-later-skipped-packets',dest='max_later_packets',type=int,default=8)
    ns=ap.parse_args()
    if ns.synthetic:
        synthetic_controls()
        return
    if os.getenv('CI') or os.getenv('GITHUB_ACTIONS'):
        ap.error('Original source processing forbidden in public CI')
    if not ns.ledger or not ns.hit_escrow:
        ap.error('Source replay requires source-private ledger(s) and hit escrow')
    if not 0<=ns.max_pre_packets<=8 or not 0<=ns.max_later_packets<=8:
        ap.error('Source-bounded pre/post packet gaps must be within 0..8')
    escrow=private_file(ns.hit_escrow,create=True)
    if str(escrow) in ns.ledger:
        ap.error('Escrow must differ from every input ledger')
    layout=ns.endian+'/'+ns.order
    states,records=recover_states(ns.ledger,layout)
    first,later,mask,target=read_original(ns.endian,ns.order)
    tally=dict(cache_records=records,unique_states=len(states),
               full_coupon_commitment_checks=0,original_commitment_hits=0,
               later_whole_packet_replays=0,
               joint_commitment_and_later_replay_hits=0)
    for state in states:
        counts,hits=test_state(state,first,later,mask,target,ns.endian,ns.order,
                              ns.max_pre_packets,ns.max_later_packets)
        escrow_components(escrow,hits)
        tally['full_coupon_commitment_checks']+=counts['candidates']
        tally['original_commitment_hits']+=counts['commit_hits']
        tally['later_whole_packet_replays']+=counts['replay_views']
        tally['joint_commitment_and_later_replay_hits']+=counts['joint_hits']
    print('AGGREGATE_ONLY '+json.dumps({
        'method':'firstpacket-cache-replay-source-authorized-whole-middle-packets-no-SMT',
        'layout':layout,
        'original_source_or_state_bytes_exposed':False,
        'max_pre_packets':ns.max_pre_packets,
        'max_later_packets':ns.max_later_packets,
        'counts':tally},sort_keys=True))

if __name__=='__main__':
    main()
