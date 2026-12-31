/* ☆ Optional procedural ambience (WebAudio, off until the user enables it) ☆ */
(() => {
  "use strict";

  let ac = null;
  let master = null;
  let oscA = null;
  let oscB = null;
  let lfo = null;
  let lfoGain = null;
  let filter = null;
  let enabled = false;
  let current = null;

  function build() {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return false;
    ac = new AC();
    master = ac.createGain();
    master.gain.value = 0;
    filter = ac.createBiquadFilter();
    filter.type = "lowpass";
    filter.frequency.value = 420;

    oscA = ac.createOscillator();
    oscA.type = "sawtooth";
    oscB = ac.createOscillator();
    oscB.type = "square";
    oscB.detune.value = 7;

    lfo = ac.createOscillator();
    lfo.frequency.value = 0.4;
    lfoGain = ac.createGain();
    lfoGain.gain.value = 60;
    lfo.connect(lfoGain);
    lfoGain.connect(filter.frequency);

    const mixB = ac.createGain();
    mixB.gain.value = 0.35;
    oscA.connect(filter);
    oscB.connect(mixB);
    mixB.connect(filter);
    filter.connect(master);
    master.connect(ac.destination);

    oscA.start();
    oscB.start();
    lfo.start();
    return true;
  }

  function applyLevel(hum) {
    current = hum;
    if (!ac || !hum) return;
    const t = ac.currentTime;
    oscA.frequency.linearRampToValueAtTime(hum.freq, t + 1.5);
    oscB.frequency.linearRampToValueAtTime(hum.freq * 2, t + 1.5);
    lfo.frequency.linearRampToValueAtTime(hum.wobble, t + 1.5);
    master.gain.linearRampToValueAtTime(enabled ? hum.gain : 0, t + 1.5);
  }

  function toggle() {
    if (!ac && !build()) return false;
    enabled = !enabled;
    if (ac.state === "suspended") ac.resume();
    applyLevel(current || { freq: 60, gain: 0.05, wobble: 0.4 });
    return enabled;
  }

  BR.audio = { toggle, setLevel: applyLevel };
})();
