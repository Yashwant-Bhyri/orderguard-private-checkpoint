## Results adjacent to the original instrumentation smoke

- [Candidate CLI replay and timed mixed writes/reads](proof_candidate_stream/README.md): two fresh candidate databases and verified proof traces, not the toy worker.
- [Window-end accounting](tail-drain-result.json): deliberately stalled the fake consumer for 1,500 ms while 65 requests were offered over one second. Zero acknowledged **inside** the scheduled window; 65 outstanding at cutoff, all 65 durably reconciled after cutoff, last ACK 522.33 ms past it. Reproduce with `python3 -B test_window_drain.py`. This is not candidate throughput.
