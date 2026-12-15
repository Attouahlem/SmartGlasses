/**
 * Android 11+ package visibility: an app must declare that it queries the TTS service,
 * otherwise TextToSpeech cannot bind to the engine ("not bound to TTS engine") and nothing is spoken.
 */
const { withAndroidManifest } = require('expo/config-plugins');

module.exports = function withTtsQuery(config) {
  return withAndroidManifest(config, (cfg) => {
    const manifest = cfg.modResults.manifest;
    manifest.queries = manifest.queries ?? [];
    const has = manifest.queries.some((q) =>
      (q.intent ?? []).some((i) => (i.action ?? []).some((a) => a.$?.['android:name'] === 'android.intent.action.TTS_SERVICE')),
    );
    if (!has) {
      manifest.queries.push({
        intent: [{ action: [{ $: { 'android:name': 'android.intent.action.TTS_SERVICE' } }] }],
      });
    }
    return cfg;
  });
};
