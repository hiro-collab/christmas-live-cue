// Subscription is on the first window and survives its transition into the control panel.
(() => {
  const subscribers = new Set();
  let sequence = 0;

  window.ChristmasLiveCue = Object.freeze({
    onBellStrike(callback) {
      if (typeof callback !== 'function') throw new TypeError('Callback required');
      const subscription = { callback };
      subscribers.add(subscription);
      return () => { subscribers.delete(subscription); };
    }
  });

  window.__pack.reportBellStrike = (hit, detectedAtMs) => {
    const n = ++sequence;
    if (!subscribers.size) return;
    const cue = Object.freeze({
      type: 'bell:strike',
      version: 1,
      sequence: n,
      simulationTimeSec: hit.time,
      detectedAtMs,
      impulseNs: hit.impulse,
      side: hit.point[0] < 0 ? 'left' : 'right'
    });
    // Finish mutating the physics state before invoking outside code; do not wait for a frame.
    const recipients = [...subscribers];
    queueMicrotask(() => {
      for (const s of recipients) {
        if (!subscribers.has(s)) continue;
        try { s.callback(cue); }
        catch (error) { console.error('Bell strike listener failed:', error); }
      }
    });
  };
})();
