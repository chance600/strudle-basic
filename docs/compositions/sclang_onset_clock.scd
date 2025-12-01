// SuperCollider Onset-Driven Tempo Estimator (Privacy-Preserving)
// Purpose: derive tempo/onset timing from live input (e.g., streamed audio via a virtual device)
// No recording or saving occurs; analysis-only. Run locally in sclang.

s.waitForBoot {
    // Config: choose input channel (0 for mono). Route streaming audio to this input via BlackHole/Loopback.
    var inBus = 0;
    var thresh = 0.3;   // onset threshold; adjust if too sensitive
    var rel = 0.1;      // release for onset detection
    var minGap = 0.12;  // minimum seconds between onsets

    var onsetTimes = List.new;
    var bpm = 108;      // initial estimate
    var lastOnset = 0.0;

    // Synth for analysis; no output, only detection
    SynthDef(\onsetDetector, {
        var sig = SoundIn.ar(inBus);
        var onset = Onsets.kr(Magnitude.ar(sig), thresh, rel, 1, minGap);
        // Send a trigger when onset is detected
        SendTrig.kr(onset, 1, 1);
        // Optional: output very low gain monitor (commented to keep silent)
        // Out.ar(0, sig * 0.0);
    }).add;

    // Respond to triggers and compute tempo
    OSCdef(\onset, { |msg| 
        var t = msg[1];   // server time in seconds
        if (onsetTimes.size > 0) {
            var dt = t - onsetTimes.last;
            if (dt > minGap) {
                onsetTimes.add(t);
                var ibi = dt; // inter-beat interval estimate
                var newBpm = (ibi > 0).if({ 60 / ibi }, { bpm });
                // Smooth BPM with simple low-pass filter
                bpm = (bpm * 0.85) + (newBpm * 0.15);
                ("onset dt: " ++ dt.round(0.001) ++ "  bpm≈" ++ bpm.round(0.1)).postln;
            };
        } {
            onsetTimes.add(t);
            ("first onset at " ++ t.round(0.001)).postln;
        };
    }, '/tr', s.addr);

    // Start detection
    Synth(\onsetDetector);

    // Utility: periodic print of smoothed BPM
    Routine({
        loop {
            ("BPM estimate: " ++ bpm.round(0.1)).postln;
            2.0.wait;
        }
    }).play(AppClock);
};

// Usage:
// 1) Set your system audio output to a virtual device (e.g., BlackHole) and route the stream through it.
// 2) In SuperCollider, set input device to the same virtual device (ServerOptions.inDevice). Reboot server.
// 3) Evaluate this file. Watch the post window for "BPM estimate" and onset logs.
// 4) Use the BPM to drive your performance (e.g., adjusting Strudel .fast/.slow and cue timing).
// Note: this is analysis-only; no audio is recorded or saved.