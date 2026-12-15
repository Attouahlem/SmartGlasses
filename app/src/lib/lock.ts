/** Whether the fingerprint lock screen is showing (voice commands are limited while it is). */
let locked = false;

export function setLocked(v: boolean) {
  locked = v;
}

export function isLocked() {
  return locked;
}
